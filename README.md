# Chat com histórico (Gradio + streaming)

Chat em Gradio com **streaming** e **histórico persistente** (SQLite). O LLM vem
de `shared/llm.py` (Ollama local por padrão; Groq no deploy). Demonstra: SDK
`openai`, mensagens/roles, streaming e persistência.

## Rodar local

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # ajuste se quiser usar Groq em vez de Ollama
python app.py
```

(Linux/macOS: `source .venv/bin/activate` e `cp .env.example .env`.)

Abre em http://127.0.0.1:7860. Por padrão precisa do **Ollama** no ar
(`ollama serve`, com o modelo `llama3.2:3b`). Conversas ficam em
`chat_history.sqlite` e reaparecem no dropdown "Conversas salvas" mesmo após
reiniciar.

## Arquivos

- `app.py` — UI Gradio (Blocks): dropdown de conversas, chat com streaming.
- `db.py` — camada SQLite (conversations + messages).
- `shared/` — `config.py` (lê o `.env`) + `llm.py` (cliente OpenAI-compatível).
- `requirements.txt` — dependências mínimas.

## Deploy grátis no Hugging Face Spaces

O Space não alcança seu Ollama local, então lá o LLM aponta para **Groq free**.

1. Crie conta em https://huggingface.co e um **Space** (SDK: *Gradio*).
2. Suba `app.py`, `db.py`, `requirements.txt` e a pasta `shared/` para a raiz do
   Space (o `app.py` já procura `shared/` no mesmo diretório e no diretório pai).
3. Em **Settings → Variables and secrets** do Space, defina:
   - `OPENAI_BASE_URL = https://api.groq.com/openai/v1`
   - `OPENAI_API_KEY  = <sua chave grátis do Groq>`  (marque como *secret*)
   - `CHAT_MODEL      = llama-3.1-8b-instant`
4. O Space builda e publica uma URL pública.

> Chave grátis do Groq: https://console.groq.com (sem cartão).
>
> Nota: o Space não tem disco persistente por padrão — o `chat_history.sqlite`
> é reiniciado a cada restart do Space.
