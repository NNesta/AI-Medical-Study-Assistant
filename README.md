# AI Study Assistant API (v2 - layered architecture + database)

A **FastAPI backend** that powers a stateful, medical-only AI chatbot for
doctors and medical students, using **Anthropic's Claude
(`claude-haiku-4-5-20251001`)**.

This version upgrades the original single-file design into a proper
layered architecture: a real database (SQLAlchemy models + Alembic
migrations) instead of an in-memory dict, Pydantic schemas fully
separated from ORM models, and typed settings via `pydantic-settings`.

---

## What it does

- Answers medical questions (diseases, diagnosis, treatment, pharmacology, etc.)
- **Remembers the conversation** across multiple turns, persisted in a database
- Politely **declines non-medical questions** and steers back to the
  medical topic that was active before the interruption
- Exposes everything through a versioned REST API with interactive **Swagger docs**

---

## Project structure

```
ai-study-assistant/
├── alembic/                        # Database migrations
│   ├── versions/
│   │   └── 0001_create_conversations_and_messages.py
│   ├── env.py                      # wires Alembic to our settings + models
│   └── script.py.mako              # template for new migration files
├── alembic.ini
├── app/
│   ├── main.py                     # FastAPI app instance, mounts the v1 router
│   ├── core/
│   │   ├── config.py                # pydantic-settings Settings (env vars / .env)
│   │   └── prompts.py               # the medical-only system prompt
│   ├── db/
│   │   ├── base_class.py            # SQLAlchemy declarative Base
│   │   ├── base.py                  # imports Base + all models (used by Alembic)
│   │   └── session.py               # engine + SessionLocal factory
│   ├── models/                      # SQLAlchemy ORM models (how data is stored)
│   │   ├── conversation.py
│   │   └── message.py
│   ├── schemas/                     # Pydantic schemas (how data looks over the API)
│   │   ├── chat.py
│   │   ├── message.py
│   │   ├── session.py
│   │   └── health.py
│   ├── crud/
│   │   └── conversation.py          # all raw DB queries live here, nowhere else
│   ├── services/
│   │   ├── claude_client.py         # the one place that calls the Anthropic API
│   │   └── conversation_service.py  # orchestrates crud + claude_client per request
│   └── api/
│       ├── deps.py                  # get_db() dependency
│       └── v1/
│           ├── api.py                # combines all endpoint routers
│           └── endpoints/
│               ├── chat.py
│               ├── sessions.py
│               └── health.py
├── demo_conversation.py             # plays out the full 15-turn exercise scenario
├── requirements.txt
├── .env.example
└── README.md
```

### Why this layering?

| Layer        | Responsibility                                              |
|--------------|---------------------------------------------------------------|
| `models/`    | How data is stored (SQLAlchemy tables)                        |
| `schemas/`   | How data looks over the API (Pydantic, request/response)      |
| `crud/`      | Raw database queries - the only place using a `Session` directly |
| `services/`  | Business logic: talks to `crud/` and to Claude, has no HTTP knowledge |
| `api/`       | HTTP routing only - parses the request, calls a service, returns the response |

Each layer only knows about the one below it. A route never touches
SQLAlchemy directly, and `crud/` never knows anything about HTTP or Claude.
This is a very common structure (you'll recognize it from the official
FastAPI full-stack template) and makes it easy to test each layer in
isolation or swap one out later.

---

## How conversation memory works

1. `POST /api/v1/chat` with no `session_id` creates a new `Conversation`
   row in the database and returns its `id` as `session_id`.
2. Every message (student and assistant) is stored as a `Message` row
   linked to that conversation.
3. On each turn, `conversation_service.send_message()`:
   - saves the student's new message,
   - loads the conversation's recent history from the DB (trimmed to
     `MAX_HISTORY_MESSAGES`),
   - sends that full history to Claude via `services/claude_client.py`,
   - saves Claude's reply.
4. Because the full history is sent every time, Claude can "remember"
   earlier turns - e.g. which disease was being discussed - even after
   an unrelated question interrupts the flow. The `system` prompt (see
   `app/core/prompts.py`) explicitly instructs Claude to track the
   active medical topic and redirect off-topic questions back to it.

Unlike the in-memory version, this history now **survives server
restarts** since it's persisted to a real database.

---

## Setup

### 1. Install dependencies

```bash
cd ai-study-assistant
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env`:

```
ANTHROPIC_API_KEY=sk-ant-your-real-key-here
DATABASE_URL=sqlite:///./study_assistant.db
```

All settings are loaded and validated by `app/core/config.py` using
`pydantic-settings` - typos or missing required values fail fast at
startup instead of silently breaking later. `DATABASE_URL` defaults to
a local SQLite file, so it works out of the box with zero extra setup;
switch it to a Postgres URL any time (see the commented example in
`.env.example`) without touching any application code.

