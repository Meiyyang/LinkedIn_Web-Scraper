# LinkedIn 貼文爬蟲 + AI 摘要系統 - 安裝指南

## 📋 功能特色

1. **自動爬取特定用戶的 LinkedIn 貼文**
2. **使用 OpenAI GPT 自動生成摘要**
3. **自動提取關鍵字標籤**
4. **自動發送精美的 HTML 格式郵件報告**
5. **保存 JSON 格式數據以供後續分析**

---

## 🚀 快速開始

### 1. 安裝依賴

```bash
pip install -r requirements.txt
```

### 2. 下載 ChromeDriver

**Windows:**
- 從 [ChromeDriver 官網](https://chromedriver.chromium.org/downloads) 下載與你的 Chrome 瀏覽器版本相匹配的 ChromeDriver
- 將 `chromedriver.exe` 放在專案根目錄下

**macOS/Linux:**
```bash
# 使用 Homebrew (macOS)
brew install chromedriver

# 或手動下載後給予執行權限
chmod +x chromedriver
```

### 3. 配置 config.json

複製並編輯 `config.json` 文件：

```json
{
  "linkedin": {
    "email": "你的LinkedIn郵箱",
    "password": "你的LinkedIn密碼",
    "target_profile_url": "https://www.linkedin.com/in/目標用戶名/"
  },
  
  "openai": {
    "enabled": true,
    "api_key": "你的OpenAI_API_Key",
    "model": "gpt-3.5-turbo"
  },
  
  "email": {
    "enabled": true,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "發件人郵箱@gmail.com",
    "sender_password": "郵箱密碼或應用專用密碼",
    "recipient_email": "收件人郵箱@example.com"
  },
  
  "max_posts": 10
}
```

### 4. 運行程式

```bash
python linkedin_scraper_with_ai.py
```

---

## 🔧 詳細配置說明

### LinkedIn 設定

- **email**: 你的 LinkedIn 登入郵箱
- **password**: 你的 LinkedIn 密碼
- **target_profile_url**: 目標用戶的 LinkedIn 主頁 URL
  - 格式：`https://www.linkedin.com/in/用戶名/`
  - 或者：`https://www.linkedin.com/in/用戶名/recent-activity/all/`

### OpenAI 設定

1. **獲取 API Key:**
   - 訪問 [OpenAI Platform](https://platform.openai.com/)
   - 註冊/登入帳號
   - 前往 API Keys 頁面創建新的 API Key
   - 複製 API Key 到配置文件中

2. **模型選擇:**
   - `gpt-3.5-turbo`: 速度快，成本低（推薦）
   - `gpt-4`: 質量更高，但成本較高

3. **關閉 AI 功能:**
   - 設置 `"enabled": false` 可以只爬取貼文，不使用 AI 分析

### 郵件設定

#### 使用 Gmail

1. **啟用兩步驗證:**
   - 前往 [Google 帳戶安全設置](https://myaccount.google.com/security)
   - 啟用「兩步驗證」

2. **生成應用專用密碼:**
   - 在安全設置中找到「應用專用密碼」
   - 選擇「郵件」和「Windows 電腦」（或其他設備）
   - 生成 16 位密碼
   - 將此密碼填入 `sender_password` 欄位

3. **配置:**
```json
"email": {
  "smtp_server": "smtp.gmail.com",
  "smtp_port": 587,
  "sender_email": "你的Gmail地址",
  "sender_password": "16位應用專用密碼",
  "recipient_email": "收件人郵箱"
}
```

#### 使用其他郵箱服務

**Outlook/Hotmail:**
```json
"smtp_server": "smtp-mail.outlook.com",
"smtp_port": 587
```

**Yahoo:**
```json
"smtp_server": "smtp.mail.yahoo.com",
"smtp_port": 465
```

**QQ 郵箱:**
```json
"smtp_server": "smtp.qq.com",
"smtp_port": 465
```

**163 郵箱:**
```json
"smtp_server": "smtp.163.com",
"smtp_port": 465
```

---

## 📖 使用範例

### 範例 1: 爬取公司 CEO 的貼文並發送郵件

```json
{
  "linkedin": {
    "email": "myemail@example.com",
    "password": "mypassword",
    "target_profile_url": "https://www.linkedin.com/in/satyanadella/"
  },
  "openai": {
    "enabled": true,
    "api_key": "sk-..."
  },
  "email": {
    "enabled": true,
    "sender_email": "myemail@gmail.com",
    "recipient_email": "team@company.com"
  },
  "max_posts": 5
}
```

### 範例 2: 只爬取和保存數據，不發送郵件

```json
{
  "openai": {
    "enabled": true
  },
  "email": {
    "enabled": false
  },
  "max_posts": 20
}
```

### 範例 3: 只爬取，不使用 AI 也不發郵件

```json
{
  "openai": {
    "enabled": false
  },
  "email": {
    "enabled": false
  }
}
```

---

## 📊 輸出結果

### 1. JSON 文件
程式會生成一個 JSON 文件，包含所有爬取的數據：

```
linkedin_posts_20251022_143025.json
```

格式：
```json
[
  {
    "index": 1,
    "author": "作者姓名",
    "title": "作者職位",
    "time": "發布時間",
    "content": "貼文內容",
    "summary": "AI生成的摘要",
    "keywords": ["關鍵字1", "關鍵字2"],
    "scraped_at": "2025-10-22 14:30:25"
  }
]
```

### 2. 郵件報告
精美的 HTML 格式郵件，包含：
- 每篇貼文的 AI 摘要
- 自動提取的關鍵字標籤
- 原始貼文內容
- 作者資訊和時間戳

---

## ⚠️ 注意事項

### LinkedIn 使用限制

1. **不要過度爬取**
   - LinkedIn 有反爬蟲機制
   - 建議設置 `max_posts` 不超過 20
   - 不要短時間內多次運行

2. **帳號安全**
   - 不要分享你的 `config.json` 文件
   - 考慮使用環境變量存儲敏感信息

3. **遵守 LinkedIn 服務條款**
   - 此工具僅供個人學習和研究使用
   - 請遵守 LinkedIn 的使用條款

### OpenAI API 費用

- GPT-3.5-Turbo: ~$0.002 / 1K tokens
- GPT-4: ~$0.03 / 1K tokens
- 10 篇貼文大約使用 5K-10K tokens
- 建議設置 API 使用限額

### 故障排除

**問題 1: ChromeDriver 版本不匹配**
```
解決方法: 確保 ChromeDriver 版本與 Chrome 瀏覽器版本相符
```

**問題 2: LinkedIn 登入失敗**
```
解決方法: 
1. 檢查帳號密碼是否正確
2. 嘗試手動登入一次，完成驗證
3. 關閉兩步驗證或使用應用專用密碼
```

**問題 3: OpenAI API 錯誤**
```
解決方法:
1. 檢查 API Key 是否正確
2. 確認帳戶有足夠的額度
3. 檢查網路連接
```

**問題 4: 郵件發送失敗**
```
解決方法:
1. Gmail 需要使用應用專用密碼
2. 檢查 SMTP 設置是否正確
3. 確認防火牆未阻擋端口
```

---

## 🔄 定時自動執行

### Windows (Task Scheduler)

1. 創建批次文件 `run_scraper.bat`:
```batch
@echo off
cd /d "C:\path\to\your\project"
python linkedin_scraper_with_ai.py
```

2. 使用任務排程器設置定時執行

### Linux/macOS (Cron)

```bash
# 編輯 crontab
crontab -e

# 每天早上 9 點執行
0 9 * * * cd /path/to/project && python3 linkedin_scraper_with_ai.py
```

---

## 📝 進階自定義

### 修改 AI 提示詞

在 `linkedin_scraper_with_ai.py` 中找到 `summarize_with_openai` 方法，修改 `prompt` 變量：

```python
prompt = f"""請分析以下 LinkedIn 貼文，並提供：
1. 一句話摘要
2. 主要觀點（3-5點）
3. 情感分析（正面/中性/負面）
4. 行業類別
5. 關鍵字標籤

貼文內容：
{post_content}
"""
```

### 自定義郵件樣式

在 `_generate_email_html` 方法中修改 HTML 樣式和布局。

---

## 🤝 貢獻

歡迎提交 Issue 和 Pull Request！

## 📄 授權

MIT License

---

## 💡 常見問題 FAQ

**Q: 可以同時爬取多個用戶嗎？**
A: 可以，修改代碼將 `target_profile_url` 改為列表，並使用循環處理。

**Q: 如何只爬取最近幾天的貼文？**
A: 可以在爬取後根據時間戳過濾結果。

**Q: 支持爬取評論嗎？**
A: 當前版本不支持，但可以擴展代碼添加此功能。

**Q: 可以用於商業用途嗎？**
A: 請遵守 LinkedIn 服務條款，建議僅用於個人學習研究。

---

**祝你使用愉快！** 🎉
