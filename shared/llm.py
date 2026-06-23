"""Fábrica de client OpenAI + helpers de chat e embeddings.

Todo o código dos projetos passa por aqui. Trocar Ollama <-> Groq é só mudar o
.env; a interface (SDK `openai`) é a mesma de quem usa a OpenAI de verdade.
"""
from __future__ import annotations

from typing import Iterator

from openai import OpenAI

from . import config


def get_client() -> OpenAI:
    """Cria um client OpenAI apontando para o backend configurado no .env."""
    return OpenAI(base_url=config.OPENAI_BASE_URL, api_key=config.OPENAI_API_KEY)


def chat(messages: list[dict], model: str | None = None, **kwargs) -> str:
    """Chamada de chat simples — retorna o texto completo da resposta.

    `messages`: lista no formato OpenAI, ex.:
        [{"role": "system", "content": "..."},
         {"role": "user", "content": "Olá"}]
    """
    client = get_client()
    resp = client.chat.completions.create(
        model=model or config.CHAT_MODEL,
        messages=messages,
        **kwargs,
    )
    return resp.choices[0].message.content or ""


def chat_stream(messages: list[dict], model: str | None = None, **kwargs) -> Iterator[str]:
    """Versão em streaming — gera os pedaços (tokens) conforme chegam."""
    client = get_client()
    stream = client.chat.completions.create(
        model=model or config.CHAT_MODEL,
        messages=messages,
        stream=True,
        **kwargs,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta


def embed(texts: list[str], model: str | None = None) -> list[list[float]]:
    """Gera embeddings para uma lista de textos (usado no RAG)."""
    client = get_client()
    resp = client.embeddings.create(
        model=model or config.EMBED_MODEL,
        input=texts,
    )
    return [item.embedding for item in resp.data]


if __name__ == "__main__":
    # Smoke test: confirma que a base funciona ponta a ponta.
    print(f"Backend: {config.OPENAI_BASE_URL}  |  modelo: {config.CHAT_MODEL}")
    print("Resposta:")
    for piece in chat_stream(
        [{"role": "user", "content": "Responda em uma frase: o que é um AI Engineer?"}]
    ):
        print(piece, end="", flush=True)
    print()
