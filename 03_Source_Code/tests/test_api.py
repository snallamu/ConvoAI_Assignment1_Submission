from fastapi.testclient import TestClient


def test_api_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setenv("SESSION_DIR", str(tmp_path / "s"))
    monkeypatch.setenv("CLAIMS_DB", str(tmp_path / "c.db"))
    import importlib, app.config, app.api
    importlib.reload(app.config); importlib.reload(app.api)
    c = TestClient(app.api.app)
    assert c.get("/health").json() == {"status": "ok"}
    r = c.post("/chat", json={"session_id": "x", "message": "claim a taxi"}).json()
    assert r["pending_slot"] == "amount"
    assert c.post("/reset/x").json() == {"reset": "x"}


def test_ui_is_served(tmp_path, monkeypatch):
    monkeypatch.setenv("SESSION_DIR", str(tmp_path / "s"))
    monkeypatch.setenv("CLAIMS_DB", str(tmp_path / "c.db"))
    import importlib, app.config, app.api
    importlib.reload(app.config); importlib.reload(app.api)
    c = TestClient(app.api.app)
    page = c.get("/ui/")
    assert page.status_code == 200 and "Expense Claim Assistant" in page.text
    assert c.get("/ui/vendor/vue.global.prod.js").status_code == 200
    assert c.get("/ui/app.js").status_code == 200
