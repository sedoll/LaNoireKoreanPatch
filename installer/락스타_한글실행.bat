@echo off
chcp 65001 > nul
title L.A. Noire 한글 실행 (락스타 런처 단독판)
cd /d "%~dp0"
echo ============================================
echo   L.A. Noire 한글 실행 (락스타 런처 단독판, 베타)
echo   Steam판은 한글패치_설치.bat을 사용해 주세요.
echo ============================================
echo.
"%~dp0python\python.exe" -I "%~dp0patcher\patcher.py" rockstar
if errorlevel 5 if not errorlevel 6 if not "%~1"=="elevated" goto elevate
echo.
pause
exit /b
:elevate
echo.
echo 관리자 권한이 필요합니다. 권한 요청 창에서 [예]를 눌러 주세요.
powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -ArgumentList elevated -Verb RunAs"
exit /b
