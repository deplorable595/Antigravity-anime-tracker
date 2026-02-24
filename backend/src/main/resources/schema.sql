-- ============================================
-- Antigravity Anime Tracker — Database Schema
-- H2-compatible SQL, loaded on startup
-- ============================================
CREATE TABLE IF NOT EXISTS studios (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS anime_collection (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    episodes INT,
    mal_score DOUBLE,
    personal_rating DOUBLE,
    status VARCHAR(100) DEFAULT 'Plan to Watch',
    image_url VARCHAR(1000),
    studio_id BIGINT,
    CONSTRAINT fk_studio FOREIGN KEY (studio_id) REFERENCES studios(id) ON DELETE
    SET NULL
);