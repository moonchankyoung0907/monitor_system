# 실시간 시스템 모니터링 대시보드 — 프로세스 문서

## 프로젝트 개요

LAMP 스택 기반의 실시간 시스템 모니터링 대시보드입니다.
Python 스크립트(`injector.py`)가 가상 센서 데이터(온도, 습도, CPU 사용률)를 5초 간격으로 생성하여 MySQL에 저장하면, Apache + PHP 웹 서버가 이를 읽어 브라우저에서 실시간 차트로 시각화합니다.

| 항목 | 내용 |
|------|------|
| OS | Zorin OS (Ubuntu 기반) |
| Web Server | Apache2 |
| Database | MySQL 8.0 (`monitor_db`) |
| Backend | PHP 8.x |
| Data Injector | Python 3.x |
| Frontend | HTML5, Bootstrap 5, Chart.js, AJAX |
| 갱신 주기 | 5초 |

---

## 시스템 블록도

```mermaid
graph TD
    subgraph Injector["injector.py (Python)"]
        VS[VirtualSensor 클래스]
        VS -->|온도 20~60°C\n사인파+노이즈| T[temperature]
        VS -->|습도 20~95%\n온도 반비례| H[humidity]
        VS -->|CPU 0~100%\n랜덤 스파이크| C[cpu_usage]
        T & H & C --> INS[INSERT sensor_data]
    end

    subgraph DB["MySQL 8.0 — monitor_db"]
        TBL[(sensor_data\nid · temperature · humidity\ncpu_usage · timestamp)]
    end

    subgraph Web["Apache2 + PHP 8.x — /var/www/html/monitor/"]
        CFG[config.php\nDB 접속 설정]
        API[api.php\nJSON REST API]
        IDX[index.php\n메인 대시보드 페이지]
        CFG --> API
        CFG --> IDX
    end

    subgraph Browser["브라우저 (클라이언트)"]
        CHART[Chart.js 실시간 차트]
        AJAX[AJAX 폴링 5초 간격]
        AJAX -->|GET /monitor/api.php| API
        API -->|JSON 응답| AJAX
        AJAX --> CHART
    end

    INS -->|INSERT every 5s| TBL
    TBL -->|SELECT latest rows| API
    IDX -->|초기 HTML 로드| Browser
```

---

## 데이터 흐름

```mermaid
sequenceDiagram
    participant PY  as injector.py
    participant DB  as MySQL (sensor_data)
    participant PHP as api.php
    participant JS  as 브라우저 (AJAX)

    loop 5초마다
        PY->>PY: VirtualSensor.read_*() 값 생성
        PY->>DB: INSERT (temperature, humidity, cpu_usage, timestamp)
    end

    loop 5초마다
        JS->>PHP: GET /monitor/api.php
        PHP->>DB: SELECT 최근 N건
        DB-->>PHP: 결과셋 반환
        PHP-->>JS: JSON 응답
        JS->>JS: Chart.js 차트 갱신
    end
```

---

## 디렉토리 구조

```
monitor-project/
├── injector.py          # 가상 센서 데이터 생성 및 DB 삽입 (Python)
├── setup_db.sql         # DB·테이블·사용자 초기화 SQL
├── setup.sh             # 환경 설정 자동화 쉘 스크립트
└── project.md           # 프로젝트 명세서

/var/www/html/monitor/   # Apache DocumentRoot 하위
├── config.php           # DB 접속 정보 (host, user, password, dbname)
├── api.php              # sensor_data 조회 → JSON 반환
└── index.php            # 대시보드 UI (Bootstrap + Chart.js)
```

---

## DB 스키마

```sql
CREATE TABLE sensor_data (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    temperature FLOAT    NOT NULL,   -- 섭씨 온도
    humidity    FLOAT    NOT NULL,   -- 상대 습도 (%)
    cpu_usage   FLOAT    NOT NULL,   -- CPU 사용률 (%)
    timestamp   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_timestamp (timestamp),
    INDEX idx_date      ((DATE(timestamp)))
) ENGINE=InnoDB;
```
