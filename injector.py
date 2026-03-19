#!/usr/bin/env python3
"""
injector.py — 가상 센서 데이터 생성 및 MySQL 저장
5초마다 온도, 습도, CPU 사용률을 랜덤 생성하여 sensor_data 테이블에 삽입
"""

import time
import random
import math
import sys
import signal
import logging
from datetime import datetime

try:
    import mysql.connector
except ImportError:
    print("[ERROR] mysql-connector-python이 설치되지 않았습니다.")
    print("       실행: pip3 install mysql-connector-python")
    sys.exit(1)

# ──────────────────────────────────────────────
# 설정
# ──────────────────────────────────────────────
DB_CONFIG = {
    "host":     "localhost",
    "database": "monitor_db",
    "user":     "monitor_user",
    "password": "Monitor@2026!",
    "charset":  "utf8mb4",
}

INTERVAL = 5        # 초 단위 삽입 주기
LOG_LEVEL = logging.INFO

# ──────────────────────────────────────────────
# 로깅
# ──────────────────────────────────────────────
logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s  %(levelname)-7s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

# ──────────────────────────────────────────────
# 가상 센서 클래스
# ──────────────────────────────────────────────
class VirtualSensor:
    """
    현실적인 변동 패턴을 가진 가상 센서.
    - 온도: 20~45 °C, 시간대별 사인 곡선 + 노이즈
    - 습도: 30~80 %, 온도와 반비례 경향
    - CPU:  5~95 %, 무작위 스파이크 포함
    """

    def __init__(self):
        self._temp_base  = 28.0
        self._cpu_trend  = 30.0

    def _sine_offset(self, amplitude: float, period: float = 60.0) -> float:
        """period 초 주기의 사인파 오프셋"""
        t = time.time()
        return amplitude * math.sin(2 * math.pi * t / period)

    def read_temperature(self) -> float:
        noise = random.gauss(0, 0.5)
        drift = self._sine_offset(8, period=120)
        val   = self._temp_base + drift + noise
        return round(max(20.0, min(60.0, val)), 2)

    def read_humidity(self, temperature: float) -> float:
        base  = 80 - (temperature - 20) * 0.8   # 온도 높으면 습도 낮아짐
        noise = random.gauss(0, 2)
        val   = base + noise
        return round(max(20.0, min(95.0, val)), 2)

    def read_cpu(self) -> float:
        # 가끔 스파이크 발생
        if random.random() < 0.05:
            spike = random.uniform(60, 95)
            self._cpu_trend = spike
        else:
            self._cpu_trend += random.gauss(0, 3)
            self._cpu_trend  = max(5, min(90, self._cpu_trend))
        noise = random.gauss(0, 1.5)
        val   = self._cpu_trend + self._sine_offset(10, period=90) + noise
        return round(max(0.0, min(100.0, val)), 2)

# ──────────────────────────────────────────────
# DB 연결 및 삽입
# ──────────────────────────────────────────────
def connect_db():
    conn = mysql.connector.connect(**DB_CONFIG)
    log.info("MySQL 연결 성공 (%s@%s/%s)", DB_CONFIG["user"], DB_CONFIG["host"], DB_CONFIG["database"])
    return conn

def insert_data(cursor, temperature: float, humidity: float, cpu_usage: float):
    sql = """
        INSERT INTO sensor_data (temperature, humidity, cpu_usage, timestamp)
        VALUES (%s, %s, %s, %s)
    """
    cursor.execute(sql, (temperature, humidity, cpu_usage, datetime.now()))

# ──────────────────────────────────────────────
# 메인 루프
# ──────────────────────────────────────────────
_running = True

def handle_signal(sig, frame):
    global _running
    log.info("종료 신호 수신 (sig=%d). 정리 후 종료합니다.", sig)
    _running = False

signal.signal(signal.SIGINT,  handle_signal)
signal.signal(signal.SIGTERM, handle_signal)


def main():
    sensor = VirtualSensor()
    conn   = None
    cursor = None

    try:
        conn   = connect_db()
        cursor = conn.cursor()
        log.info("데이터 삽입 시작 (간격: %ds). Ctrl+C로 종료하세요.", INTERVAL)

        while _running:
            temp = sensor.read_temperature()
            hum  = sensor.read_humidity(temp)
            cpu  = sensor.read_cpu()

            insert_data(cursor, temp, hum, cpu)
            conn.commit()

            log.info("INSERT  온도=%-6.2f°C  습도=%-6.2f%%  CPU=%-6.2f%%", temp, hum, cpu)

            # INTERVAL 초 대기 (중단 가능하도록 0.1초씩 체크)
            elapsed = 0.0
            while _running and elapsed < INTERVAL:
                time.sleep(0.1)
                elapsed += 0.1

    except mysql.connector.Error as err:
        log.error("MySQL 오류: %s", err)
        sys.exit(1)
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected():
            conn.close()
            log.info("DB 연결 종료.")


if __name__ == "__main__":
    main()
