from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.nota import Nota, StatusNota
from app.models.servico_recorrente import ServicoRecorrente
from app.schemas.dashboard import DashboardResponse, ServicoMesAtualItem
from app.services import mei_rules, reminders

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardResponse)
def obter_dashboard(db: Session = Depends(get_db)):
    hoje = date.today()
    ano = hoje.year
    competencia_atual = date(hoje.year, hoje.month, 1)

    faturamento = mei_rules.calcular_faturamento_acumulado(db, ano)
    percentual = mei_rules.calcular_percentual_teto(faturamento)
    proxima_das = reminders.proxima_data_das_pendente(hoje)

    servicos = (
        db.execute(
            select(ServicoRecorrente)
            .where(ServicoRecorrente.ativo.is_(True))
            .order_by(ServicoRecorrente.descricao)
        )
        .scalars()
        .all()
    )

    notas_do_mes = {
        nota.servico_id: nota
        for nota in db.execute(select(Nota).where(Nota.competencia == competencia_atual)).scalars()
    }

    servicos_mes_atual = []
    for servico in servicos:
        nota = notas_do_mes.get(servico.id)
        status = "confirmada" if nota and nota.status == StatusNota.CONFIRMADA else "pendente"
        servicos_mes_atual.append(
            ServicoMesAtualItem(
                servico_id=servico.id,
                cliente_nome=servico.cliente.nome,
                descricao=servico.descricao,
                valor=servico.valor,
                competencia=competencia_atual.strftime("%Y-%m"),
                status=status,
                nota_id=nota.id if nota else None,
            )
        )

    return DashboardResponse(
        ano=ano,
        faturamento_acumulado=faturamento,
        teto_mei_anual=mei_rules.teto_mei_anual(),
        percentual_teto=percentual,
        proxima_data_das=proxima_das,
        valor_das_mei=mei_rules.valor_das_mei(),
        servicos_mes_atual=servicos_mes_atual,
    )
