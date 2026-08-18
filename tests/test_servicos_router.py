def _criar_cliente(client, nome="Ana Consultoria"):
    response = client.post(
        "/clientes",
        json={"nome": nome, "cnpj_cpf": "111.222.333-44", "email": "ana@example.com"},
    )
    assert response.status_code == 201
    return response.json()


def _criar_servico(client, cliente_id, **overrides):
    payload = {
        "cliente_id": cliente_id,
        "descricao": "Consultoria de TI",
        "codigo_lc116": "01.05",
        "valor": "1500.00",
        "dia_do_mes": 15,
        **overrides,
    }
    response = client.post("/servicos", json=payload)
    assert response.status_code == 201
    return response.json()


def test_rascunho_endpoint_retorna_json_e_texto(api_client):
    cliente = _criar_cliente(api_client)
    servico = _criar_servico(api_client, cliente["id"])

    response = api_client.get(f"/servicos/{servico['id']}/rascunho/2025-03")
    assert response.status_code == 200

    data = response.json()
    assert data["tomador"]["razao_social"] == "Ana Consultoria"
    assert data["servico"]["codigo_lc116"] == "01.05"
    assert data["competencia"] == "03/2025"
    assert "RASCUNHO NFS-e" in data["texto"]


def test_rascunho_endpoint_servico_inexistente_retorna_404(api_client):
    response = api_client.get("/servicos/9999/rascunho/2025-03")
    assert response.status_code == 404


def test_rascunho_endpoint_competencia_invalida_retorna_422(api_client):
    cliente = _criar_cliente(api_client)
    servico = _criar_servico(api_client, cliente["id"])

    response = api_client.get(f"/servicos/{servico['id']}/rascunho/nao-e-data")
    assert response.status_code == 422


def test_confirmar_nota_cria_e_marca_como_confirmada(api_client):
    cliente = _criar_cliente(api_client)
    servico = _criar_servico(api_client, cliente["id"])

    response = api_client.post(f"/servicos/{servico['id']}/confirmar/2025-03")
    assert response.status_code == 200

    nota = response.json()
    assert nota["status"] == "confirmada"
    assert nota["servico_id"] == servico["id"]
    assert nota["data_confirmacao"] is not None


def test_confirmar_nota_e_idempotente_por_competencia(api_client):
    cliente = _criar_cliente(api_client)
    servico = _criar_servico(api_client, cliente["id"])

    primeira = api_client.post(f"/servicos/{servico['id']}/confirmar/2025-03").json()
    segunda = api_client.post(f"/servicos/{servico['id']}/confirmar/2025-03").json()

    assert primeira["id"] == segunda["id"]

    notas = api_client.get("/notas", params={"servico_id": servico["id"]}).json()
    assert len(notas) == 1


def test_listar_e_atualizar_servico(api_client):
    cliente = _criar_cliente(api_client)
    servico = _criar_servico(api_client, cliente["id"])

    listagem = api_client.get("/servicos")
    assert listagem.status_code == 200
    assert len(listagem.json()) == 1

    atualizacao = api_client.put(f"/servicos/{servico['id']}", json={"valor": "2000.00"})
    assert atualizacao.status_code == 200
    assert atualizacao.json()["valor"] == "2000.00"


def test_criar_servico_com_cliente_inexistente_retorna_404(api_client):
    response = api_client.post(
        "/servicos",
        json={
            "cliente_id": 9999,
            "descricao": "Teste",
            "codigo_lc116": "01.05",
            "valor": "100.00",
            "dia_do_mes": 5,
        },
    )
    assert response.status_code == 404
