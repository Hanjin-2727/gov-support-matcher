import os
from datetime import datetime

# ==========================================
# [기본 검색 조건 설정 (초기 기본값)]
# ==========================================

# 1. 회사 연차 (기본값)
DEFAULT_COMPANY_YEARS = ["예비창업자", "3년이내", "7년이내"]

# 2. 키워드 (기본값)
DEFAULT_KEYWORDS = ["AI", "인공지능", "블록체인", "로봇", "소프트웨어", "데이터"]

# 3. 지역 (기본값)
DEFAULT_REGIONS = ["전국", "서울", "경기", "부산", "광주"]

# 4. 공고 예상 범위 (개월)
PREDICTION_MONTHS_START = 1
PREDICTION_MONTHS_END = 3

# ==========================================
# [시스템 경로 및 파일 설정]
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
HISTORY_FILE = os.path.join(DATA_DIR, "search_history.json")
OUTPUT_DIR = os.path.join(BASE_DIR, "reports")

# 디렉토리 자동 생성
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
