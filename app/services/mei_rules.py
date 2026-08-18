"""Regras de negócio do MEI: teto de faturamento, DAS e datas de vencimento.

Esta é a parte do sistema que muda com a lei (valor do teto, valor do DAS,
dia de vencimento), por isso nada aqui é hardcoded: tudo vem de
`app.config.Settings`, que lê de variáveis de ambiente.
"""
from datetime import date
from decimal import Decimal

import holidays
from sqlalchemy import extract, func, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.nota import Nota, StatusNota
from app.models.servico_recorrente import ServicoRecorrente

_feriados_br = holidays.Brazil()


def teto_mei_anual() -> Decimal:
    """Teto de faturamento anual do MEI vigente (configurável via TETO_MEI_ANUAL)."""
    return get_settings().teto_mei_anual


def valor_das_mei() -> Decimal:
    """Valor fixo da guia DAS-MEI vigente.

    Configurável via VALOR_DAS_MEI porque muda todo ano (reajuste do salário
    mínimo) e depende da categoria de atividade do MEI (comércio/indústria
    paga INSS + ICMS, serviços paga INSS + ISS, ambos paga os três).
    """
    return get_settings().valor_das_mei


def calcular_faturamento_acumulado(db: Session, ano: int) -> Decimal:
    """Soma o valor de todas as Notas confirmadas cuja competência é do `ano` dado."""
    stmt = (
        select(func.coalesce(func.sum(Nota.valor), 0))
        .join(ServicoRecorrente, Nota.servico_id == ServicoRecorrente.id)
        .where(
            Nota.status == StatusNota.CONFIRMADA,
            extract("year", Nota.competencia) == ano,
        )
    )
    total = db.execute(stmt).scalar_one()
    return Decimal(total)


def calcular_percentual_teto(faturamento: Decimal, teto: Decimal | None = None) -> Decimal:
    """Percentual do faturamento em relação ao teto anual do MEI.

    Retorna um Decimal em pontos percentuais (ex.: Decimal("83.50") para 83,5%),
    arredondado a 2 casas. Não trunca em 100: passar do teto retorna > 100.
    """
    teto = teto if teto is not None else teto_mei_anual()
    if teto == 0:
        return Decimal("0.00")
    percentual = (faturamento / teto) * Decimal("100")
    return percentual.quantize(Decimal("0.01"))


def _proximo_dia_util(dia: date) -> date:
    """Empurra `dia` pra frente até cair num dia útil (não fim de semana, não feriado nacional)."""
    while dia.weekday() >= 5 or dia in _feriados_br:
        dia = date.fromordinal(dia.toordinal() + 1)
    return dia


def proxima_data_das(competencia: date) -> date:
    """Data de vencimento do DAS pra uma competência: dia configurável (padrão 20)
    do mês seguinte à competência, ajustado pro próximo dia útil se cair em
    fim de semana ou feriado nacional.

    Trata a virada de ano: competência em dezembro vence em janeiro do ano
    seguinte.
    """
    settings = get_settings()
    ano_seguinte = competencia.year + (1 if competencia.month == 12 else 0)
    mes_seguinte = 1 if competencia.month == 12 else competencia.month + 1
    vencimento = date(ano_seguinte, mes_seguinte, settings.dia_vencimento_das)
    return _proximo_dia_util(vencimento)
