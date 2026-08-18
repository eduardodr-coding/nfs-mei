from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.cliente import Cliente
from app.models.nota import Nota, StatusNota
from app.models.servico_recorrente import ServicoRecorrente
from app.schemas.nota import NotaRead
from app.schemas.rascunho import RascunhoResponse
from app.schemas.servico import ServicoRecorrenteCreate, ServicoRecorrenteRead, ServicoRecorrenteUpdate
from app.services.nfse_draft import gerar_rascunho, gerar_rascunho_texto

router = APIRouter(prefix="/servicos", tags=["servicos"])


def _parse_competencia(competencia: str) -> date:
    """Converte 'YYYY-MM' no primeiro dia daquele mês. 422 se o formato for inválido."""
    partes = competencia.split("-")
    if len(partes) != 2:
        raise HTTPException(status_code=422, detail="competencia deve estar no formato YYYY-MM")
    try:
        ano, mes = int(partes[0]), int(partes[1])
        return date(ano, mes, 1)
    except ValueError:
        raise HTTPException(status_code=422, detail="competencia deve estar no formato YYYY-MM")


def _obter_servico_ou_404(db: Session, servico_id: int) -> ServicoRecorrente:
    servico = db.get(ServicoRecorrente, servico_id)
    if servico is None:
        raise HTTPException(status_code=404, detail="Serviço não encontrado")
    return servico


@router.get("", response_model=list[ServicoRecorrenteRead])
def listar_servicos(db: Session = Depends(get_db)):
    stmt = select(ServicoRecorrente).order_by(ServicoRecorrente.descricao)
    return db.execute(stmt).scalars().all()


@router.post("", response_model=ServicoRecorrenteRead, status_code=201)
def criar_servico(dados: ServicoRecorrenteCreate, db: Session = Depends(get_db)):
    cliente = db.get(Cliente, dados.cliente_id)
    if cliente is None:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    servico = ServicoRecorrente(**dados.model_dump())
    db.add(servico)
    db.commit()
    db.refresh(servico)
    return servico


@router.get("/{servico_id}", response_model=ServicoRecorrenteRead)
def obter_servico(servico_id: int, db: Session = Depends(get_db)):
    return _obter_servico_ou_404(db, servico_id)


@router.put("/{servico_id}", response_model=ServicoRecorrenteRead)
def atualizar_servico(servico_id: int, dados: ServicoRecorrenteUpdate, db: Session = Depends(get_db)):
    servico = _obter_servico_ou_404(db, servico_id)
    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(servico, campo, valor)
    db.commit()
    db.refresh(servico)
    return servico


@router.delete("/{servico_id}", status_code=204)
def excluir_servico(servico_id: int, db: Session = Depends(get_db)):
    servico = _obter_servico_ou_404(db, servico_id)
    db.delete(servico)
    db.commit()


@router.get("/{servico_id}/rascunho/{competencia}", response_model=RascunhoResponse)
def obter_rascunho(servico_id: int, competencia: str, db: Session = Depends(get_db)):
    servico = _obter_servico_ou_404(db, servico_id)
    competencia_date = _parse_competencia(competencia)
    rascunho = gerar_rascunho(servico, competencia_date)
    texto = gerar_rascunho_texto(servico, competencia_date)
    return {**rascunho, "texto": texto}


@router.post("/{servico_id}/confirmar/{competencia}", response_model=NotaRead)
def confirmar_nota(servico_id: int, competencia: str, db: Session = Depends(get_db)):
    """Marca a nota do serviço nessa competência como confirmada. Cria a Nota
    se ainda não existir (o rascunho é gerado sob demanda, sem Nota até aqui)."""
    servico = _obter_servico_ou_404(db, servico_id)
    competencia_date = _parse_competencia(competencia)

    stmt = select(Nota).where(Nota.servico_id == servico_id, Nota.competencia == competencia_date)
    nota = db.execute(stmt).scalar_one_or_none()

    if nota is None:
        nota = Nota(servico_id=servico_id, competencia=competencia_date, valor=servico.valor)
        db.add(nota)

    nota.status = StatusNota.CONFIRMADA
    nota.data_confirmacao = datetime.utcnow()
    db.commit()
    db.refresh(nota)
    return nota
