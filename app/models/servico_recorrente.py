from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.cliente import Cliente
    from app.models.nota import Nota


class ServicoRecorrente(Base):
    __tablename__ = "servicos_recorrentes"
    __table_args__ = (
        CheckConstraint("dia_do_mes >= 1 AND dia_do_mes <= 28", name="ck_dia_do_mes_valido"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("clientes.id"), nullable=False)
    descricao: Mapped[str] = mapped_column(String(500), nullable=False)
    codigo_lc116: Mapped[str] = mapped_column(String(10), nullable=False)
    valor: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    dia_do_mes: Mapped[int] = mapped_column(nullable=False)
    ativo: Mapped[bool] = mapped_column(default=True, server_default="1")
    criado_em: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    cliente: Mapped["Cliente"] = relationship(back_populates="servicos")
    notas: Mapped[list["Nota"]] = relationship(
        back_populates="servico", cascade="all, delete-orphan"
    )
