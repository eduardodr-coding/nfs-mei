from pydantic import BaseModel


class TomadorSchema(BaseModel):
    razao_social: str
    cnpj_cpf: str
    email: str


class ServicoRascunhoSchema(BaseModel):
    codigo_lc116: str
    descricao: str
    valor: str


class RascunhoResponse(BaseModel):
    tomador: TomadorSchema
    servico: ServicoRascunhoSchema
    competencia: str
    aliquota_iss_percentual: str
    valor_iss: str
    texto: str
