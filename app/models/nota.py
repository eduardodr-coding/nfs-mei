import enum
from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Numeric, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.servico_recorrente import ServicoRecorrente


class StatusNota(str, enum.Enum):
    RASCUNHO = "rascunho"
    CONFIRMADA = "confirmada"


class Nota(Base):
    __tablename__ = "notas"
    __table_args__ = (
        UniqueConstraint("servico_id", "competencia", name="uq_nota_servico_competencia"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    servico_id: Mapped[int] = mapped_column(ForeignKey("servicos_recorrentes.id"), nullable=False)
    # Sempre o primeiro dia do mês de competência (ex.: 2025-03-01 para março/2025).
    competencia: Mapped[date] = mapped_column(Date, nullable=False)
    valor: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[StatusNota] = mapped_column(
        Enum(StatusNota, native_enum=False, length=20), default=StatusNota.RASCUNHO, nullable=False
    )
    data_confirmacao: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    servico: Mapped["ServicoRecorrente"] = relationship(back_populates="notas")
