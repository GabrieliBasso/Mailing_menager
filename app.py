from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any
import csv
import json

from models import GenerateMailingRequest

# =========================
# LOCAL DO FRONTEND
# =========================
HERE = Path(__file__).resolve().parent
FRONTEND_DIR = HERE / "frontend"
FRONTEND_DIR.mkdir(exist_ok=True)

MAILINGS_DIR = HERE / "mailings"
MAILINGS_DIR.mkdir(exist_ok=True)

# =========================
# BASE DEMO (100 REGISTROS)
# =========================
BASE_COLUMNS = [
    "nome_cliente",
    "cnpj_cpf",
    "campoconcatenado",
    "extra1",
    "extra2",
    "extra3",
    "extra4",
    "extra5",
    "extra6",
    "telefone_1",
    "telefone_2",
    "telefone_3",
    "telefone_4",
    "telefone_5",
]

PHONE_FIELDS = ["telefone_1", "telefone_2", "telefone_3", "telefone_4", "telefone_5"]


def _criar_base_ficticia() -> List[Dict[str, Any]]:
    """
    Gera 100 linhas fictícias divididas em 4 filtros (25 cada).
    """
    linhas: List[Dict[str, Any]] = []

    for i in range(1, 101):
        cpf = f"{i:011d}"
        nome = f"CLIENTE {i:03d}"
        contrato = 19000000 + i
        grupo = ((i - 1) // 25) + 1  # 1..4

        tel1 = f"9{(i % 10)}{(i % 7)}{(i % 9)}{i:04d}".rjust(11, "9")
        tel2 = f"9{(i % 5)}{(i % 3)}{(i % 8)}{i:04d}".rjust(11, "8")
        tel3 = f"9{(i % 4)}{(i % 6)}{(i % 2)}{i:04d}".rjust(11, "7")

        linhas.append(
            {
                "nome_cliente": nome,
                "cnpj_cpf": cpf,
                "campoconcatenado": f"BOTICARIO!{cpf}!{nome}!{contrato}",
                "extra1": "NA",
                "extra2": "NA",
                "extra3": "NA",
                "extra4": "NA",
                "extra5": "NA",
                "extra6": "NA",
                "telefone_1": tel1,
                "telefone_2": tel2,
                "telefone_3": tel3,
                "telefone_4": "",
                "telefone_5": "",
                "_grupo": grupo,
            }
        )

    return linhas


FAKE_BASE = _criar_base_ficticia()
print("### CARREGOU APP DEMO 100 LINHAS ###")

FILTROS_DEMO = {
    "Boticario": [
        {"id": "f1", "nome": "Grupo 1 (1–25)", "sql": "-- demo 1"},
        {"id": "f2", "nome": "Grupo 2 (26–50)", "sql": "-- demo 2"},
        {"id": "f3", "nome": "Grupo 3 (51–75)", "sql": "-- demo 3"},
        {"id": "f4", "nome": "Grupo 4 (76–100)", "sql": "-- demo 4"},
    ]
}

CARTEIRAS = [{"nome": "Boticario"}]


# =========================
# FILTROS (ordem 1 → 4)
# =========================
def _aplicar_filtros_demo(filtros_ordenados: List[str]) -> List[Dict[str, Any]]:
    if not filtros_ordenados:
        base_filtrada = list(FAKE_BASE)
    else:
        mapa = {"f1": 1, "f2": 2, "f3": 3, "f4": 4}
        vistos = set()
        base_filtrada = []

        for fid in filtros_ordenados:
            g = mapa.get(fid)
            if g and g not in vistos:
                vistos.add(g)
                base_filtrada.extend([r for r in FAKE_BASE if r["_grupo"] == g])

    # remove coluna interna
    saida = []
    for r in base_filtrada:
        saida.append({col: r.get(col, "") for col in BASE_COLUMNS})
    return saida


# =========================
# REORDENAÇÃO DE TELEFONES
# =========================
def _reordenar_telefones(linhas: List[Dict[str, Any]], ordem_telefones: List[str] | None):
    if not ordem_telefones:
        return linhas

    ordem_valid = [f for f in ordem_telefones if f in PHONE_FIELDS]
    if not ordem_valid:
        return linhas

    resultado = []
    for row in linhas:
        base_ph = {f: row.get(f, "") for f in PHONE_FIELDS}
        novo = dict(row)
        for f in PHONE_FIELDS:
            novo[f] = ""

        for idx, src in enumerate(ordem_valid):
            if idx < len(PHONE_FIELDS):
                novo[PHONE_FIELDS[idx]] = base_ph.get(src, "")

        resultado.append(novo)

    return resultado


# =========================
# GERAÇÃO FINAL
# =========================
def _gerar_mailing(req: GenerateMailingRequest):
    linhas = _aplicar_filtros_demo(req.filtros_ordenados or [])
    linhas = _reordenar_telefones(linhas, req.ordem_telefones)
    return linhas


# =========================
# FASTAPI
# =========================
app = FastAPI(title="PG Mailing Manager API – DEMO", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


# =========================
# ROOT (SERVE INDEX)
# =========================
@app.get("/", response_class=HTMLResponse)
def root():
    index = FRONTEND_DIR / "index.html"
    if not index.exists():
        return HTMLResponse("Frontend não encontrado.", status_code=200)

    html = index.read_text(encoding="utf-8")
    html = (
        html.replace('src="app.js"', 'src="/static/app.js"')
        .replace('href="styles.css"', 'href="/static/styles.css"')
        .replace('src="pg-logo.png"', 'src="/static/pg-logo.png"')
    )
    return html


# =========================
# ENDPOINTS
# =========================
@app.get("/api/carteiras")
def list_carteiras():
    return CARTEIRAS


@app.get("/api/{carteira}/filtros")
def list_filtros(carteira: str):
    return FILTROS_DEMO.get(carteira, [])


@app.get("/api/admin/phone-ranking")
def get_phone_ranking():
    return {"campos": PHONE_FIELDS}


@app.post("/api/admin/carteiras")
def salvar_carteira_admin(payload: dict):
    return {"ok": True, "nome": payload.get("nome", "")}


# =========================
# PREVIEW
# =========================
@app.post("/api/mailing/preview")
def preview_mailing(req: GenerateMailingRequest):
    linhas = _gerar_mailing(req)
    return {"total": len(linhas), "linhas": linhas[:10]}


# =========================
# EXPORTAÇÃO / SALVAR
# =========================
def _save_mailing_files(carteira: str, linhas: List[Dict[str, Any]], req: GenerateMailingRequest):
    data_str = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    pasta = MAILINGS_DIR / carteira
    pasta.mkdir(parents=True, exist_ok=True)

    json_path = pasta / f"mailing_{data_str}.json"
    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump(req.model_dump(), jf, ensure_ascii=False, indent=2)

    csv_path = pasta / f"mailing_{data_str}.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as cf:
        w = csv.DictWriter(cf, fieldnames=BASE_COLUMNS)
        w.writeheader()
        for row in linhas:
            w.writerow(row)

    return csv_path


@app.post("/api/mailing/export")
def export_mailing(req: GenerateMailingRequest):
    linhas = _gerar_mailing(req)
    csv_path = _save_mailing_files(req.carteira, linhas, req)
    return FileResponse(csv_path, filename=csv_path.name)


# =========================
# LISTAR / REPROCESS
# =========================
@app.get("/api/mailing/list/{carteira}")
def listar_mailings(carteira: str):
    pasta = MAILINGS_DIR / carteira
    if not pasta.exists():
        return {"files": []}

    rows = []
    for arq in sorted(pasta.glob("mailing_*.csv"), reverse=True):
        date_tag = arq.stem.replace("mailing_", "")
        try:
            total = max(sum(1 for _ in open(arq, "r", encoding="utf-8")) - 1, 0)
        except:
            total = 0

        rows.append(
            {
                "date": date_tag,
                "total": total,
                "reprocessable": arq.with_suffix(".json").exists(),
            }
        )

    return {"files": rows}


@app.get("/api/mailing/reprocess")
def reprocessar(carteira: str, date: str):
    pasta = MAILINGS_DIR / carteira
    json_path = pasta / f"mailing_{date}.json"
    if not json_path.exists():
        raise HTTPException(404, "JSON do mailing não encontrado.")

    data = json.loads(json_path.read_text(encoding="utf-8"))
    req = GenerateMailingRequest(**data)
    linhas = _gerar_mailing(req)

    csv_path = _save_mailing_files(req.carteira, linhas, req)
    return FileResponse(csv_path, filename=csv_path.name)


# =========================
# HEALTHCHECK
# =========================
@app.get("/health")
def health():
    return {"ok": True}


# =========================
# MAIN
# =========================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=9001, reload=True)
