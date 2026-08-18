@echo off
chcp 65001 > nul
echo =========================================================
echo Windows 작업 스케줄러에 정부지원사업 크롤러 등록 중...
echo (매주 화요일, 금요일 오전 09:00 자동 실행)
echo =========================================================

set SCRIPT_DIR=%~dp0
set PYTHON_EXEC=python

schtasks /create /tn "GovGrant_Crawler_Tuesday" /tr "%PYTHON_EXEC% \"%SCRIPT_DIR%scheduler.py\"" /sc weekly /d TUE /st 09:00 /f
schtasks /create /tn "GovGrant_Crawler_Friday" /tr "%PYTHON_EXEC% \"%SCRIPT_DIR%scheduler.py\"" /sc weekly /d FRI /st 09:00 /f

echo.
echo [완료] Windows 작업 스케줄러 등록이 성공적으로 마무리되었습니다.
pause
