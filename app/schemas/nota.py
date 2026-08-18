from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.models.nota import StatusNota


class NotaRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    servico_id: int
    competencia: date
    valor: Decimal
    status: StatusNota
    data_confirmacao: datetime | None
    criado_em: datetime
