# src/api/app.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from src.database.connection import init_db
from src.api.routes import documents, search, chat
from src.api.v1.chat import chat_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="Creative RAG API",
        description="Multi-modal RAG system",
        version="0.1.0",
        lifespan=lifespan
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/")
    async def root():
        return {
            "name": "Creative RAG API",
            "version": "0.1.0",
            "docs": "/docs",
            "health": "/health"
        }

    @app.get("/health")
    async def health_check():
        return {"status": "ok"}

    app.include_router(documents.router, prefix="/api/documents", tags=["documents"])
    app.include_router(search.router, prefix="/api/search", tags=["search"])
    app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
    app.include_router(chat_router, prefix="/api/v1/chat", tags=["chat-v1"])

    return app
