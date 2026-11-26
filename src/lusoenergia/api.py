"""API FastAPI para disponibilização dos artefactos e estado dos dados."""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import json
from lusoenergia.config import raiz_do_repo

app = FastAPI(title="LusoEnergia Backend API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def healthcheck():
    """Confirma que o backend Python está ativo e comunicável."""
    return {"status": "ok", "app": "LusoEnergia"}


@app.get("/api/artifacts/{artefacto_nome}")
def obter_artefacto(artefacto_nome: str):
    """Serve ficheiros JSON pré-calculados garantindo zero lógica analítica no React."""
    raiz = raiz_do_repo()
    caminho = raiz / "dashboard" / "public" / "artifacts" / f"{artefacto_nome}.json"

    if not caminho.exists():
        caminho = raiz / "results" / f"{artefacto_nome}.json"

    if not caminho.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Artefacto {artefacto_nome} não encontrado."
        )

    with open(caminho, "r", encoding="utf-8") as f:
        return json.load(f)
