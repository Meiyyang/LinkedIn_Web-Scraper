# LinkedIn 自動爬蟲設置指南

## 功能介紹

這個 LinkedIn 自動爬蟲系統可以：

1. **自動搜尋並爬取**特定公司 CEO 的 LinkedIn 貼文
2. **使用 OpenAI API** 進行內容摘要和關鍵字生成
3. **自動發送郵件**包含分析報告

## 安裝步驟

### 1. 安裝 Python 依賴

```bash
pip install -r requirements.txt
```

### 2. 下載 ChromeDriver

- 前往 [ChromeDriver 官網](https://chromedriver.chromium.org/)
- 下載與你的 Chrome 瀏覽器版本相符的 ChromeDriver
- 將 `chromedriver.exe` 放在專案根目錄

### 3. 配置 config.json

編輯 `config.json` 文件，填入你的配置：

```json
{
  "linkedin": {
    "username": "你的LinkedIn郵箱",
    "password": "你的LinkedIn密碼"
  },
  "openai": {
    "api_key": "你的OpenAI API Key"
  },
  "email": {
    "server": "smtp.gmail.com",
    "port": 587,
    "username": "你的Gmail郵箱",
    "password": "你的Gmail應用程式密碼",
    "recipient": "接收報告的郵箱"
  },
  "chromedriver_path": "./chromedriver.exe"
}
```

## 配置說明

### LinkedIn 配置
- `username`: 你的 LinkedIn 登入郵箱
- `password`: 你的 LinkedIn 登入密碼

### OpenAI 配置
- `api_key`: 你的 OpenAI API Key
  - 前往 [OpenAI 官網](https://platform.openai.com/api-keys) 獲取

### 郵件配置（Gmail 範例）
- `server`: SMTP 伺服器地址
- `port`: SMTP 端口
- `username`: 發送郵件的 Gmail 地址
- `password`: Gmail 應用程式密碼（不是登入密碼）
- `recipient`: 接收報告的郵箱地址

#### 如何獲取 Gmail 應用程式密碼：
1. 登入你的 Google 帳戶
2. 前往「安全性」設定
3. 開啟「兩步驟驗證」
4. 生成「應用程式密碼」
5. 將生成的 16 位密碼填入配置

## 使用方法

### 方法 1：命令行運行

```bash
python linkedin_auto_scraper.py
```

然後按提示輸入：
- 公司名稱（例如：Tesla, Apple, Microsoft）
- 要爬取的貼文數量

### 方法 2：程式碼調用

```python
from linkedin_auto_scraper import LinkedInAutoScraper

scraper = LinkedInAutoScraper()
scraper.run("Tesla", max_posts=15)  # 爬取 Tesla CEO 的 15 篇貼文
```

## 輸出文件

程式會生成以下文件：

1. **JSON 文件**: `linkedin_posts_公司名_時間戳.json`
   - 包含完整的貼文數據和分析結果

2. **CSV 文件**: `linkedin_posts_公司名_時間戳.csv`
   - 適合用 Excel 開啟的表格格式

3. **日誌文件**: `linkedin_scraper.log`
   - 記錄程式運行過程和錯誤信息

4. **郵件報告**: 自動發送包含分析結果的 HTML 報告

## 注意事項

### 法律和道德考量
- 請確保你的使用符合 LinkedIn 的服務條款
- 僅用於合法的商業研究目的
- 尊重他人的隱私權

### 技術注意事項
- 建議在爬取間隔中加入適當的延遲
- LinkedIn 可能會檢測自動化行為，請謹慎使用
- 如果遇到驗證碼，需要手動處理

### 常見問題

**Q: 程式無法登入 LinkedIn？**
A: 檢查用戶名密碼是否正確，或嘗試手動登入一次以解除安全限制

**Q: OpenAI API 調用失敗？**
A: 檢查 API Key 是否正確，確保帳戶有足夠的額度

**Q: 郵件發送失敗？**
A: 檢查 SMTP 設定，確保使用了正確的應用程式密碼

**Q: 找不到 CEO 個人頁面？**
A: 嘗試使用更具體的搜尋關鍵字，或手動提供 LinkedIn 個人頁面 URL

## 進階功能

### 自定義分析提示詞

你可以修改 `OpenAIAnalyzer` 類中的 `prompt` 來自定義分析內容：

```python
def customize_analysis_prompt(self, content: str, focus_areas: List[str]) -> str:
    focus_text = ", ".join(focus_areas)
    return f"""
    請重點分析以下領域的內容: {focus_text}
    
    貼文內容: {content}
    
    請提供詳細的分析...
    """
```

### 定期自動執行

使用系統的定時任務功能：

**Windows (任務排程器)**:
```
schtasks /create /tn "LinkedIn爬蟲" /tr "python C:\path\to\linkedin_auto_scraper.py" /sc daily /st 09:00
```

**Linux/Mac (crontab)**:
```
0 9 * * * cd /path/to/project && python linkedin_auto_scraper.py
```

## 支援和更新

如有問題或建議，請查看日誌文件或聯繫開發者。

---

**免責聲明**: 此工具僅供學習和合法商業研究使用。使用者需自行承擔使用風險，並確保遵守相關法律法規和平台服務條款。