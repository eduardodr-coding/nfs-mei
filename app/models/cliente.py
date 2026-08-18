from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.servico_recorrente import ServicoRecorrente


class Cliente(Base):
    __tablename__ = "clientes"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(200), nullable=False)
    cnpj_cpf: Mapped[str] = mapped_column(String(18), nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(200), nullable=False)
    criado_em: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    servicos: Mapped[list["ServicoRecorrente"]] = relationship(
        back_populates="cliente", cascade="all, delete-orphan"
    )
