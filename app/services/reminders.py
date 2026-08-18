"""Job diário de lembretes: emissão de nota do mês, vencimento do DAS e
aproximação do teto do MEI. Cada disparo é registrado em LembreteEnviado pra
nunca mandar o mesmo lembrete duas vezes no mesmo ciclo.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.lembrete_enviado import LembreteEnviado, TipoLembrete
from app.models.nota import Nota, StatusNota
from app.models.servico_recorrente import ServicoRecorrente
from app.services import mei_rules
from app.services.notifications import NotificationChannel


def _ja_enviado(db: Session, tipo: TipoLembrete, referencia: str) -> bool:
    stmt = select(LembreteEnviado.id).where(
        LembreteEnviado.tipo == tipo, LembreteEnviado.referencia == referencia
    )
    return db.execute(stmt).first() is not None


def _registrar_envio(db: Session, tipo: TipoLembrete, referencia: str) -> None:
    db.add(LembreteEnviado(tipo=tipo, referencia=referencia))
    db.commit()


def _mes_anterior(dia: date) -> date:
    if dia.month == 1:
        return date(dia.year - 1, 12, 1)
    return date(dia.year, dia.month - 1, 1)


def proxima_data_das_pendente(hoje: date) -> date:
    """Vencimento do próximo DAS ainda não vencido, a partir de `hoje`.

    O DAS-MEI é uma obrigação mensal fixa: o vencimento da competência
    anterior à atual é o candidato mais próximo; se já passou, o candidato
    seguinte é o vencimento da competência atual.
    """
    vencimento = mei_rules.proxima_data_das(_mes_anterior(date(hoje.year, hoje.month, 1)))
    if vencimento < hoje:
        vencimento = mei_rules.proxima_data_das(date(hoje.year, hoje.month, 1))
    return vencimento


def lembrar_emissao_do_dia(db: Session, channel: NotificationChannel, hoje: date) -> int:
    """Lembra os serviços recorrentes cujo dia_do_mes é hoje e que ainda não
    têm Nota confirmada na competência atual. Retorna quantos lembretes disparou.
    """
    settings = get_settings()
    competencia_atual = date(hoje.year, hoje.month, 1)

    stmt = select(ServicoRecorrente).where(
        ServicoRecorrente.dia_do_mes == hoje.day,
        ServicoRecorrente.ativo.is_(True),
    )
    servicos = db.execute(stmt).scalars().all()

    disparados = 0
    for servico in servicos:
        referencia = f"{servico.id}:{competencia_atual.isoformat()}"
        if _ja_enviado(db, TipoLembrete.EMISSAO_SERVICO, referencia):
            continue

        ja_confirmada = db.execute(
            select(Nota.id).where(
                Nota.servico_id == servico.id,
                Nota.competencia == competencia_atual,
                Nota.status == StatusNota.CONFIRMADA,
            )
        ).first()
        if ja_confirmada:
            continue

        cliente = servico.cliente
        assunto = f"Lembrete: emitir NFS-e — {cliente.nome} ({competencia_atual.strftime('%m/%Y')})"
        corpo = (
            f'Hoje é dia de emitir a nota de "{servico.descricao}" para {cliente.nome}, '
            f"no valor de R$ {servico.valor}, competência {competencia_atual.strftime('%m/%Y')}. "
            f"Gere o rascunho no Caderneta e cole no Emissor Nacional de NFS-e (nfse.gov.br)."
        )
        channel.enviar(destinatario=settings.notificacao_email_destino, assunto=assunto, corpo=corpo)
        _registrar_envio(db, TipoLembrete.EMISSAO_SERVICO, referencia)
        disparados += 1

    return disparados


def lembrar_vencimento_das(db: Session, channel: NotificationChannel, hoje: date) -> bool:
    """Dispara um lembrete quando faltam N dias (configurável) ou menos pra
    proxima_data_das_pendente(), uma vez por ciclo de vencimento."""
    settings = get_settings()
    vencimento = proxima_data_das_pendente(hoje)
    dias_restantes = (vencimento - hoje).days

    if dias_restantes < 0 or dias_restantes > settings.dias_antes_lembrete_das:
        return False

    referencia = vencimento.isoformat()
    if _ja_enviado(db, TipoLembrete.VENCIMENTO_DAS, referencia):
        return False

    assunto = f"DAS-MEI vence em {vencimento.strftime('%d/%m/%Y')}"
    corpo = (
        f"O DAS-MEI vence em {vencimento.strftime('%d/%m/%Y')} (faltam {dias_restantes} dia(s)). "
        f"Valor: R$ {mei_rules.valor_das_mei()}."
    )
    channel.enviar(destinatario=settings.notificacao_email_destino, assunto=assunto, corpo=corpo)
    _registrar_envio(db, TipoLembrete.VENCIMENTO_DAS, referencia)
    return True


def alertar_teto_faturamento(db: Session, channel: NotificationChannel, hoje: date) -> bool:
    """Dispara um alerta único por ano quando o faturamento acumulado passa
    do percentual configurado (padrão 80%) do teto do MEI."""
    settings = get_settings()
    referencia = str(hoje.year)
    if _ja_enviado(db, TipoLembrete.TETO_FATURAMENTO, referencia):
        return False

    faturamento = mei_rules.calcular_faturamento_acumulado(db, hoje.year)
    percentual = mei_rules.calcular_percentual_teto(faturamento)
    limite_percentual = settings.alerta_percentual_teto * Decimal("100")

    if percentual < limite_percentual:
        return False

    assunto = f"Atenção: faturamento já passou de {limite_percentual:.0f}% do teto do MEI"
    corpo = (
        f"Faturamento acumulado em {hoje.year}: R$ {faturamento} "
        f"({percentual}% do teto de R$ {mei_rules.teto_mei_anual()})."
    )
    channel.enviar(destinatario=settings.notificacao_email_destino, assunto=assunto, corpo=corpo)
    _registrar_envio(db, TipoLembrete.TETO_FATURAMENTO, referencia)
    return True


def executar_lembretes_diarios(
    db: Session, channel: NotificationChannel, hoje: date | None = None
) -> dict[str, object]:
    """Roda as três checagens diárias de lembrete. Ponto de entrada do job do scheduler."""
    hoje = hoje or date.today()
    return {
        "emissao_servico_disparados": lembrar_emissao_do_dia(db, channel, hoje),
        "vencimento_das_disparado": lembrar_vencimento_das(db, channel, hoje),
        "teto_faturamento_disparado": alertar_teto_faturamento(db, channel, hoje),
    }
