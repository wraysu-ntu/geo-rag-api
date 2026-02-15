# PostgreSQL Docker 設置

## 快速啟動

如果您有Docker，可以使用以下命令快速啟動PostgreSQL：

```bash
# 啟動PostgreSQL和pgAdmin
docker-compose up -d

# 查看日誌
docker-compose logs -f postgres

# 停止服務
docker-compose down
```

## 服務資訊

- **PostgreSQL**: localhost:5432
  - 資料庫: georesolve
  - 使用者: geo_user
  - 密碼: geo_password

- **pgAdmin**: http://localhost:5050
  - 信箱: admin@example.com
  - 密碼: admin

## 連線方式

### 程式連線
程式會自動使用 `.env` 中的設定：
```
postgresql://geo_user:geo_password@localhost:5432/georesolve
```

### 手動連線
```bash
# 使用psql連線
docker exec -it geo_rag_postgres psql -U geo_user -d georesolve

# 或從本機連線（如果安裝了psql）
psql -h localhost -p 5432 -U geo_user -d georesolve
```

## 資料庫初始化

Docker容器啟動時會自動執行：
1. `sql/schema.sql` - 建立資料庫結構
2. `sql/seed.sql` - 匯入範例資料

## 驗證設置

```bash
# 檢查容器狀態
docker-compose ps

# 測試資料庫連線
python -c "
from app.config import settings
print(f'資料庫連線: {settings.DATABASE_URL}')
"
```

## 無Docker方案

如果不想使用Docker，可以：

1. **安裝PostgreSQL**: 下載MacPorts或舊版PostgreSQL
2. **建立資料庫**: 
   ```sql
   CREATE DATABASE georesolve;
   CREATE USER geo_user WITH PASSWORD 'geo_password';
   GRANT ALL PRIVILEGES ON DATABASE georesolve TO geo_user;
   ```
3. **啟用PostGIS**:
   ```sql
   \c georesolve
   CREATE EXTENSION IF NOT EXISTS postgis;
   CREATE EXTENSION IF NOT EXISTS pgvector;
   ```

## 資料處理

設置完成後，執行資料處理：

```bash
# 確保PostgreSQL運行中
docker-compose up -d

# 執行資料處理（會自動連線到資料庫）
python data/scripts/data_processor.py
```
