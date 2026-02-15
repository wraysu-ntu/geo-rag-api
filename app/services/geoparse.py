# 地理文字解析服務
# 負責從災情文字中抽取地名、設施、道路、里程等資訊

from typing import List, Dict, Any
import re

class GeoParseService:
    def __init__(self):
        # 初始化詞典和規則
        self.road_patterns = [
            r'台(\d+)線',
            r'國(\d+)號',
            r'省道(\d+)',
            r'縣道(\d+)'
        ]
        self.mile_patterns = [
            r'(\d+)k\+(\d+)',
            r'(\d+)\.(\d+)k',
            r'(\d+)公里'
        ]
    
    def extract_entities(self, text: str) -> Dict[str, Any]:
        """從文字中抽取地理相關實體"""
        result = {
            "roads": [],
            "mileage": [],
            "places": [],
            "admin_areas": []
        }
        
        # 抽取道路
        for pattern in self.road_patterns:
            matches = re.findall(pattern, text)
            result["roads"].extend(matches)
        
        # 抽取里程
        for pattern in self.mile_patterns:
            matches = re.findall(pattern, text)
            result["mileage"].extend(matches)
        
        return result
    
    def normalize_text(self, text: str) -> str:
        """文字正規化"""
        # 繁簡轉換、異體字處理等
        text = text.replace('台', '臺')
        return text
