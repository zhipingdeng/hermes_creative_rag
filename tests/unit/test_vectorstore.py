# tests/unit/test_vectorstore.py
import pytest
import numpy as np
from src.vectorstore.faiss_store import FAISSStore


@pytest.fixture
def store():
    return FAISSStore(dimension=128)


@pytest.mark.asyncio
async def test_add_documents(store):
    embeddings = [np.random.rand(128).tolist() for _ in range(3)]
    metadatas = [{"source": f"doc_{i}"} for i in range(3)]
    ids = await store.add_documents(
        embeddings=embeddings,
        metadatas=metadatas,
        documents=["Document 1", "Document 2", "Document 3"]
    )
    assert len(ids) == 3
    assert store.count() == 3


@pytest.mark.asyncio
async def test_search(store):
    embeddings = [np.random.rand(128).tolist() for _ in range(5)]
    await store.add_documents(
        embeddings=embeddings,
        metadatas=[{"i": i} for i in range(5)],
        documents=[f"Doc {i}" for i in range(5)]
    )

    query_embedding = np.random.rand(128).tolist()
    results = await store.search(query_embedding, k=3)
    assert len(results) == 3
    assert all("score" in r for r in results)
    assert all("document" in r for r in results)


@pytest.mark.asyncio
async def test_search_empty(store):
    query_embedding = np.random.rand(128).tolist()
    results = await store.search(query_embedding, k=5)
    assert len(results) == 0


@pytest.mark.asyncio
async def test_delete_documents(store):
    embeddings = [np.random.rand(128).tolist() for _ in range(3)]
    ids = await store.add_documents(
        embeddings=embeddings,
        metadatas=[{"i": i} for i in range(3)],
        documents=["Doc 0", "Doc 1", "Doc 2"]
    )
    await store.delete([ids[0]])
    assert store.count() == 2


@pytest.mark.asyncio
async def test_delete_nonexistent(store):
    embeddings = [np.random.rand(128).tolist() for _ in range(2)]
    await store.add_documents(
        embeddings=embeddings,
        metadatas=[{"i": i} for i in range(2)],
        documents=["Doc 0", "Doc 1"]
    )
    await store.delete(["nonexistent-id"])
    assert store.count() == 2


@pytest.mark.asyncio
async def test_save_and_load(store, tmp_path):
    embeddings = [np.random.rand(128).tolist() for _ in range(3)]
    await store.add_documents(
        embeddings=embeddings,
        metadatas=[{"i": i} for i in range(3)],
        documents=["Doc 0", "Doc 1", "Doc 2"]
    )

    save_path = str(tmp_path / "test_index")
    await store.save(save_path)

    # Create new store and load
    new_store = FAISSStore(dimension=128, index_path=save_path)
    await new_store.load()

    assert new_store.count() == 3
    assert new_store.documents == ["Doc 0", "Doc 1", "Doc 2"]
