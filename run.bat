@echo off
REM Windows 批次文件 - 運行 LinkedIn 爬蟲

echo ========================================
echo LinkedIn 爬蟲 + AI 摘要 + 郵件系統
echo ========================================
echo.

REM 檢查 Python 是否安裝
python --version >nul 2>&1
if errorlevel 1 (
    echo 錯誤: 未找到 Python，請先安裝 Python
    pause
    exit /b 1
)

REM 檢查配置文件是否存在
if not exist config.json (
    echo 錯誤: 未找到 config.json，請先配置
    pause
    exit /b 1
)

REM 檢查依賴是否安裝
echo 檢查依賴套件...
pip show selenium >nul 2>&1
if errorlevel 1 (
    echo 正在安裝依賴套件...
    pip install -r requirements.txt
)

echo.
echo 開始運行爬蟲...
echo.

REM 運行主程式
python linkedin_scraper_with_ai.py

echo.
echo 執行完成！
pause
