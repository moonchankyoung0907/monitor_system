# 프로젝트 명세서

## 프로젝트 이름
실시간 시스템 모니터링 대시보드 (Real-time System Monitoring Dashboard)

## 프로젝트 설명
LAMP 스택을 활용하여 가상의 센서 데이터를 생성하는 Python 프로그램(injector.py)을 만들고,
MySQL DB에 저장한 후 PHP로 실시간 모니터링 웹 페이지를 구현한다.

## 기술 스택
- OS: Zorin OS (Ubuntu 기반)
- Web Server: Apache2
- Database: MySQL 8.0
- Language: PHP 8.x, Python 3.x
- Frontend: HTML5, CSS3, Bootstrap 5, Chart.js
- 실시간 업데이트: JavaScript (AJAX)

## 주요 기능
1. injector.py — 가상 센서 데이터 생성 (온도, 습도, CPU 사용률 등)
2. MySQL — 생성된 데이터 저장
3. PHP — MySQL 데이터 읽어서 실시간 웹 페이지 생성
4. 실시간 차트 — Chart.js로 데이터 시각화
5. 자동 갱신 — 5초마다 최신 데이터로 업데이트

## 데이터베이스 설계
- sensor_data: id, temperature, humidity, cpu_usage, timestamp

## 디렉토리 구조
- injector.py: 가상 데이터 생성 스크립트
- /var/www/html/monitor/index.php: 메인 모니터링 페이지
- /var/www/html/monitor/api.php: 데이터 API
- /var/www/html/monitor/config.php: DB 설정