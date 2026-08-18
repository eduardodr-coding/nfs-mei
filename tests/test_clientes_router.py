def test_ciclo_completo_crud_cliente(api_client):
    criado = api_client.post(
        "/clientes",
        json={"nome": "Beta Serviços", "cnpj_cpf": "555.666.777-88", "email": "beta@example.com"},
    )
    assert criado.status_code == 201
    cliente_id = criado.json()["id"]

    obtido = api_client.get(f"/clientes/{cliente_id}")
    assert obtido.status_code == 200
    assert obtido.json()["nome"] == "Beta Serviços"

    atualizado = api_client.put(f"/clientes/{cliente_id}", json={"nome": "Beta Serviços LTDA"})
    assert atualizado.status_code == 200
    assert atualizado.json()["nome"] == "Beta Serviços LTDA"

    listagem = api_client.get("/clientes")
    assert len(listagem.json()) == 1

    excluido = api_client.delete(f"/clientes/{cliente_id}")
    assert excluido.status_code == 204
    assert api_client.get(f"/clientes/{cliente_id}").status_code == 404


def test_cliente_inexistente_retorna_404(api_client):
    assert api_client.get("/clientes/9999").status_code == 404
