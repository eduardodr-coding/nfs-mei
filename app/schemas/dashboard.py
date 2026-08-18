from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel


class ServicoMesAtualItem(BaseModel):
    servico_id: int
    cliente_nome: str
    descricao: str
    valor: Decimal
    competencia: str  # "YYYY-MM"
    status: Literal["confirmada", "pendente"]
    nota_id: int | None


class DashboardResponse(BaseModel):
    ano: int
    faturamento_acumulado: Decimal
    teto_mei_anual: Decimal
    percentual_teto: Decimal
    proxima_data_das: date
    valor_das_mei: Decimal
    servicos_mes_atual: list[ServicoMesAtualItem]
