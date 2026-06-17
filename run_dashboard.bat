@echo off
chcp 65001 > nul
echo ================================================
echo  핀테크 마케팅 대시보드 실행기
echo ================================================

where python >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo [오류] Python이 설치되어 있지 않습니다.
    echo.
    echo 아래 순서대로 설치해주세요:
    echo  1. https://www.python.org/downloads/ 접속
    echo  2. Python 3.11 또는 3.12 다운로드 ^& 설치
    echo     ^(설치 시 "Add Python to PATH" 반드시 체크!^)
    echo  3. 이 파일 다시 실행
    echo.
    pause
    exit /b 1
)

echo [1/2] 패키지 설치 중...
pip install -q -r "%~dp0requirements.txt"

echo [2/2] 대시보드 실행 중...
echo.
echo 브라우저에서 http://localhost:8501 로 접속하세요.
echo 종료하려면 이 창에서 Ctrl+C 를 누르세요.
echo.
streamlit run "%~dp0app.py" --server.port 8501
pause
