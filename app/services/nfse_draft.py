"""Geração do rascunho de NFS-e no formato esperado pelo Emissor Nacional
(nfse.gov.br).

Não emite a nota — monta o payload pronto pra conferir e colar no Emissor
Nacional, tanto em JSON quanto em texto plano formatado.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from app.config import get_settings
from app.models.servico_recorrente import ServicoRecorrente


def obter_aliquota_iss(municipio: str | None = None) -> Decimal:
    """Alíquota de ISS aplicável, em pontos percentuais, configurável por município.

    MEI é isento de ISS na maioria dos municípios (alíquota 0), mas cada
    prefeitura pode definir regra própria — por isso a alíquota vem de um mapa
    configurável (ALIQUOTAS_ISS_POR_MUNICIPIO) em vez de fixa no código.
    """
    settings = get_settings()
    municipio = municipio or settings.municipio_prestador
    if municipio:
        aliquota = settings.aliquotas_iss_por_municipio.get(municipio)
        if aliquota is not None:
            return Decimal(aliquota)
    return settings.aliquota_iss_padrao


def _competencia_str(competencia: date) -> str:
    return competencia.strftime("%m/%Y")


def gerar_rascunho(servico: ServicoRecorrente, competencia: date) -> dict[str, Any]:
    """Monta o rascunho de NFS-e pra uma competência de um serviço recorrente.

    Retorna um dict no formato esperado pelo Emissor Nacional de NFS-e: dados
    do tomador (razão social, CNPJ/CPF), código de serviço LC116, descrição,
    valor, competência e alíquota de ISS aplicável.
    """
    cliente = servico.cliente
    aliquota = obter_aliquota_iss()
    valor = Decimal(servico.valor).quantize(Decimal("0.01"))
    valor_iss = (valor * aliquota / Decimal("100")).quantize(Decimal("0.01"))

    return {
        "tomador": {
            "razao_social": cliente.nome,
            "cnpj_cpf": cliente.cnpj_cpf,
            "email": cliente.email,
        },
        "servico": {
            "codigo_lc116": servico.codigo_lc116,
            "descricao": servico.descricao,
            "valor": str(valor),
        },
        "competencia": _competencia_str(competencia),
        "aliquota_iss_percentual": str(aliquota.quantize(Decimal("0.01"))),
        "valor_iss": str(valor_iss),
    }


def gerar_rascunho_texto(servico: ServicoRecorrente, competencia: date) -> str:
    """Mesmo rascunho de `gerar_rascunho`, formatado em texto plano pronto
    pra copiar e colar no Emissor Nacional."""
    rascunho = gerar_rascunho(servico, competencia)
    tomador = rascunho["tomador"]
    dados_servico = rascunho["servico"]

    linhas = [
        "RASCUNHO NFS-e — Emissor Nacional (nfse.gov.br)",
        "=" * 48,
        f"Competência:  {rascunho['competencia']}",
        "",
        "TOMADOR",
        f"Razão social: {tomador['razao_social']}",
        f"CNPJ/CPF:     {tomador['cnpj_cpf']}",
        f"E-mail:       {tomador['email']}",
        "",
        "SERVIÇO",
        f"Código LC116: {dados_servico['codigo_lc116']}",
        f"Descrição:    {dados_servico['descricao']}",
        f"Valor:        R$ {dados_servico['valor']}",
        "",
        f"Alíquota ISS: {rascunho['aliquota_iss_percentual']}%",
        f"Valor ISS:    R$ {rascunho['valor_iss']}",
    ]
    return "\n".join(linhas)
