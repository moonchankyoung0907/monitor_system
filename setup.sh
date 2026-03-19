#!/bin/bash
# setup.sh — 실시간 모니터링 시스템 초기화 스크립트
# 실행: bash setup.sh

set -e
echo "=========================================="
echo " 실시간 모니터링 시스템 설정"
echo "=========================================="

# 1. MySQL DB 초기화
echo ""
echo "[1/3] MySQL 데이터베이스 초기화..."
mysql -u root -ppassword123 < "$(dirname "$0")/setup_db.sql"
echo "      완료!"

# 2. Python 패키지 설치
echo ""
echo "[2/3] Python 패키지 설치 (mysql-connector-python)..."
pip3 install --quiet mysql-connector-python
echo "      완료!"

# 3. Apache 재시작 및 확인
echo ""
echo "[3/3] Apache 상태 확인..."
sudo systemctl is-active apache2 && echo "      Apache 실행 중!" || sudo systemctl start apache2

echo ""
echo "=========================================="
echo " 설정 완료!"
echo ""
echo " 웹 대시보드:   http://localhost/monitor/"
echo " injector 실행: python3 injector.py"
echo "=========================================="
