from datetime import date
from decimal import Decimal

from app.config import get_settings
from app.models.cliente import Cliente
from app.models.lembrete_enviado import TipoLembrete
from app.models.nota import Nota, StatusNota
from app.models.servico_recorrente import ServicoRecorrente
from app.services import reminders
from app.services.notifications import InMemoryNotificationChannel


def _servico(db, dia_do_mes=10, valor="1000.00", ativo=True):
    cliente = Cliente(nome="Cliente X", cnpj_cpf="000.000.000-00", email="x@example.com")
    db.add(cliente)
    db.flush()
    servico = ServicoRecorrente(
        cliente_id=cliente.id,
        descricao="Serviço recorrente",
        codigo_lc116="01.05",
        valor=valor,
        dia_do_mes=dia_do_mes,
        ativo=ativo,
    )
    db.add(servico)
    db.commit()
    db.refresh(servico)
    return servico


class TestProximaDataDasPendente:
    def test_antes_do_vencimento_do_mes_atual_usa_competencia_anterior(self):
        # Hoje 05/03/2025: DAS da competência fev/2025 vence em 20/03/2025, ainda não passou.
        resultado = reminders.proxima_data_das_pendente(date(2025, 3, 5))
        assert resultado == date(2025, 3, 20)

    def test_apos_vencimento_do_mes_atual_pula_pro_proximo_ciclo(self):
        # Hoje 25/03/2025: DAS de fev/2025 (vencia 20/03) já passou, próximo é
        # o de mar/2025, que venceria 20/04/2025 (domingo) -> 21/04 é feriado
        # de Tiradentes (segunda) -> ajusta pra terça 22/04/2025.
        resultado = reminders.proxima_data_das_pendente(date(2025, 3, 25))
        assert resultado == date(2025, 4, 22)

    def test_virada_de_ano(self):
        # Hoje 25/12/2025: DAS de nov/2025 (vencia 20/12) já passou, próximo é
        # o de dez/2025, vencendo em janeiro/2026.
        resultado = reminders.proxima_data_das_pendente(date(2025, 12, 25))
        assert resultado == date(2026, 1, 20)


class TestLembrarEmissaoDoDia:
    def test_dispara_para_servico_sem_nota_confirmada_no_dia_certo(self, db):
        servico = _servico(db, dia_do_mes=10)
        channel = InMemoryNotificationChannel()

        disparados = reminders.lembrar_emissao_do_dia(db, channel, date(2025, 3, 10))

        assert disparados == 1
        assert len(channel.enviadas) == 1
        assert servico.cliente.nome in channel.enviadas[0]["corpo"]

    def test_nao_dispara_em_outro_dia_do_mes(self, db):
        _servico(db, dia_do_mes=10)
        channel = InMemoryNotificationChannel()

        disparados = reminders.lembrar_emissao_do_dia(db, channel, date(2025, 3, 11))

        assert disparados == 0
        assert channel.enviadas == []

    def test_nao_dispara_se_ja_tem_nota_confirmada_na_competencia(self, db):
        servico = _servico(db, dia_do_mes=10)
        db.add(
            Nota(
                servico_id=servico.id,
                competencia=date(2025, 3, 1),
                valor=servico.valor,
                status=StatusNota.CONFIRMADA,
            )
        )
        db.commit()
        channel = InMemoryNotificationChannel()

        disparados = reminders.lembrar_emissao_do_dia(db, channel, date(2025, 3, 10))

        assert disparados == 0

    def test_nao_dispara_para_servico_inativo(self, db):
        _servico(db, dia_do_mes=10, ativo=False)
        channel = InMemoryNotificationChannel()

        disparados = reminders.lembrar_emissao_do_dia(db, channel, date(2025, 3, 10))

        assert disparados == 0

    def test_nao_duplica_lembrete_no_mesmo_ciclo(self, db):
        _servico(db, dia_do_mes=10)
        channel = InMemoryNotificationChannel()

        reminders.lembrar_emissao_do_dia(db, channel, date(2025, 3, 10))
        disparados_de_novo = reminders.lembrar_emissao_do_dia(db, channel, date(2025, 3, 10))

        assert disparados_de_novo == 0
        assert len(channel.enviadas) == 1

    def test_dispara_de_novo_em_competencia_diferente(self, db):
        servico = _servico(db, dia_do_mes=10)
        channel = InMemoryNotificationChannel()

        reminders.lembrar_emissao_do_dia(db, channel, date(2025, 3, 10))
        disparados_mes_seguinte = reminders.lembrar_emissao_do_dia(db, channel, date(2025, 4, 10))

        assert disparados_mes_seguinte == 1
        assert len(channel.enviadas) == 2