### 3. Run the database migrations

```bash
alembic upgrade head
```

This creates the `conversations` and `messages` tables (see
`alembic/versions/0001_create_conversations_and_messages.py`).

### 4. Run the server

```bash
uvicorn app.main:app --reload
```

The API is now running at **http://127.0.0.1:8000**

---

## Working with Alembic (migrations)

| Command                                              | What it does                                   |
|-------------------------------------------------------|-------------------------------------------------|
| `alembic upgrade head`                                | Apply all migrations (run this after cloning)   |
| `alembic downgrade -1`                                | Roll back the last migration                    |
| `alembic revision --autogenerate -m "add X column"`   | Generate a new migration from model changes     |
| `alembic history`                                     | List all migrations                              |
| `alembic current`                                     | Show which migration the DB is currently on     |

**Typical workflow when you change a model:**
1. Edit/add a model under `app/models/` (and import it in `app/db/base.py`
   if it's a brand-new file).
2. Run `alembic revision --autogenerate -m "describe the change"`.
3. Review the generated file in `alembic/versions/` (autogenerate is
   good, not perfect - always check it).
4. Run `alembic upgrade head` to apply it.

---

## Interactive API docs (Swagger)

FastAPI auto-generates these from the code, no extra setup needed:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc
- **Raw OpenAPI schema:** http://127.0.0.1:8000/openapi.json

Open `/docs` and use the "Try it out" button on `POST /api/v1/chat` to
talk to the assistant directly from the browser.

---

## Endpoints

All endpoints are versioned under `/api/v1`.

| Method | Path                             | Description                                    |
|--------|----------------------------------|--------------------------------------------------|
| GET    | `/api/v1/health`                 | Health check, reports the configured model       |
| POST   | `/api/v1/chat`                   | Send a message, get a reply (creates/continues a session) |
| GET    | `/api/v1/sessions/{session_id}`  | View the full history of a conversation           |
| DELETE | `/api/v1/sessions/{session_id}`  | Delete a conversation                             |

### Example: start a conversation

```bash
curl -X POST http://127.0.0.1:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Can you compare diabetes, hypertension, and asthma?"}'
```

Response:

```json
{
  "session_id": "b6b6c1f0-1234-4a5b-9abc-1234567890ab",
  "reply": "Sure! Here's a quick comparison...",
  "turn_count": 1
}
```

### Example: continue the same conversation

```bash
curl -X POST http://127.0.0.1:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
        "session_id": "b6b6c1f0-1234-4a5b-9abc-1234567890ab",
        "message": "Let'\''s dig deeper into diabetes."
      }'
```

### Example: an off-topic interruption

```bash
curl -X POST http://127.0.0.1:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
        "session_id": "b6b6c1f0-1234-4a5b-9abc-1234567890ab",
        "message": "What'\''s the weather like today?"
      }'
```

The assistant will decline and steer the conversation back to diabetes,
since that's the topic that was active in this session (fetched from the
database, not from memory).

---

## Running the full demo scenario

`demo_conversation.py` automates the exact 15-turn scenario from the
exercise (multiple diseases -> pick one -> weather interruption ->
back to the disease -> causes/symptoms/diagnosis/stages/treatment/
prevention/complications/management/medications/lifestyle -> follow-ups).

With the server running (and migrations applied) in one terminal, in
another terminal run:

```bash
python demo_conversation.py
```

It prints every turn of the conversation to the console and, at the
end, gives you the `session_id` so you can also inspect the full stored
history via `GET /api/v1/sessions/{session_id}`.

---

## Design notes

- **Separated Pydantic schemas vs. SQLAlchemy models**: `app/models/`
  describes storage, `app/schemas/` describes the API contract. This
  keeps database concerns (columns, relationships, cascades) from
  leaking into what the client sees, and vice versa.
- **`pydantic-settings` for config**: all env vars are declared, typed,
  and validated in one `Settings` class (`app/core/config.py`) - no more
  scattered `os.getenv()` calls.
- **Alembic for migrations**: schema changes are tracked as code, are
  reviewable in pull requests, and can be applied/rolled back safely in
  any environment.
- **The system prompt does the heavy lifting** for the "medical-only"
  and "remember the active topic" behavior - no manual keyword
  filtering or regex hacks required.
- **Thin routes, fat services**: `app/api/v1/endpoints/*.py` files are
  short on purpose - they parse input, call a service function, and
  shape the response. All real logic lives in `app/services/`, which
  makes it straightforward to unit test without spinning up FastAPI.
