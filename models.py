from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

# ---- Carteiras ----

class CarteiraName(BaseModel):
    nome: str

# Template antigo opcional
class LayoutTemplate(BaseModel):
    concat_template: str
    extras: List[str] = Field(default_factory=list)

# Novo concat dinâmico (FROM + fields)
class ConcatSpec(BaseModel):
    from_clause: str
    prefix: str = ""
    separator: str = "!"
    fields: List[str] = Field(default_factory=list)
    extras: List[str] = Field(default_factory=list)

class CarteiraConfig(BaseModel):
    nome: str
    contratantes: List[str] = Field(default_factory=list)
    layout: Optional[LayoutTemplate] = None
    concat_spec: Optional[ConcatSpec] = None
    sql_base_clientes: Optional[str] = None


# ---- Telefonia ----

class PhoneSource(BaseModel):
    carteira: str
    schema_origem: str
    tabela_telefones: str
    id_contratantes_telefone: Optional[List[int]] = None
    campo_score: Optional[str] = "score"
    campo_validade: Optional[str] = "data_ultima_modificacao"
    campo_tipo: Optional[str] = "tipo"
    campo_prioridade: Optional[str] = "hot"
    campo_numero: Optional[str] = "telefone"
    campo_cnpj_cpf: Optional[str] = "cnpj_cpf"

class PhoneRankingOrder(BaseModel):
    campos: List[str] = Field(default_factory=list)


# ---- Filtros ----

class FiltroDef(BaseModel):
    id: str
    carteira: str
    nome: str
    sql: str

class FiltroDefUpsert(BaseModel):
    carteira: str
    id: str
    nome: str
    sql: str


# ---- Mailing ----

class GenerateMailingRequest(BaseModel):
    carteira: str
    filtros_ordenados: List[str]
    ordem_telefones: Optional[List[str]] = None

class MailingPreview(BaseModel):
    total: int
    linhas: List[Dict[str, Any]]

class SuccessMsg(BaseModel):
    message: str
