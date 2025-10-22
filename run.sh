#!/bin/bash
# Linux/macOS 腳本 - 運行 LinkedIn 爬蟲

echo "========================================"
echo "LinkedIn 爬蟲 + AI 摘要 + 郵件系統"
echo "========================================"
echo

# 檢查 Python 是否安裝
if ! command -v python3 &> /dev/null; then
    echo "錯誤: 未找到 Python3，請先安裝"
    exit 1
fi

# 檢查配置文件是否存在
if [ ! -f config.json ]; then
    echo "錯誤: 未找到 config.json，請先配置"
    exit 1
fi

# 檢查依賴是否安裝
echo "檢查依賴套件..."
if ! python3 -c "import selenium" &> /dev/null; then
    echo "正在安裝依賴套件..."
    pip3 install -r requirements.txt
fi

echo
echo "開始運行爬蟲..."
echo

# 運行主程式
python3 linkedin_scraper_with_ai.py

echo
echo "執行完成！"
