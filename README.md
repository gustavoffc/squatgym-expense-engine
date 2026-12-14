# SquatGym Expense Engine

[![tests](../../actions/workflows/tests.yml/badge.svg)](../../actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

REST API that turns raw supplier receipts from a gym chain (cleaning, equipment maintenance, utilities) into
structured expense records, stores them in PostgreSQL and exports an executive **PDF report**.
It is the expense side of **SquatGym**, the gym management system from my university coursework.

## Endpoints

All `/expenses` routes require a `Bearer` token validated against **Supabase Auth**.

| Method | Route | What it does |
|---|---|---|
| `GET` | `/` | Health check |
| `POST` | `/expenses/audit-raw?raw_text=...` | Extracts supplier, category, amount and tax ID (CUIT) from the receipt text and stores the expense |
| `GET` | `/expenses/` | Lists stored expenses |
| `GET` | `/expenses/export-pdf` | Downloads a PDF summary built with ReportLab |

Interactive docs at `http://localhost:8000/docs` (OpenAPI / Swagger).

## Run it

```bash
git clone https://github.com/gustavoffc/squatgym-expense-engine.git
cd squatgym-expense-engine
cp .env.example .env        # fill in Supabase, or set ALLOW_MOCK_AUTH=true for local testing
docker compose up --build
```

For local testing without Supabase, set `ALLOW_MOCK_AUTH=true` and send `Authorization: Bearer mock-jwt-token-123`.
That shortcut is **off by default** and must never be enabled in a deployed environment.

## Tests

```bash
pip install -r requirements.txt -r requirements-dev.txt
DATABASE_URL=sqlite:// pytest -q
```

They run against in-memory SQLite: auth rules (no token, mock token disabled by default), receipt parsing,
listing and the PDF export.

## Stack and design

- **FastAPI** routes with dependency-injected auth and DB sessions
- **SQLModel / SQLAlchemy** on **PostgreSQL 15**
- **ReportLab** for the PDF report
- **Docker Compose** for the API and the database, with a health check

### About the receipt parser

`app/services/llm_auditor.py` is the single place where receipt text becomes structured data. Today it uses
**regular expressions and simple rules** (amount, CUIT, category by keywords) as a stand-in. It was designed so that
an LLM call returning the same JSON shape can replace it without touching the routes.

## License

MIT
