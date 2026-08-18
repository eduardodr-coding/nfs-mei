import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models.cliente import Cliente
from app.models.servico_recorrente import ServicoRecorrente


@pytest.fixture
def db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def servico(db):
    cliente = Cliente(nome="Cliente Teste", cnpj_cpf="123.456.789-00", email="cliente@example.com")
    db.add(cliente)
    db.flush()
    servico = ServicoRecorrente(
        cliente_id=cliente.id,
        descricao="Consultoria mensal",
        codigo_lc116="01.05",
        valor="1000.00",
        dia_do_mes=10,
    )
    db.add(servico)
    db.commit()
    db.refresh(servico)
    return servico


@pytest.fixture
def api_client():
    """TestClient com um SQLite em memória próprio (compartilhado entre
    conexões via StaticPool), sobrepondo get_db pra não tocar no banco real."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSessionLocal = sessionmaker(bind=engine)

    def override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    engine.dispose()
