# 快速開始指南 🚀

## 5 分鐘快速設置

### 第 1 步：安裝依賴 (1 分鐘)

```bash
pip install -r requirements.txt
```

### 第 2 步：配置文件 (2 分鐘)

編輯 `config.json`：

```json
{
  "linkedin": {
    "email": "你的LinkedIn郵箱",
    "password": "你的LinkedIn密碼",
    "target_profile_url": "https://www.linkedin.com/in/目標用戶/"
  },
  "openai": {
    "enabled": true,
    "api_key": "sk-你的OpenAI_API_Key"
  },
  "email": {
    "enabled": true,
    "sender_email": "你的Gmail",
    "sender_password": "Gmail應用專用密碼",
    "recipient_email": "收件人郵箱"
  }
}
```

### 第 3 步：獲取必要的密鑰 (2 分鐘)

#### OpenAI API Key
1. 訪問 https://platform.openai.com/api-keys
2. 點擊 "Create new secret key"
3. 複製密鑰到 config.json

#### Gmail 應用專用密碼
1. 訪問 https://myaccount.google.com/apppasswords
2. 選擇 "郵件" 和 "Windows 電腦"
3. 生成 16 位密碼
4. 複製到 config.json

### 第 4 步：運行程式

**Windows:**
```bash
python linkedin_scraper_with_ai.py
# 或雙擊 run.bat
```

**macOS/Linux:**
```bash
python3 linkedin_scraper_with_ai.py
# 或運行 ./run.sh
```

---

## 🎯 常見使用場景

### 場景 1: 追蹤公司 CEO 的最新動態

```json
{
  "linkedin": {
    "target_profile_url": "https://www.linkedin.com/in/satyanadella/"
  },
  "max_posts": 5
}
```

### 場景 2: 只爬取，不使用 AI

```json
{
  "openai": {
    "enabled": false
  }
}
```

### 場景 3: 爬取並分析，但不發郵件

```json
{
  "openai": {
    "enabled": true
  },
  "email": {
    "enabled": false
  }
}
```

---

## ⚙️ 設置定時任務

### Windows

1. 創建 `task.bat`:
```batch
cd C:\path\to\project
python linkedin_scraper_with_ai.py
```

2. 打開「任務排程器」 → 創建基本任務 → 設置時間 → 選擇 task.bat

### macOS/Linux

```bash
crontab -e

# 每天早上 9 點執行
0 9 * * * cd /path/to/project && python3 linkedin_scraper_with_ai.py
```

---

## 📋 檢查清單

在運行前，請確保：

- [ ] 已安裝 Python 3.8+
- [ ] 已安裝 Chrome 瀏覽器
- [ ] 已下載 ChromeDriver（Windows 用戶）
- [ ] 已填寫 config.json 中的所有必要資訊
- [ ] LinkedIn 帳號可以正常登入
- [ ] OpenAI API Key 有效且有額度
- [ ] Gmail 應用專用密碼已生成（如使用 Gmail）

---

## 🆘 遇到問題？

### 問題 1: 登入失敗
**解決**: 手動登入一次 LinkedIn，完成任何驗證

### 問題 2: ChromeDriver 錯誤
**解決**: 確保 ChromeDriver 版本與 Chrome 瀏覽器匹配

### 問題 3: OpenAI API 錯誤
**解決**: 
- 檢查 API Key 是否正確
- 確認帳戶有額度
- 檢查網路連接

### 問題 4: 郵件發送失敗
**解決**: 
- Gmail 需要使用「應用專用密碼」
- 確認 SMTP 設置正確

---

## 📖 更多資訊

- 完整文檔: [setup_guide_zh.md](setup_guide_zh.md)
- 使用範例: [example_usage.py](example_usage.py)
- 原始項目: [README.md](README.md)

---

**準備好了？開始使用吧！** 🎉
