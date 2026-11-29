def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200 and response.json()["status"] == "ok"

def test_no_context_chat(client, monkeypatch):
    from app.api import routes
    monkeypatch.setattr(routes.store, "search", lambda *args: [])
    response = client.post("/chat", json={"question": "What is the policy?"})
    assert response.status_code == 200
    assert "do not contain sufficient" in response.json()["answer"]
    assert response.json()["sources"] == []

def test_chat_api_failure(client, monkeypatch):
    from app.api import routes
    monkeypatch.setattr(routes.store, "search", lambda *args: (_ for _ in ()).throw(RuntimeError("OpenAI missing")))
    assert client.post("/chat", json={"question": "hello"}).status_code == 503

def test_upload_rejects_unsupported(client):
    response = client.post("/documents/upload", files=[("files", ("bad.exe", b"bad", "application/octet-stream"))])
    assert response.status_code == 200
    assert response.json()["results"][0]["status"] == "error"
