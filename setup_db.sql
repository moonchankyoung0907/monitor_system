-- ============================================================
-- setup_db.sql — 모니터링 DB 초기화
-- 실행: sudo mysql < setup_db.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS monitor_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE monitor_db;

CREATE TABLE IF NOT EXISTS sensor_data (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    temperature FLOAT       NOT NULL,
    humidity    FLOAT       NOT NULL,
    cpu_usage   FLOAT       NOT NULL,
    timestamp   DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_timestamp (timestamp),
    INDEX idx_date      ((DATE(timestamp)))
) ENGINE=InnoDB;

-- 전용 사용자 생성 (이미 있으면 무시)
CREATE USER IF NOT EXISTS 'monitor_user'@'localhost'
    IDENTIFIED BY 'Monitor@2026!';

GRANT SELECT, INSERT, UPDATE, DELETE ON monitor_db.*
    TO 'monitor_user'@'localhost';

FLUSH PRIVILEGES;

SELECT 'DB 설정 완료!' AS result;
SELECT table_name, engine
FROM information_schema.tables
WHERE table_schema = 'monitor_db';
