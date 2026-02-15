#!/usr/bin/env python3
"""
地標資料轉換處理程式
負責將原始SHP檔案轉換為資料庫格式
"""

import os
import sys
import zipfile
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
import geopandas as gpd
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from geoalchemy2 import Geometry
from shapely.geometry import Point, Polygon, LineString
import uuid

# 專案根目錄加入路徑
project_root = Path(__file__).parent.parent.parent
sys.path.append(str(project_root / "app"))

# 嘗試導入，如果失敗則使用離線模式
try:
    from app.config import settings
    from app.db import Base, get_db
    ONLINE_MODE = True
except ImportError:
    ONLINE_MODE = False
    print("警告: 無法導入app模組，使用離線模式")
    print("在離線模式下，資料只會處理但不會存入資料庫")

# 設定日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DataProcessor:
    """資料處理器"""
    
    def __init__(self):
        self.online_mode = ONLINE_MODE
        if self.online_mode:
            try:
                self.engine = create_engine(settings.DATABASE_URL)
                self.SessionLocal = sessionmaker(bind=self.engine)
                logger.info("線上模式：將儲存到資料庫")
            except Exception as e:
                logger.warning(f"資料庫連線失敗，切換到離線模式: {e}")
                self.online_mode = False
        else:
            logger.info("離線模式：只處理資料，不儲存到資料庫")
        
    def extract_shapefiles(self, zip_path: str, extract_dir: str) -> List[str]:
        """解壓壓縮SHP檔案，支援多個SHP檔案"""
        logger.info(f"解壓縮檔案: {zip_path}")
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
            
        # 找到所有.shp檔案
        shp_files = []
        for file in os.listdir(extract_dir):
            if file.endswith('.shp'):
                shp_files.append(os.path.join(extract_dir, file))
                
        if not shp_files:
            raise FileNotFoundError("找不到.shp檔案")
            
        logger.info(f"找到 {len(shp_files)} 個SHP檔案")
        return shp_files
    
    def determine_data_type(self, shp_path: str, zip_filename: str) -> str:
        """根據檔案路徑和名稱判斷資料類型"""
        shp_filename = os.path.basename(shp_path).lower()
        
        # 優先根據SHP檔名判斷
        if 'admin' in shp_filename or 'boundary' in shp_filename:
            return 'admin_boundaries'
        elif 'road' in shp_filename or 'mileage' in shp_filename:
            return 'road_mileage'
        elif 'school' in shp_filename:
            return 'places_school'
        elif 'hospital' in shp_filename:
            return 'places_hospital'
        elif 'bridge' in shp_filename:
            return 'places_bridge'
        else:
            # 根據ZIP檔名判斷
            zip_lower = zip_filename.lower()
            if 'admin' in zip_lower or 'boundary' in zip_lower:
                return 'admin_boundaries'
            elif 'road' in zip_lower or 'mileage' in zip_lower:
                return 'road_mileage'
            else:
                return 'places_poi'  # 預設為一般POI
    
    def load_shapefile(self, shp_path: str) -> gpd.GeoDataFrame:
        """載入SHP檔案"""
        logger.info(f"載入SHP檔案: {shp_path}")
        
        gdf = gpd.read_file(shp_path)
        
        # 確保坐標系為WGS84 (EPSG:4326)
        if gdf.crs != 'EPSG:4326':
            logger.info("轉換坐標系為WGS84")
            gdf = gdf.to_crs('EPSG:4326')
            
        return gdf
    
    def process_admin_boundaries(self, gdf: gpd.GeoDataFrame, 
                               source: str = "gov") -> List[Dict[str, Any]]:
        """處理行政區邊界資料"""
        logger.info("處理行政區邊界資料")
        
        records = []
        
        for idx, row in gdf.iterrows():
            # 假設欄位名稱，需要根據實際資料調整
            name = row.get('NAME', row.get('name', f'Unknown_{idx}'))
            level = self._determine_admin_level(name, row)
            
            record = {
                'admin_id': str(uuid.uuid4()),
                'name_zh': name,
                'name_en': row.get('NAME_EN', ''),
                'level': level,
                'geom': row.geometry.wkt,
                'centroid': row.geometry.centroid.wkt,
                'area': row.geometry.area,
                'code': row.get('CODE', ''),
                'metadata': {
                    'source': source,
                    'original_fields': dict(row)
                }
            }
            
            records.append(record)
            
        return records
    
    def process_places(self, gdf: gpd.GeoDataFrame, 
                      category: str = "poi",
                      source: str = "gov") -> List[Dict[str, Any]]:
        """處理地標點資料"""
        logger.info(f"處理地標資料 - 類別: {category}")
        
        records = []
        
        for idx, row in gdf.iterrows():
            name = row.get('NAME', row.get('name', f'Unknown_{idx}'))
            
            # 判斷幾何類型
            if isinstance(row.geometry, Point):
                geom = row.geometry.wkt
                geom_area = None
            elif isinstance(row.geometry, (Polygon, LineString)):
                geom = row.geometry.centroid.wkt
                geom_area = row.geometry.wkt
            else:
                continue
                
            record = {
                'place_id': str(uuid.uuid4()),
                'name_zh': name,
                'name_en': row.get('NAME_EN', ''),
                'alt_names': self._extract_alt_names(row),
                'category': category,
                'subcategory': row.get('TYPE', ''),
                'admin_path': [],  # 需要空間查詢來填入
                'geom': geom,
                'geom_area': geom_area,
                'source': source,
                'quality_score': 0.8 if source == "gov" else 0.6,
                'text_for_embedding': self._generate_embedding_text(name, category, row),
                'metadata': {
                    'source': source,
                    'original_fields': dict(row)
                }
            }
            
            records.append(record)
            
        return records
    
    def process_road_mileage(self, gdf: gpd.GeoDataFrame, 
                            source: str = "gov") -> List[Dict[str, Any]]:
        """處理道路里程資料"""
        logger.info("處理道路里程資料")
        
        records = []
        
        for idx, row in gdf.iterrows():
            route_name = row.get('ROUTE_NAME', row.get('name', ''))
            measure = float(row.get('MEASURE', row.get('mileage', 0)))
            
            record = {
                'road_id': str(uuid.uuid4()),
                'route_name': route_name,
                'route_number': row.get('ROUTE_NUM', ''),
                'measure': measure,
                'geom': row.geometry.wkt,
                'geom_line': row.geometry.wkt if isinstance(row.geometry, LineString) else None,
                'direction': row.get('DIRECTION', ''),
                'lrs_measure': measure,
                'source': source,
                'quality_score': 0.9 if source == "gov" else 0.7
            }
            
            records.append(record)
            
        return records
    
    def save_to_database(self, records: List[Dict[str, Any]], table_name: str):
        """儲存到資料庫或離線模式顯示結果"""
        if not self.online_mode:
            logger.info(f"[離線模式] 擬儲存 {len(records)} 筆記錄到 {table_name}")
            
            # 顯示前3筆記錄作為範例
            for i, record in enumerate(records[:3]):
                logger.info(f"  範例 {i+1}: {record.get('name_zh', 'N/A')} - {record.get('category', 'N/A')}")
            
            if len(records) > 3:
                logger.info(f"  ... 還有 {len(records) - 3} 筆記錄")
            return
            
        try:
            logger.info(f"儲存 {len(records)} 筆記錄到 {table_name}")
            
            df = pd.DataFrame(records)
            
            # 處理幾何欄位
            if 'geom' in df.columns:
                df['geom'] = df['geom'].apply(lambda x: f"SRID=4326;{x}" if x else None)
            if 'geom_area' in df.columns:
                df['geom_area'] = df['geom_area'].apply(lambda x: f"SRID=4326;{x}" if x else None)
            if 'centroid' in df.columns:
                df['centroid'] = df['centroid'].apply(lambda x: f"SRID=4326;{x}" if x else None)
            if 'geom_line' in df.columns:
                df['geom_line'] = df['geom_line'].apply(lambda x: f"SRID=4326;{x}" if x else None)
            
            # 檢查資料
            logger.info(f"資料框形狀: {df.shape}")
            logger.info(f"資料欄位: {list(df.columns)}")
            if len(df) > 0:
                logger.info(f"第一筆資料: {df.iloc[0].to_dict()}")
            
            # 處理SQLite不支援的類型
            for col in df.columns:
                if df[col].dtype == 'object':
                    # 將list轉為string，dict轉為JSON string
                    df[col] = df[col].apply(lambda x: str(x) if isinstance(x, (list, dict)) else x)
                
            df.to_sql(table_name, self.engine, if_exists='append', index=False)
            logger.info(f"成功儲存到 {table_name}")
            
        except Exception as e:
            logger.error(f"儲存到資料庫失敗: {e}")
            import traceback
            logger.error(f"詳細錯誤: {traceback.format_exc()}")
        
    def _determine_admin_level(self, name: str, row: Dict) -> str:
        """判斷行政區層級"""
        # 根據名稱或欄位判斷
        if '縣' in name or '市' in name:
            return 'county'
        elif '鄉' in name or '鎮' in name or '區' in name:
            return 'town'
        elif '村' in name or '里' in name:
            return 'village'
        else:
            return 'unknown'
    
    def _extract_alt_names(self, row: Dict) -> List[str]:
        """提取別名"""
        alt_names = []
        
        # 常見的別名欄位
        alias_fields = ['ALIAS', 'ALT_NAME', 'OTHER_NAME']
        for field in alias_fields:
            if field in row and pd.notna(row[field]):
                alt_names.append(str(row[field]))
                
        return alt_names
    
    def _generate_embedding_text(self, name: str, category: str, row: Dict) -> str:
        """生成用於embedding的文字"""
        text_parts = [name, category]
        
        # 加入其他相關資訊
        if 'TYPE' in row and pd.notna(row['TYPE']):
            text_parts.append(str(row['TYPE']))
            
        return ' '.join(text_parts)

