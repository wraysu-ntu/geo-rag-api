-- 地標RAG系統資料庫結構
-- 使用PostgreSQL + PostGIS + pgvector

-- 啟用必要擴展
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;
CREATE EXTENSION IF NOT EXISTS fuzzystrmatch;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS vector;

-- 統一地標表 (Place Knowledge Base)
CREATE TABLE places (
    place_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name_zh TEXT NOT NULL,
    name_en TEXT,
    alt_names TEXT[], -- 別名陣列
    category TEXT NOT NULL, -- bridge/school/river/temple/settlement/evac_shelter/monitor_station等
    subcategory TEXT, -- 細分類別
    admin_path TEXT[], -- [縣市, 鄉鎮, 村里] ID陣列
    geom GEOMETRY(POINT, 4326), -- 主要位置點
    geom_area GEOMETRY(POLYGON, 4326), -- 範圍面積 (如果適用)
    source TEXT NOT NULL, -- gov/internal/osm
    source_id TEXT, -- 原始資料ID
    quality_score FLOAT DEFAULT 0.0, -- 0-1 品質分數
    text_for_embedding TEXT, -- 用於embedding的文字欄位
    embedding vector(1536), -- 向量嵌入 (維度根據模型調整)
    metadata JSONB, -- 其他屬性
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 道路里程表
CREATE TABLE road_mileage (
    road_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    route_name TEXT NOT NULL, -- 台9線、國5等
    route_number TEXT, -- 9, 5等
    measure FLOAT NOT NULL, -- 里程 (公里)
    geom GEOMETRY(POINT, 4326), -- 里程點位置
    geom_line GEOMETRY(LINESTRING, 4326), -- 道路線段
    direction TEXT, -- 方向 (N/S/E/W)
    lrs_measure FLOAT, -- 線性參考M值
    source TEXT NOT NULL,
    quality_score FLOAT DEFAULT 0.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 行政區邊界表
CREATE TABLE admin_boundaries (
    admin_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name_zh TEXT NOT NULL,
    name_en TEXT,
    level TEXT NOT NULL, -- county/town/village
    parent_id UUID REFERENCES admin_boundaries(admin_id),
    geom GEOMETRY(POLYGON, 4326) NOT NULL,
    centroid GEOMETRY(POINT, 4326),
    area FLOAT, -- 面積 (平方公尺)
    population INTEGER,
    code TEXT, -- 行政區代碼
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 災情事件表
CREATE TABLE disaster_events (
    event_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    raw_text TEXT NOT NULL,
    normalized_text TEXT,
    extracted_entities JSONB, -- 抽取的實體
    top1_location_id UUID REFERENCES places(place_id),
    top1_geom GEOMETRY(POINT, 4326),
    confidence FLOAT DEFAULT 0.0,
    candidates JSONB, -- 候選位置列表
    rag_explanation TEXT, -- RAG生成的說明
    evidence_sources JSONB, -- 證據來源
    status TEXT DEFAULT 'pending', -- pending/confirmed/rejected
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 建立索引
-- Places表索引
CREATE INDEX idx_places_geom ON places USING GIST (geom);
CREATE INDEX idx_places_category ON places (category);
CREATE INDEX idx_places_admin_path ON places USING GIN (admin_path);
CREATE INDEX idx_places_name_zh ON places USING GIN (to_tsvector('chinese', name_zh));
CREATE INDEX idx_places_alt_names ON places USING GIN (alt_names);
CREATE INDEX idx_places_embedding ON places USING ivfflat (embedding vector_cosine_ops);

-- Road mileage表索引
CREATE INDEX idx_road_mileage_geom ON road_mileage USING GIST (geom);
CREATE INDEX idx_road_mileage_route ON road_mileage (route_name, measure);
CREATE INDEX idx_road_mileage_line ON road_mileage USING GIST (geom_line);

-- Admin boundaries表索引
CREATE INDEX idx_admin_geom ON admin_boundaries USING GIST (geom);
CREATE INDEX idx_admin_level ON admin_boundaries (level);
CREATE INDEX idx_admin_parent ON admin_boundaries (parent_id);

-- Disaster events表索引
CREATE INDEX idx_events_geom ON disaster_events USING GIST (top1_geom);
CREATE INDEX idx_events_created ON disaster_events (created_at);
CREATE INDEX idx_events_status ON disaster_events (status);

-- 建立觸發器更新時間戳
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_places_updated_at BEFORE UPDATE ON places
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_disaster_events_updated_at BEFORE UPDATE ON disaster_events
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
