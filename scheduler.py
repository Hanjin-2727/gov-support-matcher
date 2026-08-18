import sys, os
venv_site_pkg = os.path.expanduser("~/.venvs/gov_pj/lib/python3.12/site-packages")
if os.path.exists(venv_site_pkg) and venv_site_pkg not in sys.path:
    sys.path.insert(0, venv_site_pkg)

import time
import schedule
from datetime import datetime
import config
from gov_pj import run_pipeline

def job():
    print(f"\n[스케줄러 동작] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - 주간 자동 수집 시작")
    try:
        # 자동 실행 시에는 config에 설정된 기본값으로 실행
        run_pipeline(
            user_years=config.DEFAULT_COMPANY_YEARS,
            user_keywords=config.DEFAULT_KEYWORDS,
            user_regions=config.DEFAULT_REGIONS
        )
    except Exception as e:
        print(f"[에러] 스케줄러 실행 중 오류 발생: {e}")

# 매주 화요일 오전 09:00 실행
schedule.every().tuesday.at("09:00").do(job)

# 매주 금요일 오전 09:00 실행
schedule.every().friday.at("09:00").do(job)

print("="*60)
print("🚀 정부지원사업 & 조달청 공고 자동 알림 스케줄러가 시작되었습니다.")
print("   - 실행 주기: 매주 화요일 및 금요일 오전 09:00")
print("   - 종료하려면 Ctrl + C를 누르세요.")
print("="*60)

# 최초 1회 실행 후 대기
job()

while True:
    schedule.run_pending()
    time.sleep(60)
