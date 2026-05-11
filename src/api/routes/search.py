# src/api/routes/search.py
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class SearchResult(BaseModel):
    id: str
    score: float
    content: str
    metadata: dict


class SearchResponse(BaseModel):
    results: list[SearchResult]


@router.post("", response_model=SearchResponse)
async def search(request: SearchRequest):
    # Placeholder implementation
    return SearchResponse(results=[])
