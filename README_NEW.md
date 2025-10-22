# LinkedIn 自動爬蟲與內容分析系統

## 🎯 項目簡介

這是一個功能完整的 LinkedIn 自動爬蟲系統，可以：

- 🔍 **自動搜尋並爬取**特定公司 CEO 的 LinkedIn 貼文
- 🤖 **使用 OpenAI API** 進行智能內容分析、摘要和關鍵字生成
- 📧 **自動發送郵件**包含詳細的分析報告
- 📊 **多格式輸出**：JSON、CSV 和 HTML 報告

## 🚀 快速開始

### 1. 一鍵啟動（推薦）

```bash
python quick_start.py
```

這個腳本會自動檢查環境、創建配置文件，並引導你完成設置。

### 2. 手動設置

1. **安裝依賴**
   ```bash
   pip install -r requirements.txt
   ```

2. **下載 ChromeDriver**
   - 前往 [ChromeDriver 官網](https://chromedriver.chromium.org/)
   - 下載與你的 Chrome 版本相符的驅動
   - 將 `chromedriver.exe` 放在項目根目錄

3. **配置設定**
   ```bash
   cp config.json config_backup.json  # 備份配置
   # 編輯 config.json，填入你的真實配置
   ```

4. **運行程式**
   ```bash
   python linkedin_auto_scraper.py
   ```

## 📁 項目結構

```
linkedin-scraper/
├── linkedin_auto_scraper.py    # 主程式
├── quick_start.py             # 快速啟動腳本
├── example_usage.py           # 使用示例
├── config.json                # 配置文件
├── requirements.txt           # Python 依賴
├── setup_guide.md            # 詳細設置指南
├── chromedriver.exe          # Chrome 驅動（需下載）
└── 輸出文件/
    ├── linkedin_posts_*.json  # 完整數據
    ├── linkedin_posts_*.csv   # 表格格式
    └── linkedin_scraper.log   # 運行日誌
```

## ⚙️ 配置說明

### config.json 配置文件

```json
{
  "linkedin": {
    "username": "your_linkedin_email@example.com",
    "password": "your_linkedin_password"
  },
  "openai": {
    "api_key": "sk-your_openai_api_key_here"
  },
  "email": {
    "server": "smtp.gmail.com",
    "port": 587,
    "username": "your_email@gmail.com",
    "password": "your_gmail_app_password",
    "recipient": "recipient@example.com"
  },
  "chromedriver_path": "./chromedriver.exe"
}
```

### 必要配置項

1. **LinkedIn 帳號**：用於登入和爬取數據
2. **OpenAI API Key**：用於內容分析（可選）
3. **郵件設定**：用於發送報告（可選）

### 可選配置項

- 如果不配置 OpenAI，程式仍會爬取數據但跳過智能分析
- 如果不配置郵件，程式會將結果保存到本地文件

## 🔧 使用方法

### 基本使用

```python
from linkedin_auto_scraper import LinkedInAutoScraper

# 創建爬蟲實例
scraper = LinkedInAutoScraper()

# 爬取特定公司 CEO 的貼文
scraper.run("Tesla", max_posts=10)
```

### 批量處理

```python
companies = ["Tesla", "Apple", "Microsoft"]
scraper = LinkedInAutoScraper()

for company in companies:
    scraper.run(company, max_posts=5)
    time.sleep(30)  # 避免被限制
```

### 自定義分析

```python
from linkedin_auto_scraper import OpenAIAnalyzer

analyzer = OpenAIAnalyzer("your_api_key")
analysis = analyzer.summarize_post("貼文內容...")
print(analysis)
```

## 📊 輸出格式

### 1. JSON 文件
包含完整的貼文數據和分析結果：
```json
{
  "id": 1,
  "content": "貼文內容...",
  "timestamp": "2小時前",
  "reactions": {"likes": 150, "comments": 23},
  "analysis": {
    "summary": "內容摘要",
    "keywords": ["關鍵字1", "關鍵字2"],
    "sentiment": "正面",
    "category": "技術創新"
  }
}
```

### 2. CSV 文件
適合用 Excel 分析的表格格式

### 3. HTML 郵件報告
包含格式化的分析報告，自動發送到指定郵箱

## 🎨 功能特色

### 智能內容分析
- 📝 **自動摘要**：將長篇貼文濃縮為精簡摘要
- 🏷️ **關鍵字提取**：識別重要關鍵字和話題標籤
- 😊 **情感分析**：判斷貼文的情感傾向（正面/中性/負面）
- 📂 **話題分類**：自動歸類貼文主題

### 數據收集
- 👤 **自動搜尋**：根據公司名稱自動找到 CEO 個人頁面
- 📈 **互動數據**：收集點讚、評論、分享等互動指標
- ⏰ **時間戳記**：記錄貼文發布時間
- 🔄 **批量處理**：支持一次處理多個公司

### 報告生成
- 📧 **自動郵件**：生成 HTML 格式的美觀報告
- 📊 **多種格式**：支持 JSON、CSV、HTML 多種輸出
- 📝 **詳細日誌**：記錄完整的運行過程

## ⚠️ 注意事項

### 法律合規
- ✅ 僅用於合法的商業研究目的
- ✅ 遵守 LinkedIn 服務條款
- ✅ 尊重他人隱私權

### 技術限制
- 🕐 建議在請求間加入適當延遲
- 🔒 LinkedIn 可能檢測自動化行為
- 🧩 遇到驗證碼需手動處理

### 最佳實踐
- 📊 合理設置爬取數量（建議 ≤ 20 篇）
- ⏱️ 避免頻繁請求（間隔 ≥ 30 秒）
- 🔄 定期更新 ChromeDriver

## 🛠️ 故障排除

### 常見問題

**Q: 無法登入 LinkedIn？**
```
A: 1. 檢查用戶名密碼是否正確
   2. 嘗試手動登入一次解除安全限制
   3. 檢查是否需要處理驗證碼
```

**Q: OpenAI API 調用失敗？**
```
A: 1. 檢查 API Key 是否正確
   2. 確保帳戶有足夠額度
   3. 檢查網路連接
```

**Q: 郵件發送失敗？**
```
A: 1. 檢查 SMTP 設定
   2. 確保使用應用程式密碼而非登入密碼
   3. 檢查防火牆設定
```

**Q: 找不到 CEO 個人頁面？**
```
A: 1. 嘗試更具體的搜尋關鍵字
   2. 手動提供 LinkedIn 個人頁面 URL
   3. 檢查公司名稱拼寫
```

### 日誌分析
查看 `linkedin_scraper.log` 文件獲取詳細的錯誤信息和運行狀態。

## 🔮 進階功能

### 定時自動執行

**Windows 任務排程器**：
```cmd
schtasks /create /tn "LinkedIn爬蟲" /tr "python C:\path\to\linkedin_auto_scraper.py" /sc daily /st 09:00
```

**Linux/Mac Crontab**：
```bash
0 9 * * * cd /path/to/project && python linkedin_auto_scraper.py
```

### 自定義分析提示詞
修改 `OpenAIAnalyzer` 類來自定義分析重點：

```python
def customize_prompt(self, content, focus_areas):
    return f"重點分析 {focus_areas} 相關內容: {content}"
```

## 📈 性能優化

- 使用無頭瀏覽器模式提升速度
- 實現智能重試機制
- 添加請求緩存減少重複爬取
- 使用代理池避免 IP 限制

## 🤝 貢獻指南

歡迎提交 Issue 和 Pull Request！

1. Fork 本項目
2. 創建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 開啟 Pull Request

## 📄 許可證

本項目採用 MIT 許可證 - 查看 [LICENSE](LICENSE) 文件了解詳情。

## 🙏 致謝

- [Selenium](https://selenium-python.readthedocs.io/) - 網頁自動化框架
- [OpenAI](https://openai.com/) - AI 內容分析
- [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/) - HTML 解析
- [Pandas](https://pandas.pydata.org/) - 數據處理

---

**免責聲明**：此工具僅供學習和合法商業研究使用。使用者需自行承擔使用風險，並確保遵守相關法律法規和平台服務條款。