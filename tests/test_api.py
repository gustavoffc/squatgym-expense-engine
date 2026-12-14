"""Pruebas de la API con SQLite en memoria (no hace falta PostgreSQL ni Supabase)."""
import importlib

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

MOCK = {"Authorization": "Bearer mock-jwt-token-123"}


def make_client(monkeypatch, allow_mock):
    monkeypatch.setenv("ALLOW_MOCK_AUTH", "true" if allow_mock else "false")
    monkeypatch.setenv("SUPABASE_URL", "")
    monkeypatch.setenv("SUPABASE_KEY", "")
    import app.core.auth as auth
    importlib.reload(auth)
    import app.routes.expenses as routes
    importlib.reload(routes)
    import main
    importlib.reload(main)
    from app.core.database import get_session

    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    SQLModel.metadata.create_all(engine)

    def session_override():
        with Session(engine) as s:
            yield s

    main.app.dependency_overrides[get_session] = session_override
    return TestClient(main.app)


def test_raiz_responde(monkeypatch):
    assert make_client(monkeypatch, True).get("/").json()["status"] == "ok"


def test_token_de_prueba_rechazado_si_no_se_habilita(monkeypatch):
    c = make_client(monkeypatch, allow_mock=False)
    assert c.get("/expenses/", headers=MOCK).status_code == 401


def test_sin_token_no_hay_acceso(monkeypatch):
    c = make_client(monkeypatch, allow_mock=True)
    assert c.get("/expenses/").status_code in (401, 403)


def test_auditar_comprobante_listar_y_exportar_pdf(monkeypatch):
    c = make_client(monkeypatch, allow_mock=True)
    r = c.post("/expenses/audit-raw", params={"raw_text": "Insumos de Limpieza CUIT 30-12345678-9 total $ 1520.50"}, headers=MOCK)
    assert r.status_code == 201
    gasto = r.json()
    assert gasto["amount"] == pytest.approx(1520.50)
    assert gasto["tax_id"] == "30-12345678-9"
    assert gasto["category"] == "Sanitación y Limpieza"

    assert len(c.get("/expenses/", headers=MOCK).json()) == 1

    pdf = c.get("/expenses/export-pdf", headers=MOCK)
    assert pdf.status_code == 200
    assert pdf.headers["content-type"] == "application/pdf"
    assert pdf.content.startswith(b"%PDF")
