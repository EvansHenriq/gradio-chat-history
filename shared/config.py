"""Configuração central lida do .env (com defaults para Ollama local).

Importado por todos os projetos. Um único lugar para trocar de provedor de LLM
ou de banco — sem mexer no código dos projetos.
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Raiz do workspace = pasta que contém este pacote `shared`.
ROOT = Path(__file__).resolve().parents[1]

# Carrega o .env da raiz (se existir). Não sobrescreve vars já definidas no SO.
load_dotenv(ROOT / ".env", override=False)


def _get(name: str, default: str) -> str:
    val = os.getenv(name)
    return val if val else default


# --- LLM (backend OpenAI-compatível) ---
OPENAI_BASE_URL = _get("OPENAI_BASE_URL", "http://localhost:11434/v1")
OPENAI_API_KEY = _get("OPENAI_API_KEY", "ollama")
CHAT_MODEL = _get("CHAT_MODEL", "llama3.2:3b")
EMBED_MODEL = _get("EMBED_MODEL", "nomic-embed-text")

# --- Postgres + pgvector (Projeto 2) ---
PG_HOST = _get("PG_HOST", "localhost")
PG_PORT = int(_get("PG_PORT", "5432"))
PG_DB = _get("PG_DB", "ragdb")
PG_USER = _get("PG_USER", "raguser")
PG_PASSWORD = _get("PG_PASSWORD", "ragpass")


def pg_dsn() -> str:
    """String de conexão libpq para psycopg."""
    return (
        f"host={PG_HOST} port={PG_PORT} dbname={PG_DB} "
        f"user={PG_USER} password={PG_PASSWORD}"
    )
