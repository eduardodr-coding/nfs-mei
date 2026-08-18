from fastapi import APIRouter, Depends, Query
from sqlalchemy import extract, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.nota import Nota, StatusNota
from app.schemas.nota import NotaRead

router = APIRouter(prefix="/notas", tags=["notas"])


@router.get("", response_model=list[NotaRead])
def listar_notas(
    ano: int | None = Query(default=None),
    status: StatusNota | None = Query(default=None),
    servico_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
):
    stmt = select(Nota)
    if ano is not None:
        stmt = stmt.where(extract("year", Nota.competencia) == ano)
    if status is not None:
        stmt = stmt.where(Nota.status == status)
    if servico_id is not None:
        stmt = stmt.where(Nota.servico_id == servico_id)
    stmt = stmt.order_by(Nota.competencia.desc())
    return db.execute(stmt).scalars().all()
