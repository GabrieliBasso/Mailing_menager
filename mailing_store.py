import json
from datetime import datetime
from pathlib import Path
from hashlib import sha256
from typing import List, Dict
import pandas as pd

# Pasta onde os mailings ficam salvos
DATA_DIR = Path(__file__).parent / "data" / "mailings"
DATA_DIR.mkdir(parents=True, exist_ok=True)


# -------------------------------------
# HASH para comparar registros
# -------------------------------------
def _hash_row(row: Dict, key_fields: List[str]) -> str:
    base = "|".join(str(row.get(k, "")) for k in key_fields)
    return sha256(base.encode("utf-8")).hexdigest()


def _file_today(carteira: str) -> Path:
    today = datetime.now().strftime("%Y-%m-%d")
    safe_name = carteira.replace("/", "_").replace("\\", "_")
    return DATA_DIR / f"{safe_name}_{today}.json"


# -------------------------------------
# Salvar mailing incremental
# -------------------------------------
def save_mailing(carteira: str, linhas: List[Dict], key_fields: List[str]):
    """
    Salva um mailing do dia.
    - se já existir mailing do dia, grava só as linhas novas (por hash)
    - retorna dict com {saved, total}
    """
    path = _file_today(carteira)
    new_df = pd.DataFrame(linhas)

    if not new_df.empty and key_fields:
        new_df["_hash"] = new_df.apply(lambda r: _hash_row(r, key_fields), axis=1)
    else:
        new_df["_hash"] = ""

    # se existe mailing anterior
    if path.exists():
        old_df = pd.read_json(path)
        old_hashes = set(old_df["_hash"]) if "_hash" in old_df else set()

        # somente linhas novas
        delta_df = new_df[~new_df["_hash"].isin(old_hashes)]

        if delta_df.empty:
            return {"saved": 0, "total": int(len(old_df))}

        final_df = pd.concat([old_df, delta_df], ignore_index=True)
        final_df.to_json(path, orient="records", force_ascii=False, indent=2)
        return {"saved": int(len(delta_df)), "total": int(len(final_df))}

    else:
        # primeiro mailing do dia
        new_df.to_json(path, orient="records", force_ascii=False, indent=2)
        return {"saved": int(len(new_df)), "total": int(len(new_df))}


# -------------------------------------
# Ler mailing salvo
# -------------------------------------
def load_mailing(carteira: str) -> List[Dict]:
    path = _file_today(carteira)
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
