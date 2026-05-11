# tests/unit/test_database.py
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from src.database.models import Base, Document, DocumentChunk


@pytest.fixture
async def engine():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture
async def session(engine):
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        yield session


@pytest.mark.asyncio
async def test_create_document(session):
    doc = Document(
        filename="test.pdf",
        file_type="pdf",
        file_path="/tmp/test.pdf",
        content_hash="abc123"
    )
    session.add(doc)
    await session.commit()

    assert doc.id is not None
    assert doc.filename == "test.pdf"
    assert doc.created_at is not None


@pytest.mark.asyncio
async def test_create_document_chunk(session):
    doc = Document(
        filename="test.pdf",
        file_type="pdf",
        file_path="/tmp/test.pdf",
        content_hash="abc123"
    )
    session.add(doc)
    await session.flush()

    chunk = DocumentChunk(
        document_id=doc.id,
        chunk_index=0,
        content="This is a test chunk",
        content_type="text",
        metadata_json='{"page": 1}'
    )
    session.add(chunk)
    await session.commit()

    assert chunk.id is not None
    assert chunk.document_id == doc.id
    assert chunk.content == "This is a test chunk"


@pytest.mark.asyncio
async def test_document_chunks_relationship(session):
    doc = Document(
        filename="test.pdf",
        file_type="pdf",
        file_path="/tmp/test.pdf",
        content_hash="abc123"
    )
    session.add(doc)
    await session.flush()

    chunk1 = DocumentChunk(
        document_id=doc.id,
        chunk_index=0,
        content="Chunk 1",
        content_type="text",
        metadata_json='{}'
    )
    chunk2 = DocumentChunk(
        document_id=doc.id,
        chunk_index=1,
        content="Chunk 2",
        content_type="text",
        metadata_json='{}'
    )
    session.add_all([chunk1, chunk2])
    await session.commit()

    await session.refresh(doc, ["chunks"])
    assert len(doc.chunks) == 2


@pytest.mark.asyncio
async def test_document_unique_constraint(session):
    doc1 = Document(
        filename="test1.pdf",
        file_type="pdf",
        file_path="/tmp/test1.pdf",
        content_hash="abc123"
    )
    doc2 = Document(
        filename="test2.pdf",
        file_type="pdf",
        file_path="/tmp/test2.pdf",
        content_hash="abc123"
    )
    session.add(doc1)
    await session.commit()

    session.add(doc2)
    with pytest.raises(Exception):  # IntegrityError
        await session.commit()


@pytest.mark.asyncio
async def test_document_cascade_delete(session):
    doc = Document(
        filename="test.pdf",
        file_type="pdf",
        file_path="/tmp/test.pdf",
        content_hash="abc123"
    )
    session.add(doc)
    await session.flush()

    chunk = DocumentChunk(
        document_id=doc.id,
        chunk_index=0,
        content="Test chunk",
        content_type="text",
        metadata_json='{}'
    )
    session.add(chunk)
    await session.commit()

    await session.delete(doc)
    await session.commit()

    # Verify chunks are deleted
    from sqlalchemy import select
    result = await session.execute(select(DocumentChunk))
    remaining_chunks = result.scalars().all()
    assert len(remaining_chunks) == 0
