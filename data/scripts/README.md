# 資料處理腳本

## 目錄結構

```
data/
├── raw/              # 原始資料 (SHP壓縮檔)
├── processed/        # 解壓縮後的資料
└── scripts/          # 處理腳本
    ├── data_processor.py    # 主要轉換程式
    └── requirements.txt     # 資料處理套件
```

## 使用方式

### 1. 安裝資料處理套件

```bash
cd data/scripts
pip install -r requirements.txt
```

### 2. 放置原始資料

將SHP壓縮檔放到 `data/raw/` 目錄下，檔案命名建議：

- 行政區邊界: `admin_boundaries.zip`, `boundaries.zip`
- 道路里程: `road_mileage.zip`, `roads.zip`
- 學校: `schools.zip`
- 醫院: `hospitals.zip`
- 橋樑: `bridges.zip`
- 其他地標: `landmarks.zip`, `pois.zip`

### 3. 執行轉換

```bash
# 從專案根目錄執行
python data/scripts/data_processor.py
```

## 支援多個SHP檔案

✅ **支援同一壓縮檔包含多個SHP檔案**

程式會自動：
1. 解壓縮並找出所有.shp檔案
2. 根據每個SHP檔名判斷資料類型
3. 分別處理每個SHP檔案
4. 匯入到對應的資料庫表

### 檔案命名建議

**壓縮檔**:
- `national_data.zip` - 全國性資料
- `taiwan_data.zip` - 台灣地區資料

**內含SHP檔案**:
- `admin_boundaries.shp` → 行政區邊界
- `road_network.shp` → 道路里程
- `schools.shp` → 學校地標
- `hospitals.shp` → 醫院地標
- `bridges.shp` → 橋樑地標
- `poi_points.shp` → 一般POI地標

### 處理邏輯

1. **優先根據SHP檔名判斷**類型
2. **其次根據ZIP檔名判斷**類型  
3. **預設為一般POI**地標

### 範例輸出

```
處理檔案: national_data.zip
找到 5 個SHP檔案
處理SHP檔案: admin_boundaries.shp
處理SHP檔案: road_network.shp  
處理SHP檔案: schools.shp
處理SHP檔案: hospitals.shp
處理SHP檔案: bridges.shp
完成處理ZIP: national_data.zip
```

### 幾何類型
- **點**: POI、設施位置
- **線**: 道路、河川
- **面**: 行政區邊界、設施範圍

### 欄位映射

腳本會自動識別以下常見欄位名稱：

| 功能 | 可能的欄位名稱 |
|------|--------------|
| 名稱 | NAME, name |
| 英文名 | NAME_EN, name_en |
| 類型 | TYPE, type, category |
| 別名 | ALIAS, ALT_NAME, OTHER_NAME |
| 路線名稱 | ROUTE_NAME, route_name |
| 里程 | MEASURE, mileage |
| 代碼 | CODE, code |

## 自動處理邏輯

1. **坐標系轉換**: 自動轉換為WGS84 (EPSG:4326)
2. **資料分類**: 根據檔案名稱自動判斷資料類型
3. **幾何處理**: 面資料自動計算質心點
4. **品質評分**: 政府資料給予較高品質分數
5. **文字生成**: 自動生成embedding用文字

## 輸出結果

處理後的資料會直接匯入到對應的資料庫表：

- `admin_boundaries` - 行政區邊界
- `road_mileage` - 道路里程
- `places` - 地標資料

## 錯誤處理

- 不支援的幾何類型會自動跳過
- 缺失必要欄位會使用預設值
- 處理錯誤會記錄到日誌但不中斷整個流程

## 自訂處理

如需特殊的欄位映射或處理邏輯，可修改 `data_processor.py` 中的對應方法。
