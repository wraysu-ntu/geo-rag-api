# 地標解析路由
# 負責處理地理位置解析請求

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.db import get_db
from app.services.geoparse import GeoParseService
from app.services.resolver import ResolverService
from app.services.rag import RAGService

router = APIRouter(prefix="/resolve", tags=["地標解析"])

class ResolveRequest(BaseModel):
    text: str
    admin_constraint: Optional[str] = None

class ReverseGeocodeRequest(BaseModel):
    lat: float
    lng: float

class POISearchRequest(BaseModel):
    q: str
    admin_constraint: Optional[str] = None
    limit: int = 10

class NearbyRequest(BaseModel):
    lat: float
    lng: float
    radius: float = 500  # 公尺
    category: Optional[str] = None

@router.post("/text")
async def resolve_text(
    request: ResolveRequest,
    db: Session = Depends(get_db)
):
    """解析文字中的地理位置"""
    try:
        # 1. 文字解析
        parser = GeoParseService()
        normalized_text = parser.normalize_text(request.text)
        entities = parser.extract_entities(normalized_text)
        
        # 2. 位置解析
        resolver = ResolverService(db)
        # TODO: 實作完整的解析邏輯
        
        # 3. RAG說明生成
        rag_service = RAGService(db)
        # TODO: 生成說明
        
        return {
            "original_text": request.text,
            "normalized_text": normalized_text,
            "entities": entities,
            "resolved_location": None,
            "explanation": None
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/reverse")
async def reverse_geocode(
    request: ReverseGeocodeRequest,
    db: Session = Depends(get_db)
):
    """反向地理編碼"""
    resolver = ResolverService(db)
    result = resolver.reverse_geocode(request.lat, request.lng)
    return result

@router.post("/poi/search")
async def search_poi(
    request: POISearchRequest,
    db: Session = Depends(get_db)
):
    """搜尋POI"""
    resolver = ResolverService(db)
    results = resolver.resolve_place_name(request.q, request.admin_constraint)
    return {"results": results[:request.limit]}

@router.post("/poi/nearby")
async def nearby_poi(
    request: NearbyRequest,
    db: Session = Depends(get_db)
):
    """查詢附近POI"""
    resolver = ResolverService(db)
    results = resolver.nearby_poi(request.lat, request.lng, request.radius)
    return {"results": results}
