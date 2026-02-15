# Geo RAG API - 地標解析與RAG系統

一個用於災情文字解析和地理定位的API系統，結合NLP、PostGIS和RAG技術提供可信的地理位置解析服務。

## 系統架構

```
Client
   |
   v
Landmark API
   |
   |-- Spatial Index (PostGIS)
   |-- Road Mile Index  
   |-- Admin Boundary Index
   |-- POI Index (自建，不直接打 OSM API)
```

## 功能特色

- **文字解析**: 從災情文字中抽取地名、設施、道路、里程等資訊
- **位置解析**: 將文字資訊轉換為具體座標和位置
- **RAG說明**: 生成可追溯的定位說明和證據
- **多源資料**: 整合政府資料、OSM、內部資料等多種來源
- **空間索引**: 使用PostGIS提供高效空間查詢

## 目錄結構

```
geo-rag/
│
├── app/
│   ├── main.py              # FastAPI主程式
│   ├── config.py            # 設定檔
│   ├── db.py               # 資料庫連線
│   ├── models/             # SQLAlchemy模型
│   ├── services/           # 業務邏輯服務
│   │   ├── geoparse.py     # 地理文字解析
│   │   ├── resolver.py     # 地標解析服務
│   │   └── rag.py          # RAG服務
│   └── routers/            # API路由
│       ├── ingest.py       # 資料攝入
│       ├── resolve.py      # 地標解析
│       └── explain.py      # 定位說明
│
├── data/
│   ├── raw/                 # 原始SHP壓縮檔
│   ├── processed/           # 解壓縮後的資料
│   └── scripts/            # 資料處理腳本
│       ├── data_processor.py    # 主要轉換程式
│       └── requirements.txt     # 資料處理套件
│
├── sql/
│   ├── schema.sql          # 資料庫結構
│   └── seed.sql            # 範例資料
│
├── .env                    # 環境變數
├── requirements.txt        # Python套件
└── README.md              # 說明文件
```

## 快速開始

### 1. 環境準備

```bash
# 建立虛擬環境
python3 -m venv venv
source venv/bin/activate  # Mac/Linux
# 或 venv\Scripts\activate  # Windows

# 安裝套件
pip install -r requirements.txt
```

### 2. 資料庫設定

```bash
# 設定PostgreSQL連線 (編輯 .env)
DATABASE_URL=postgresql://user:password@host:5432/georesolve

# 建立資料庫結構
psql $DATABASE_URL -f sql/schema.sql

# 匯入範例資料
psql $DATABASE_URL -f sql/seed.sql
```

### 3. 資料處理 (可選)

如果您有原始SHP檔案需要匯入：

```bash
# 安裝資料處理套件
pip install -r data/scripts/requirements.txt

# 將SHP壓縮檔放到 data/raw/ 目錄
# 執行轉換程式
python data/scripts/data_processor.py
```

### 4. 啟動服務

```bash
# 啟動API服務
uvicorn app.main:app --reload

# 服務地址: http://localhost:8000
# API文件: http://localhost:8000/docs
```

## API端點

### 資料攝入 (`/ingest`)
- `POST /ingest/places` - 攝入地標資料
- `POST /ingest/roads` - 攝入道路里程資料  
- `POST /ingest/admin-boundaries` - 攝入行政區邊界
- `POST /ingest/osm-data` - 從OSM下載資料

### 地標解析 (`/resolve`)
- `POST /resolve/text` - 解析文字中的地理位置
- `POST /resolve/reverse` - 反向地理編碼
- `POST /resolve/poi/search` - 搜尋POI
- `POST /resolve/poi/nearby` - 查詢附近POI

### 定位說明 (`/explain`)
- `POST /explain/location` - 提供定位說明和證據
- `POST /explain/similar-cases` - 尋找類似案例
- `GET /explain/place/{place_id}/context` - 獲取地標上下文

## 資料模型

### Places (地標知識庫)
- 統一儲存各地標資訊
- 支援向量檢索和全文檢索
- 包含品質分數和來源標記

### Road Mileage (道路里程)
- 線性參考系統
- 支援里程點查詢
- 空間索引優化

### Admin Boundaries (行政區)
- 多層級行政區邊界
- 支援空間包含查詢
- 階層關係維護

### Disaster Events (災情事件)
- 原始文字和解析結果
- 候選位置和可信度
- RAG生成的說明和證據

## 技術棧

- **後端**: FastAPI + SQLAlchemy
- **資料庫**: PostgreSQL + PostGIS + pgvector
- **空間處理**: GeoAlchemy2
- **NLP**: 自定義解析器 (可擴展embedding模型)
- **向量檢索**: pgvector

## 資料處理

### 原始資料放置

將SHP壓縮檔案放置到 `data/raw/` 目錄：

- **行政區邊界**: `admin_boundaries.zip`, `boundaries.zip`
- **道路里程**: `road_mileage.zip`, `roads.zip`  
- **學校**: `schools.zip`
- **醫院**: `hospitals.zip`
- **橋樑**: `bridges.zip`
- **其他地標**: `landmarks.zip`, `pois.zip`

### 自動轉換功能

資料處理腳本會自動：

1. **解壓縮**SHP檔案
2. **坐標系轉換**為WGS84
3. **欄位映射**和正規化
4. **幾何處理**（面資料計算質心）
5. **品質評分**（政府資料較高分數）
6. **匯入資料庫**對應表格

詳細說明請參考 `data/scripts/README.md`

## 開發指南

### 新增資料來源
1. 在 `app/services/` 中新增解析服務
2. 在 `app/routers/ingest.py` 中新增攝入端點
3. 更新資料庫模型和索引

### 擴展解析規則
1. 修改 `app/services/geoparse.py` 中的正則表達式
2. 新增自定義詞典和規則
3. 更新測試案例

### 整合外部模型
1. 在 `requirements.txt` 中新增模型套件
2. 在服務層整合模型推理
3. 更新RAG生成邏輯

## 部署建議

### 本機開發
- 使用Docker Compose一站式啟動
- 包含PostgreSQL、API服務、前端介面

### 生產部署
- 使用Kubernetes或雲端服務
- 資料庫連線池和讀寫分離
- API Gateway和負載平衡
- 監控和日誌系統

## 授權

本專案使用 MIT 授權條款。詳見 [LICENSE](LICENSE) 檔案。

## 貢獻

歡迎提交 Issue 和 Pull Request 來改進本系統。

### 開發流程

1. Fork 本專案
2. 建立功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交變更 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 開啟 Pull Request

## 部署

### Docker 部署

```bash
# 複製專案
git clone https://github.com/your-username/geo-rag-api.git
cd geo-rag-api

# 啟動服務
docker-compose up -d

# 執行資料遷移
docker-compose exec postgres psql -U geo_user -d georesolve -f /docker-entrypoint-initdb.d/01-schema.sql
```

### 手動部署

詳細部署說明請參考 [docker-setup.md](docker-setup.md)
