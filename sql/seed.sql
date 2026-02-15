-- 範例資料
-- 提供一些初始的測試資料

-- 插入行政區邊界 (範例)
INSERT INTO admin_boundaries (name_zh, level, code, geom) VALUES
('花蓮縣', 'county', '10007', ST_GeomFromText('POLYGON((121.0 23.5, 121.8 23.5, 121.8 24.2, 121.0 24.2, 121.0 23.5))', 4326)),
('秀林鄉', 'town', '1000703', ST_GeomFromText('POLYGON((121.3 23.8, 121.7 23.8, 121.7 24.0, 121.3 24.0, 121.3 23.8))', 4326)),
('富世村', 'village', '10007032', ST_GeomFromText('POLYGON((121.4 23.9, 121.5 23.9, 121.5 23.95, 121.4 23.95, 121.4 23.9))', 4326));

-- 插入道路里程點 (範例)
INSERT INTO road_mileage (route_name, route_number, measure, geom, source) VALUES
('台9線', '9', 108.5, ST_SetSRID(ST_MakePoint(121.45, 23.92), 4326), 'gov'),
('台9線', '9', 109.0, ST_SetSRID(ST_MakePoint(121.46, 23.93), 4326), 'gov'),
('國5', '5', 12.3, ST_SetSRID(ST_MakePoint(121.35, 24.05), 4326), 'gov');

-- 插入地標 (範例)
INSERT INTO places (name_zh, category, admin_path, geom, source, quality_score, text_for_embedding) VALUES
('和平國小', 'school', ARRAY['花蓮縣', '秀林鄉', '富世村'], ST_SetSRID(ST_MakePoint(121.44, 23.91), 4326), 'gov', 0.9, '和平國小 位於花蓮縣秀林鄉富世村 的教育機構'),
('和平橋', 'bridge', ARRAY['花蓮縣', '秀林鄉'], ST_SetSRID(ST_MakePoint(121.46, 23.94), 4326), 'gov', 0.95, '和平橋 位於花蓮縣秀林鄉 的橋樑設施'),
('秀林消防分隊', 'fire_station', ARRAY['花蓮縣', '秀林鄉'], ST_SetSRID(ST_MakePoint(121.42, 23.89), 4326), 'gov', 1.0, '秀林消防分隊 位於花蓮縣秀林鄉 的緊急救援單位'),
('富世村活動中心', 'community_center', ARRAY['花蓮縣', '秀林鄉', '富世村'], ST_SetSRID(ST_MakePoint(121.45, 23.93), 4326), 'gov', 0.8, '富世村活動中心 位於花蓮縣秀林鄉富世村 的社區設施');

-- 插入一些OSM範例資料
INSERT INTO places (name_zh, name_en, category, admin_path, geom, source, quality_score, alt_names, text_for_embedding) VALUES
('7-11和平門市', '7-11 Heping', 'convenience_store', ARRAY['花蓮縣', '秀林鄉'], ST_SetSRID(ST_MakePoint(121.447, 23.918), 4326), 'osm', 0.7, ARRAY['7-ELEVEN和平門市'], '7-11和平門市 位於花蓮縣秀林鄉 的便利商店'),
('秀林郵局', 'Xiulin Post Office', 'post_office', ARRAY['花蓮縣', '秀林鄉'], ST_SetSRID(ST_MakePoint(121.425, 23.895), 4326), 'osm', 0.8, ARRAY['秀林郵政'], '秀林郵局 位於花蓮縣秀林鄉 的郵政服務單位');

-- 範例災情事件
INSERT INTO disaster_events (raw_text, normalized_text, extracted_entities, status) VALUES
('台9線108K+500和平國小附近有落石', '臺9線108K+500和平國小附近有落石', 
 '{"roads": ["台9線"], "mileage": [["108", "500"]], "places": ["和平國小"]}', 'pending'),
('花蓮縣秀林鄉和平橋下遊300公尺道路中斷', '花蓮縣秀林鄉和平橋下游300公尺道路中斷',
 '{"admin_areas": ["花蓮縣", "秀林鄉"], "places": ["和平橋"]}', 'pending');
