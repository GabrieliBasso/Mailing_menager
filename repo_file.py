import json, os
from pathlib import Path
from typing import List, Dict
from models import (
    CarteiraConfig, CarteiraName, LayoutTemplate, ConcatSpec,
    PhoneSource, PhoneRankingOrder, FiltroDef, FiltroDefUpsert
)

# Pasta onde ficam os JSONs
DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

F_CARTEIRAS = DATA_DIR / "carteiras.json"
F_PHONES    = DATA_DIR / "phone_sources.json"
F_RANK      = DATA_DIR / "phone_ranking.json"
F_FILTROS   = DATA_DIR / "filtros.json"

# -----------------------------
# Funções auxiliares
# -----------------------------
def _load(path: Path, default):
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default

def _save(path: Path, obj):
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


# -----------------------------
# Carteiras
# -----------------------------
def list_carteiras() -> List[CarteiraName]:
    data = _load(F_CARTEIRAS, {})
    return [CarteiraName(nome=k) for k in sorted(data.keys())]

def get_carteira_raw(nome: str) -> dict:
    data = _load(F_CARTEIRAS, {})
    if nome not in data:
        raise KeyError("Carteira não encontrada")
    return data[nome]

def get_carteira(nome: str) -> CarteiraConfig:
    raw = get_carteira_raw(nome)
    layout = raw.get("layout")
    concat_spec = raw.get("concat_spec")

    return CarteiraConfig(
        nome=raw["nome"],
        contratantes=raw.get("contratantes", []),
        layout=LayoutTemplate(**layout) if layout else None,
        concat_spec=ConcatSpec(**concat_spec) if concat_spec else None,
        sql_base_clientes=raw.get("sql_base_clientes"),
    )

def upsert_carteira(cfg: CarteiraConfig):
    data = _load(F_CARTEIRAS, {})
    data[cfg.nome] = cfg.model_dump()
    _save(F_CARTEIRAS, data)


# -----------------------------
# Contratantes
# -----------------------------
def list_contratantes(carteira: str) -> List[str]:
    raw = get_carteira_raw(carteira)
    return raw.get("contratantes", [])

def add_contratante(carteira: str, contratante: str):
    data = _load(F_CARTEIRAS, {})
    if carteira not in data:
        raise KeyError("Carteira não encontrada")

    lst = data[carteira].get("contratantes", [])
    if contratante not in lst:
        lst.append(contratante)

    data[carteira]["contratantes"] = lst
    _save(F_CARTEIRAS, data)

def delete_contratante(carteira: str, contratante: str):
    data = _load(F_CARTEIRAS, {})
    if carteira not in data:
        raise KeyError("Carteira não encontrada")

    lst = data[carteira].get("contratantes", [])
    data[carteira]["contratantes"] = [c for c in lst if c != contratante]
    _save(F_CARTEIRAS, data)


# -----------------------------
# Phone Sources
# -----------------------------
def get_phone_source(carteira: str) -> PhoneSource:
    data = _load(F_PHONES, {})
    if carteira not in data:
        raise KeyError("Fonte de telefonia não encontrada")
    return PhoneSource(**data[carteira])

def upsert_phone_source(ps: PhoneSource):
    data = _load(F_PHONES, {})
    data[ps.carteira] = ps.model_dump()
    _save(F_PHONES, data)


# -----------------------------
# Ranking de Telefones
# -----------------------------
def get_phone_ranking() -> PhoneRankingOrder:
    data = _load(F_RANK, {"campos": ["prioridade", "score", "validade"]})
    return PhoneRankingOrder(**data)

def set_phone_ranking(order: PhoneRankingOrder):
    _save(F_RANK, order.model_dump())


# -----------------------------
# Filtros
# -----------------------------
def list_filtros(carteira: str) -> List[FiltroDef]:
    data = _load(F_FILTROS, {})
    items = data.get(carteira, {})
    return [FiltroDef(**v) for v in items.values()]

def upsert_filtro(fd: FiltroDefUpsert):
    data = _load(F_FILTROS, {})
    data.setdefault(fd.carteira, {})
    data[fd.carteira][fd.id] = FiltroDef(**fd.model_dump()).model_dump()
    _save(F_FILTROS, data)

def delete_filtro(carteira: str, filtro_id: str):
    data = _load(F_FILTROS, {})
    if carteira in data and filtro_id in data[carteira]:
        del data[carteira][filtro_id]
        _save(F_FILTROS, data)
