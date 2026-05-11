# tests/unit/test_api.py
import pytest
from httpx import AsyncClient, ASGITransport
from src.api.app import create_app


@pytest.fixture
def app():
    return create_app()


@pytest.fixture
async def client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.mark.asyncio
async def test_root(client):
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Creative RAG API"
    assert data["docs"] == "/docs"


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_upload_document(client, tmp_path):
    # Create a test file
    test_file = tmp_path / "test.txt"
    test_file.write_text("Hello World")

    with open(test_file, "rb") as f:
        response = await client.post(
            "/api/documents/upload",
            files={"file": ("test.txt", f, "text/plain")}
        )

    assert response.status_code == 200
    data = response.json()
    assert "document_id" in data
    assert data["filename"] == "test.txt"


@pytest.mark.asyncio
async def test_search(client):
    response = await client.post(
        "/api/search",
        json={"query": "test query", "top_k": 5}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data


@pytest.mark.asyncio
async def test_chat(client):
    response = await client.post(
        "/api/chat",
        json={"message": "Hello"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert "conversation_id" in data


@pytest.mark.asyncio
async def test_list_documents(client):
    response = await client.get("/api/documents/")
    assert response.status_code == 200
    data = response.json()
    assert "documents" in data
