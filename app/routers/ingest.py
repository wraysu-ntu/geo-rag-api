# 資料攝入路由
# 負責處理地標資料的匯入和更新

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from app.db import get_db

router = APIRouter(prefix="/ingest", tags=["資料攝入"])

@router.post("/places")
async def ingest_places(
    places: List[Dict[str, Any]], 
    db: Session = Depends(get_db)
):
    """攝入地標資料"""
    # TODO: 實作地標資料攝入邏輯
    pass

@router.post("/roads")
async def ingest_road_data(
    road_data: List[Dict[str, Any]], 
    db: Session = Depends(get_db)
):
    """攝入道路里程資料"""
    # TODO: 實作道路資料攝入邏輯
    pass

@router.post("/admin-boundaries")
async def ingest_admin_boundaries(
    boundaries: List[Dict[str, Any]], 
    db: Session = Depends(get_db)
):
    """攝入行政區邊界資料"""
    # TODO: 實作行政區邊界攝入邏輯
    pass

@router.post("/osm-data")
async def ingest_osm_data(
    bbox: Dict[str, float],  # bounding box: min_lng, min_lat, max_lng, max_lat
    db: Session = Depends(get_db)
):
    """從OSM下載並攝入資料"""
    # TODO: 實作OSM資料下載和攝入邏輯
    pass
