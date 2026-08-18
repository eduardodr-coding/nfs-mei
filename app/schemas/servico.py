from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.cliente import ClienteRead


class ServicoRecorrenteBase(BaseModel):
    cliente_id: int
    descricao: str
    codigo_lc116: str
    valor: Decimal
    dia_do_mes: int = Field(ge=1, le=28)
    ativo: bool = True


class ServicoRecorrenteCreate(ServicoRecorrenteBase):
    pass


class ServicoRecorrenteUpdate(BaseModel):
    descricao: str | None = None
    codigo_lc116: str | None = None
    valor: Decimal | None = None
    dia_do_mes: int | None = Field(default=None, ge=1, le=28)
    ativo: bool | None = None


class ServicoRecorrenteRead(ServicoRecorrenteBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    criado_em: datetime
    cliente: ClienteRead
