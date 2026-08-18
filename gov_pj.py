import os
import sys

# VS Code Flatpak 샌드박스 및 가상환경 라이브러리 자동 연결
venv_site_pkg = os.path.expanduser("~/.venvs/gov_pj/lib/python3.12/site-packages")
if os.path.exists(venv_site_pkg) and venv_site_pkg not in sys.path:
    sys.path.insert(0, venv_site_pkg)

from datetime import datetime

import config
from kstartup_scraper import KStartupScraper
from g2b_scraper import G2BScraper
from filter_engine import filter_announcements
from reporter import display_results, export_to_html

# Windows 터미널 한글 출력 및 입력 호환성 reconfigure
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stdin.reconfigure(encoding='utf-8')
    except Exception:
        pass

def get_user_inputs():
    """사용자로부터 대화형으로 검색 조건 입력받기 (터미널 버퍼 오류 완전 방지)"""
    print("\n" + "="*70)
    print("  📋 정부지원사업 & 조달청 공고 자동 서치")
    print("="*70)
    
    # 1. 입력 모드 선택
    print(" [1] 설정된 기본 조건으로 즉시 검색")
    print(" [2] 직접 연차 / 키워드 / 지역 입력하기")
    
    try:
        choice = input("\n👉 원하시는 번호를 선택하세요 [기본값 1]: ").strip()
    except Exception:
        choice = "1"

    if choice != "2":
        print("\n -> [기본 조건]으로 검색을 진행합니다.")
        return config.DEFAULT_COMPANY_YEARS, config.DEFAULT_KEYWORDS, config.DEFAULT_REGIONS

    # 직접 입력 선택 시
    try:
        print("\n1. 회사 연차 (예: 예비창업자, 3년이내, 7년이내 등)")
        years_input = input(f"   👉 입력 [기본값: {', '.join(config.DEFAULT_COMPANY_YEARS)}]: ").strip()
        user_years = [y.strip() for y in years_input.split(",") if y.strip()] if years_input else config.DEFAULT_COMPANY_YEARS

        print("\n2. 검색 키워드 (예: AI, 블록체인, 로봇 등)")
        keywords_input = input(f"   👉 입력 [기본값: {', '.join(config.DEFAULT_KEYWORDS)}]: ").strip()
        user_keywords = [k.strip() for k in keywords_input.split(",") if k.strip()] if keywords_input else config.DEFAULT_KEYWORDS

        print("\n3. 지역 (예: 전국, 서울, 경기, 부산 등)")
        regions_input = input(f"   👉 입력 [기본값: {', '.join(config.DEFAULT_REGIONS)}]: ").strip()
        user_regions = [r.strip() for r in regions_input.split(",") if r.strip()] if regions_input else config.DEFAULT_REGIONS

        return user_years, user_keywords, user_regions
    except Exception:
        print("\n [안내] 입력 중 예외가 발생하여 [기본 조건]으로 진행합니다.")
        return config.DEFAULT_COMPANY_YEARS, config.DEFAULT_KEYWORDS, config.DEFAULT_REGIONS

def sort_by_date_desc(items, date_key="start_date"):
    """최신 공고 시작일(start_date) 기준 내림차순 정렬 (최신 공고가 상단으로)"""
    def extract_date(item):
        d_str = item.get(date_key, "")
        try:
            return datetime.strptime(d_str[:10], "%Y-%m-%d")
        except Exception:
            return datetime.min
            
    return sorted(items, key=extract_date, reverse=True)

def run_pipeline(user_years=None, user_keywords=None, user_regions=None):
    """전체 수집 및 분석 파이프라인 실행"""
    
    # 전달받은 입력값이 없으면 대화형 메뉴 호출
    if user_years is None or user_keywords is None or user_regions is None:
        user_years, user_keywords, user_regions = get_user_inputs()

    print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 크롤링 및 검색을 시작합니다...")

    # 1. 크롤러 모듈 객체 생성
    kstartup = KStartupScraper()
    g2b = G2BScraper()

    # 2. 현재 공고 수집 (K-Startup + 조달청)
    print("-> 현재 진행/예비 공고 수집 중...")
    raw_kstartup = kstartup.fetch_current_announcements()
    raw_g2b = g2b.fetch_current_bids()
    all_current_announcements = raw_kstartup + raw_g2b

    # 3. 사용자 입력 조건 (연차, 키워드, 지역) 필터링
    print("-> 입력하신 조건(연차, 키워드, 지역)으로 데이터 필터링 중...")
    filtered_current = filter_announcements(
        all_current_announcements,
        user_years,
        user_keywords,
        user_regions
    )

    # 4. 이전 수집 기록 제외 없이, 현재 공고 중인 전체 목록을 최신순(내림차순) 정렬
    current_announcements_sorted = sort_by_date_desc(filtered_current, date_key="start_date")

    # 5. 향후 1~3개월 내 '공고 예상 사업' 수집 (작년 동기 공고 기준)
    print("-> 작년 실적 데이터 기반 1~3개월 후 공고 예상 사업 수집 중...")
    past_kstartup = kstartup.fetch_historical_announcements_last_year(
        config.PREDICTION_MONTHS_START, config.PREDICTION_MONTHS_END
    )
    past_g2b = g2b.fetch_historical_bids_last_year(
        config.PREDICTION_MONTHS_START, config.PREDICTION_MONTHS_END
    )
    all_past_announcements = past_kstartup + past_g2b

    # 예상 사업 조건 필터링 및 예상 공고일 기준 최신순 정렬
    predicted_filtered = filter_announcements(
        all_past_announcements,
        user_years,
        user_keywords,
        user_regions
    )
    predicted_announcements_sorted = sort_by_date_desc(predicted_filtered, date_key="expected_date")

    # 6. 결과 출력 및 HTML 리포트 저장
    display_results(
        current_announcements_sorted,
        predicted_announcements_sorted,
        user_years,
        user_keywords,
        user_regions
    )

    date_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_filename = os.path.join(config.OUTPUT_DIR, f"report_{date_str}.html")
    export_to_html(
        current_announcements_sorted,
        predicted_announcements_sorted,
        user_years,
        user_keywords,
        user_regions,
        report_filename
    )

    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 수집 및 리포트 생성이 완료되었습니다.")

if __name__ == "__main__":
    run_pipeline()
