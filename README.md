# LinkedIn_Web-Scraper

Scrape LinkedIn posts and content based on keywords.
It can also scrape content on the basis of tags.
Scrape LinkedIn posts and content based on keywords and tags.
<br>
This web scraping software may directly access the World Wide Web using the Hypertext Transfer Protocol or a web browser.
<br>

![alt](https://github.com/aniketgupta1902/LinkedIn_Web-Scraper/blob/master/linkedin%20webscrapper.PNG)
![alt](https://wizardsourcer.com/wp-content/uploads/2021/03/Scraping-LinkedIn-.png)
<br>
Please see config.txt for full details and usage instructions.

 - Feel free to contribute to this project.
 _ Enjoy opensource!

---

## 🆕 新增功能：LinkedIn 自動爬蟲 + AI 摘要 + 郵件系統

### 新增文件：

1. **`linkedin_scraper_with_ai.py`** - 主程式
   - 自動爬取特定公司老闆/用戶的 LinkedIn 貼文
   - 使用 OpenAI GPT 自動生成摘要和關鍵字
   - 自動發送精美 HTML 格式郵件報告

2. **`config.json`** - 配置文件
   - LinkedIn 登入資訊
   - 目標用戶 URL
   - OpenAI API 設定
   - 郵件服務器設定

3. **`requirements.txt`** - Python 依賴套件

4. **`setup_guide_zh.md`** - 完整中文安裝和使用指南

### 快速開始：

```bash
# 1. 安裝依賴
pip install -r requirements.txt

# 2. 編輯 config.json，填入你的資訊
# 3. 運行程式
python linkedin_scraper_with_ai.py
```

### 主要功能：

✅ 自動爬取特定用戶的最新 LinkedIn 貼文  
✅ OpenAI GPT 自動生成中文摘要  
✅ 智能提取關鍵字標籤  
✅ 自動發送精美郵件報告  
✅ 保存 JSON 格式數據  

詳細說明請參閱 **[setup_guide_zh.md](setup_guide_zh.md)**
