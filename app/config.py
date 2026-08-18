"""Configuração central da aplicação, lida a partir de variáveis de ambiente."""
from functools import lru_cache
from decimal import Decimal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./caderneta.db"

    # Teto de faturamento anual do MEI. Muda por lei, nunca hardcode em outro lugar.
    teto_mei_anual: Decimal = Decimal("81000.00")

    # Valor da guia DAS-MEI vigente. Muda anualmente e depende da categoria de
    # atividade (comércio/indústria, serviços ou ambos), por isso é configurável
    # em vez de calculado.
    valor_das_mei: Decimal = Decimal("76.00")

    # Percentual do teto a partir do qual disparamos o alerta de proximidade.
    alerta_percentual_teto: Decimal = Decimal("0.80")

    # Quantos dias antes do vencimento do DAS o lembrete de vencimento é disparado.
    dias_antes_lembrete_das: int = 5

    # Dia do vencimento do DAS no mês seguinte à competência.
    dia_vencimento_das: int = 20

    # Alíquota padrão de ISS para MEI, em pontos percentuais (ex.: 2.00 = 2%).
    # Isento (0.00) na maioria dos municípios, mas configurável porque cada
    # prefeitura pode definir regra própria.
    aliquota_iss_padrao: Decimal = Decimal("0.00")

    # Município onde o MEI está registrado (usado como chave padrão pra
    # buscar em ALIQUOTAS_ISS_POR_MUNICIPIO). Opcional.
    municipio_prestador: str = ""

    # Mapa opcional {"Nome do Município": aliquota_percentual}, pra sobrepor
    # aliquota_iss_padrao em municípios que cobram ISS de MEI. Ex. via env:
    # ALIQUOTAS_ISS_POR_MUNICIPIO='{"São Paulo": 2.0}'
    aliquotas_iss_por_municipio: dict[str, Decimal] = {}

    # E-mail do MEI (dono do negócio) que recebe os lembretes — não é o
    # e-mail do cliente/tomador do serviço.
    notificacao_email_destino: str = ""

    smtp_host: str = "localhost"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "caderneta@example.com"
    smtp_use_tls: bool = True

    scheduler_hour: int = 8
    scheduler_minute: int = 0


@lru_cache
def get_settings() -> Settings:
    return Settings()