class TestLembrarVencimentoDas:
    def test_dispara_dentro_da_janela_configurada(self, db, monkeypatch):
        monkeypatch.setenv("DIAS_ANTES_LEMBRETE_DAS", "5")
        get_settings.cache_clear()
        try:
            channel = InMemoryNotificationChannel()
            # vencimento pendente a partir de 15/03/2025 é 20/03/2025 -> faltam 5 dias
            disparou = reminders.lembrar_vencimento_das(db, channel, date(2025, 3, 15))
            assert disparou is True
            assert len(channel.enviadas) == 1
        finally:
            get_settings.cache_clear()

    def test_nao_dispara_fora_da_janela(self, db, monkeypatch):
        monkeypatch.setenv("DIAS_ANTES_LEMBRETE_DAS", "5")
        get_settings.cache_clear()
        try:
            channel = InMemoryNotificationChannel()
            disparou = reminders.lembrar_vencimento_das(db, channel, date(2025, 3, 1))
            assert disparou is False
            assert channel.enviadas == []
        finally:
            get_settings.cache_clear()

    def test_nao_duplica_lembrete_no_mesmo_ciclo(self, db, monkeypatch):
        monkeypatch.setenv("DIAS_ANTES_LEMBRETE_DAS", "5")
        get_settings.cache_clear()
        try:
            channel = InMemoryNotificationChannel()
            reminders.lembrar_vencimento_das(db, channel, date(2025, 3, 15))
            disparou_de_novo = reminders.lembrar_vencimento_das(db, channel, date(2025, 3, 16))
            assert disparou_de_novo is False
            assert len(channel.enviadas) == 1
        finally:
            get_settings.cache_clear()


class TestAlertarTetoFaturamento:
    def test_dispara_uma_vez_quando_passa_do_percentual_configurado(self, db):
        servico = _servico(db, valor="70000.00")
        db.add(
            Nota(
                servico_id=servico.id,
                competencia=date(2025, 1, 1),
                valor=Decimal("70000.00"),
                status=StatusNota.CONFIRMADA,
            )
        )
        db.commit()
        channel = InMemoryNotificationChannel()

        disparou = reminders.alertar_teto_faturamento(db, channel, date(2025, 6, 1))

        assert disparou is True
        assert len(channel.enviadas) == 1

    def test_nao_dispara_quando_abaixo_do_percentual(self, db):
        servico = _servico(db, valor="1000.00")
        db.add(
            Nota(
                servico_id=servico.id,
                competencia=date(2025, 1, 1),
                valor=Decimal("1000.00"),
                status=StatusNota.CONFIRMADA,
            )
        )
        db.commit()
        channel = InMemoryNotificationChannel()

        disparou = reminders.alertar_teto_faturamento(db, channel, date(2025, 6, 1))

        assert disparou is False
        assert channel.enviadas == []

    def test_nao_repete_no_mesmo_ano_mesmo_com_faturamento_ainda_maior(self, db):
        servico = _servico(db, valor="70000.00")
        db.add(
            Nota(
                servico_id=servico.id,
                competencia=date(2025, 1, 1),
                valor=Decimal("70000.00"),
                status=StatusNota.CONFIRMADA,
            )
        )
        db.commit()
        channel = InMemoryNotificationChannel()

        reminders.alertar_teto_faturamento(db, channel, date(2025, 6, 1))

        db.add(
            Nota(
                servico_id=servico.id,
                competencia=date(2025, 7, 1),
                valor=Decimal("15000.00"),
                status=StatusNota.CONFIRMADA,
            )
        )
        db.commit()
        disparou_de_novo = reminders.alertar_teto_faturamento(db, channel, date(2025, 8, 1))

        assert disparou_de_novo is False
        assert len(channel.enviadas) == 1

    def test_dispara_de_novo_em_ano_diferente(self, db):
        servico = _servico(db, valor="70000.00")
        db.add_all(
            [
                Nota(
                    servico_id=servico.id,
                    competencia=date(2025, 1, 1),
                    valor=Decimal("70000.00"),
                    status=StatusNota.CONFIRMADA,
                ),
                Nota(
                    servico_id=servico.id,
                    competencia=date(2026, 1, 1),
                    valor=Decimal("70000.00"),
                    status=StatusNota.CONFIRMADA,
                ),
            ]
        )
        db.commit()
        channel = InMemoryNotificationChannel()

        reminders.alertar_teto_faturamento(db, channel, date(2025, 6, 1))
        disparou_ano_seguinte = reminders.alertar_teto_faturamento(db, channel, date(2026, 6, 1))

        assert disparou_ano_seguinte is True
        assert len(channel.enviadas) == 2


class TestExecutarLembretesDiarios:
    def test_roda_as_tres_checagens(self, db):
        servico = _servico(db, dia_do_mes=15, valor="70000.00")
        db.add(
            Nota(
                servico_id=servico.id,
                competencia=date(2025, 3, 1),
                valor=Decimal("70000.00"),
                status=StatusNota.CONFIRMADA,
            )
        )
        db.commit()
        channel = InMemoryNotificationChannel()

        resultado = reminders.executar_lembretes_diarios(db, channel, date(2025, 3, 15))

        assert set(resultado.keys()) == {
            "emissao_servico_disparados",
            "vencimento_das_disparado",
            "teto_faturamento_disparado",
        }
