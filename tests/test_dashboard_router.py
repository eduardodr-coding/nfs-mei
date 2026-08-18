from datetime import date


def _criar_cliente(client, nome):
    response = client.post(
        "/clientes", json={"nome": nome, "cnpj_cpf": "999.888.777-66", "email": f"{nome}@example.com"}
    )
    return response.json()


def _criar_servico(client, cliente_id, descricao, valor="1000.00"):
    response = client.post(
        "/servicos",
        json={
            "cliente_id": cliente_id,
            "descricao": descricao,
            "codigo_lc116": "01.05",
            "valor": valor,
            "dia_do_mes": 5,
        },
    )
    return response.json()


def test_dashboard_reflete_notas_confirmadas_e_pendentes(api_client):
    hoje = date.today()
    competencia_atual = f"{hoje.year:04d}-{hoje.month:02d}"

    cliente = _criar_cliente(api_client, "Cliente Confirmado")
    servico_confirmado = _criar_servico(api_client, cliente["id"], "Serviço confirmado", valor="1000.00")
    api_client.post(f"/servicos/{servico_confirmado['id']}/confirmar/{competencia_atual}")

    servico_pendente = _criar_servico(api_client, cliente["id"], "Serviço pendente", valor="500.00")

    response = api_client.get("/dashboard")
    assert response.status_code == 200
    data = response.json()

    assert data["ano"] == hoje.year
    assert data["faturamento_acumulado"] == "1000.00"

    por_id = {item["servico_id"]: item for item in data["servicos_mes_atual"]}
    assert por_id[servico_confirmado["id"]]["status"] == "confirmada"
    assert por_id[servico_pendente["id"]]["status"] == "pendente"
    assert por_id[servico_pendente["id"]]["nota_id"] is None


def test_dashboard_sem_dados_retorna_zerado(api_client):
    response = api_client.get("/dashboard")
    assert response.status_code == 200
    data = response.json()
    assert float(data["faturamento_acumulado"]) == 0
    assert data["servicos_mes_atual"] == []
