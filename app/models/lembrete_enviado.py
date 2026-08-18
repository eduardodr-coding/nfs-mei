import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class TipoLembrete(str, enum.Enum):
    EMISSAO_SERVICO = "emissao_servico"
    VENCIMENTO_DAS = "vencimento_das"
    TETO_FATURAMENTO = "teto_faturamento"


class LembreteEnviado(Base):
    """Registra cada disparo de lembrete pra evitar duplicidade.

    `referencia` identifica o ciclo do lembrete (ex.: "servico:12:2025-03" pra
    emissão, "2025-04" pro DAS, "2025" pro teto), então a combinação
    tipo+referencia é única por natureza do disparo.
    """

    __tablename__ = "lembretes_enviados"
    __table_args__ = (
        UniqueConstraint("tipo", "referencia", name="uq_lembrete_tipo_referencia"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    tipo: Mapped[TipoLembrete] = mapped_column(
        Enum(TipoLembrete, native_enum=False, length=30), nullable=False
    )
    referencia: Mapped[str] = mapped_column(String(100), nullable=False)
    data_envio: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