def main():
    """主程式"""
    processor = DataProcessor()
    
    raw_dir = project_root / "data" / "raw"
    processed_dir = project_root / "data" / "processed"
    
    # 確保目錄存在
    processed_dir.mkdir(exist_ok=True)
    
    # 處理所有zip檔案
    for zip_file in raw_dir.glob("*.zip"):
        logger.info(f"處理檔案: {zip_file}")
        
        try:
            # 解壓縮 - 支援多個SHP檔案
            extract_dir = processed_dir / zip_file.stem
            extract_dir.mkdir(exist_ok=True)
            
            shp_files = processor.extract_shapefiles(str(zip_file), str(extract_dir))
            
            # 處理每個SHP檔案
            for shp_path in shp_files:
                logger.info(f"處理SHP檔案: {os.path.basename(shp_path)}")
                
                # 載入資料
                gdf = processor.load_shapefile(shp_path)
                
                # 根據檔案名稱判斷資料類型
                data_type = processor.determine_data_type(shp_path, zip_file.stem)
                
                if data_type == 'admin_boundaries':
                    records = processor.process_admin_boundaries(gdf)
                    processor.save_to_database(records, 'admin_boundaries')
                    
                elif data_type == 'road_mileage':
                    records = processor.process_road_mileage(gdf)
                    processor.save_to_database(records, 'road_mileage')
                    
                else:
                    # 處理地標資料
                    category = data_type.replace('places_', '') if data_type.startswith('places_') else 'poi'
                    records = processor.process_places(gdf, category)
                    processor.save_to_database(records, 'places')
                
                logger.info(f"完成處理SHP: {os.path.basename(shp_path)}")
                
            logger.info(f"完成處理ZIP: {zip_file}")
            
        except Exception as e:
            logger.error(f"處理失敗 {zip_file}: {e}")
            continue

if __name__ == "__main__":
    main()
