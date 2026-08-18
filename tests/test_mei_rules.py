from datetime import date
from decimal import Decimal

from app.config import get_settings
from app.models.nota import Nota, StatusNota
from app.services import mei_rules


def _nota(servico, competencia, valor, status=StatusNota.CONFIRMADA):
    return Nota(servico_id=servico.id, competencia=competencia, valor=valor, status=status)


class TestCalcularFaturamentoAcumulado:
    def test_soma_apenas_notas_confirmadas_do_ano(self, db, servico):
        db.add_all(
            [
                _nota(servico, date(2025, 1, 1), Decimal("1000.00"), StatusNota.CONFIRMADA),
                _nota(servico, date(2025, 2, 1), Decimal("2000.00"), StatusNota.CONFIRMADA),
                _nota(servico, date(2025, 3, 1), Decimal("500.00"), StatusNota.RASCUNHO),
            ]
        )
        db.commit()

        assert mei_rules.calcular_faturamento_acumulado(db, 2025) == Decimal("3000.00")

    def test_virada_de_ano_nao_mistura_competencias_de_anos_diferentes(self, db, servico):
        db.add_all(
            [
                _nota(servico, date(2024, 12, 1), Decimal("5000.00")),
                _nota(servico, date(2025, 1, 1), Decimal("3000.00")),
            ]
        )
        db.commit()

        assert mei_rules.calcular_faturamento_acumulado(db, 2024) == Decimal("5000.00")
        assert mei_rules.calcular_faturamento_acumulado(db, 2025) == Decimal("3000.00")

    def test_ano_sem_notas_retorna_zero(self, db, servico):
        assert mei_rules.calcular_faturamento_acumulado(db, 2030) == Decimal("0")


class TestCalcularPercentualTeto:
    def test_oitenta_por_cento_do_teto(self):
        teto = Decimal("81000.00")
        faturamento = teto * Decimal("0.80")
        assert mei_rules.calcular_percentual_teto(faturamento, teto) == Decimal("80.00")

    def test_cem_por_cento_do_teto(self):
        teto = Decimal("81000.00")
        assert mei_rules.calcular_percentual_teto(teto, teto) == Decimal("100.00")

    def test_acima_de_cem_por_cento_nao_e_truncado(self):
        teto = Decimal("81000.00")
        faturamento = Decimal("90000.00")
        percentual = mei_rules.calcular_percentual_teto(faturamento, teto)
        assert percentual > Decimal("100.00")
        assert percentual == Decimal("111.11")

    def test_usa_teto_configurado_via_settings_quando_nao_informado(self, monkeypatch):
        monkeypatch.setenv("TETO_MEI_ANUAL", "100000.00")
        get_settings.cache_clear()
        try:
            assert mei_rules.calcular_percentual_teto(Decimal("50000.00")) == Decimal("50.00")
        finally:
            get_settings.cache_clear()


class TestFaturamentoCruzandoLimites:
    def test_faturamento_passa_de_80_por_cento_do_teto(self, db, servico, monkeypatch):
        monkeypatch.setenv("TETO_MEI_ANUAL", "81000.00")
        get_settings.cache_clear()
        try:
            db.add(_nota(servico, date(2025, 1, 1), Decimal("64000.00")))
            db.commit()
            faturamento = mei_rules.calcular_faturamento_acumulado(db, 2025)
            percentual_antes = mei_rules.calcular_percentual_teto(faturamento)
            assert percentual_antes < Decimal("80.00")

            db.add(_nota(servico, date(2025, 2, 1), Decimal("1000.00")))
            db.commit()
            faturamento = mei_rules.calcular_faturamento_acumulado(db, 2025)
            percentual_depois = mei_rules.calcular_percentual_teto(faturamento)
            assert percentual_depois >= Decimal("80.00")
        finally:
            get_settings.cache_clear()

    def test_faturamento_passa_de_100_por_cento_do_teto(self, db, servico, monkeypatch):
        monkeypatch.setenv("TETO_MEI_ANUAL", "81000.00")
        get_settings.cache_clear()
        try:
            db.add(_nota(servico, date(2025, 1, 1), Decimal("80500.00")))
            db.commit()
            faturamento = mei_rules.calcular_faturamento_acumulado(db, 2025)
            assert mei_rules.calcular_percentual_teto(faturamento) < Decimal("100.00")

            db.add(_nota(servico, date(2025, 2, 1), Decimal("1000.00")))
            db.commit()
            faturamento = mei_rules.calcular_faturamento_acumulado(db, 2025)
            assert mei_rules.calcular_percentual_teto(faturamento) > Decimal("100.00")
        finally:
            get_settings.cache_clear()


class TestProximaDataDas:
    def test_competencia_em_dezembro_vence_em_janeiro_do_ano_seguinte(self):
        resultado = mei_rules.proxima_data_das(date(2024, 12, 1))
        assert resultado == date(2025, 1, 20)

    def test_virada_de_ano(self):
        resultado = mei_rules.proxima_data_das(date(2025, 12, 1))
        # dia 20 cairia num sábado (2026-01-20 é terça, então não ajusta)
        assert resultado.year == 2026
        assert resultado.month == 1

    def test_ajusta_para_proximo_dia_util_em_fim_de_semana(self):
        # competência agosto/2025 -> vencimento base 2025-09-20, que é sábado
        resultado = mei_rules.proxima_data_das(date(2025, 8, 1))
        assert resultado == date(2025, 9, 22)
        assert resultado.weekday() == 0  # segunda-feira

    def test_ajusta_para_proximo_dia_util_em_feriado_nacional(self):
        # competência outubro/2025 -> vencimento base 2025-11-20, feriado de
        # Consciência Negra (quinta-feira) -> empurra pra sexta-feira 21/11
        resultado = mei_rules.proxima_data_das(date(2025, 10, 1))
        assert resultado == date(2025, 11, 21)

    def test_dia_de_vencimento_e_configuravel(self, monkeypatch):
        monkeypatch.setenv("DIA_VENCIMENTO_DAS", "10")
        get_settings.cache_clear()
        try:
            resultado = mei_rules.proxima_data_das(date(2025, 1, 1))
            assert resultado.day == 10
            assert resultado.month == 2
        finally:
            get_settings.cache_clear()


class TestValorDasMei:
    def test_le_valor_configurado_via_settings(self, monkeypatch):
        monkeypatch.setenv("VALOR_DAS_MEI", "75.90")
        get_settings.cache_clear()
        try:
            assert mei_rules.valor_das_mei() == Decimal("75.90")
        finally:
            get_settings.cache_clear()


class TestTetoMeiAnual:
    def test_le_teto_configurado_via_settings_sem_hardcode(self, monkeypatch):
        monkeypatch.setenv("TETO_MEI_ANUAL", "97000.00")
        get_settings.cache_clear()
        try:
            assert mei_rules.teto_mei_anual() == Decimal("97000.00")
        finally:
            get_settings.cache_clear()
