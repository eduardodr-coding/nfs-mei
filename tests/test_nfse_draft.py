from datetime import date
from decimal import Decimal

from app.config import get_settings
from app.services.nfse_draft import gerar_rascunho, gerar_rascunho_texto, obter_aliquota_iss


class TestGerarRascunho:
    def test_contem_dados_do_tomador_e_do_servico(self, servico):
        rascunho = gerar_rascunho(servico, date(2025, 3, 1))

        assert rascunho["tomador"]["razao_social"] == servico.cliente.nome
        assert rascunho["tomador"]["cnpj_cpf"] == servico.cliente.cnpj_cpf
        assert rascunho["tomador"]["email"] == servico.cliente.email
        assert rascunho["servico"]["codigo_lc116"] == servico.codigo_lc116
        assert rascunho["servico"]["descricao"] == servico.descricao
        assert rascunho["servico"]["valor"] == "1000.00"
        assert rascunho["competencia"] == "03/2025"

    def test_isento_de_iss_por_padrao(self, servico):
        rascunho = gerar_rascunho(servico, date(2025, 3, 1))
        assert rascunho["aliquota_iss_percentual"] == "0.00"
        assert rascunho["valor_iss"] == "0.00"

    def test_aliquota_configuravel_por_municipio(self, servico, monkeypatch):
        monkeypatch.setenv("MUNICIPIO_PRESTADOR", "São Paulo")
        monkeypatch.setenv("ALIQUOTAS_ISS_POR_MUNICIPIO", '{"São Paulo": 2.0}')
        get_settings.cache_clear()
        try:
            rascunho = gerar_rascunho(servico, date(2025, 3, 1))
            assert rascunho["aliquota_iss_percentual"] == "2.00"
            assert rascunho["valor_iss"] == "20.00"
        finally:
            get_settings.cache_clear()


class TestObterAliquotaIss:
    def test_sem_municipio_configurado_usa_padrao(self):
        assert obter_aliquota_iss() == Decimal("0.00")

    def test_municipio_sem_override_usa_padrao(self, monkeypatch):
        monkeypatch.setenv("MUNICIPIO_PRESTADOR", "Cidade Sem Regra Especial")
        get_settings.cache_clear()
        try:
            assert obter_aliquota_iss() == Decimal("0.00")
        finally:
            get_settings.cache_clear()


class TestGerarRascunhoTexto:
    def test_texto_contem_campos_principais_pronto_pra_copiar(self, servico):
        texto = gerar_rascunho_texto(servico, date(2025, 3, 1))

        assert "RASCUNHO NFS-e" in texto
        assert servico.cliente.nome in texto
        assert servico.cliente.cnpj_cpf in texto
        assert servico.codigo_lc116 in texto
        assert servico.descricao in texto
        assert "R$ 1000.00" in texto
        assert "03/2025" in texto
