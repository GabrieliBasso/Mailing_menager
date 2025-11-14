from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from contextlib import contextmanager
from typing import Dict, Any, List
from config import settings

# Cria engine do banco
_engine: Engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
)

# Gerencia conexões
@contextmanager
def conn():
    with _engine.connect() as c:
        yield c

# SELECT que retorna lista de dicts
def fetch_all(sql: str, params: Dict[str, Any] | None = None) -> List[dict]:
    with conn() as c:
        res = c.execute(text(sql), params or {})
        cols = res.keys()
        return [dict(zip(cols, row)) for row in res.fetchall()]

# SELECT que retorna apenas primeira coluna como SET
def fetch_set_first_col(sql: str, params: Dict[str, Any] | None = None) -> set:
    with conn() as c:
        res = c.execute(text(sql), params or {})
        return {row[0] for row in res.fetchall()}
