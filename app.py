"""Projeto 1 — Chat com histórico de conversas (Gradio + streaming).

- LLM via `shared.llm` (Ollama local ou Groq, conforme o .env).
- Histórico persistido em SQLite (`db.py`): conversas salvas e recarregáveis.

Rodar:  python app.py   (precisa do backend de LLM no ar, ex.: Ollama)
"""
from __future__ import annotations

import pathlib
import sys

# Torna `shared` e `db` importáveis tanto no layout local (shared/ é irmão da
# pasta do projeto) quanto no HF Spaces (shared/ no mesmo diretório do app).
HERE = pathlib.Path(__file__).resolve().parent
for _p in (HERE, HERE.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import gradio as gr  # noqa: E402

import db  # noqa: E402
from shared.llm import chat_stream  # noqa: E402

SYSTEM_PROMPT = {
    "role": "system",
    "content": "Você é um assistente útil e direto. Responda em português.",
}


def _choices() -> list[tuple[str, int]]:
    """Lista de conversas para o dropdown: (rótulo, id)."""
    return [(f"{c['title']}  ·  #{c['id']}", c["id"]) for c in db.list_conversations()]


def initial_load():
    db.init_db()
    return gr.update(choices=_choices(), value=None), [], None


def on_new():
    """Inicia uma conversa nova (criada de fato no 1º envio)."""
    return [], None, ""


def on_load_conv(conv_id):
    if conv_id is None:
        return [], None
    msgs = db.get_messages(conv_id)
    return [{"role": m["role"], "content": m["content"]} for m in msgs], conv_id


def refresh_dropdown(conv_id):
    return gr.update(choices=_choices(), value=conv_id)


def on_submit(message, chatbot, conv_id):
    message = (message or "").strip()
    if not message:
        yield chatbot, conv_id, ""
        return

    if conv_id is None:
        conv_id = db.create_conversation(message[:50])
    db.add_message(conv_id, "user", message)

    chatbot = chatbot + [
        {"role": "user", "content": message},
        {"role": "assistant", "content": ""},
    ]
    history_for_llm = [SYSTEM_PROMPT] + [
        {"role": m["role"], "content": m["content"]} for m in chatbot[:-1]
    ]

    acc = ""
    try:
        for piece in chat_stream(history_for_llm):
            acc += piece
            chatbot[-1]["content"] = acc
            yield chatbot, conv_id, ""
    except Exception as exc:  # backend fora do ar / modelo ausente
        acc = f"⚠️ Erro ao falar com o LLM: {exc}"
        chatbot[-1]["content"] = acc

    db.add_message(conv_id, "assistant", acc)
    yield chatbot, conv_id, ""


with gr.Blocks(title="Projeto 1 — Chat") as demo:
    gr.Markdown("# 💬 Chat com histórico\nLLM grátis/local via SDK `openai`.")
    conv_state = gr.State(None)

    with gr.Row():
        with gr.Column(scale=1):
            conv_dropdown = gr.Dropdown(label="Conversas salvas", choices=[], value=None)
            new_btn = gr.Button("➕ Nova conversa")
        with gr.Column(scale=3):
            chatbot = gr.Chatbot(height=460, label="Conversa")
            msg = gr.Textbox(placeholder="Escreva e tecle Enter…", label="Mensagem")
            send_btn = gr.Button("Enviar", variant="primary")

    outputs = [chatbot, conv_state, msg]
    msg.submit(on_submit, [msg, chatbot, conv_state], outputs).then(
        refresh_dropdown, conv_state, conv_dropdown
    )
    send_btn.click(on_submit, [msg, chatbot, conv_state], outputs).then(
        refresh_dropdown, conv_state, conv_dropdown
    )
    new_btn.click(on_new, None, outputs)
    conv_dropdown.change(on_load_conv, conv_dropdown, [chatbot, conv_state])
    demo.load(initial_load, None, [conv_dropdown, chatbot, conv_state])


if __name__ == "__main__":
    demo.launch()
