# 說明和證據路由
# 負責提供定位說明和相關證據

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Any
from app.db import get_db
from app.services.rag import RAGService

router = APIRouter(prefix="/explain", tags=["定位說明"])

class ExplainRequest(BaseModel):
    location_id: str
    include_alternatives: bool = True

class SimilarCasesRequest(BaseModel):
    lat: float
    lng: float
    radius: float = 1000  # 公尺
    limit: int = 5

@router.post("/location")
async def explain_location(
    request: ExplainRequest,
    db: Session = Depends(get_db)
):
    """提供定位說明和證據"""
    rag_service = RAGService(db)
    # TODO: 實作定位說明邏輯
    pass

@router.post("/similar-cases")
async def find_similar_cases(
    request: SimilarCasesRequest,
    db: Session = Depends(get_db)
):
    """尋找類似案例"""
    rag_service = RAGService(db)
    location = {"lat": request.lat, "lng": request.lng}
    cases = rag_service.search_similar_cases(location, request.limit)
    return {"cases": cases}

@router.get("/place/{place_id}/context")
async def get_place_context(
    place_id: str,
    db: Session = Depends(get_db)
):
    """獲取地標上下文資訊"""
    rag_service = RAGService(db)
    context = rag_service.get_place_context(place_id)
    return context
