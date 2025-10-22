#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn 自動爬蟲系統
功能：
1. 爬取特定公司老闆的 LinkedIn 貼文
2. 使用 OpenAI API 進行內容摘要和關鍵字生成
3. 自動發送郵件通知

作者：AI Assistant
日期：2024
"""

import os
import time
import json
import smtplib
import logging
from datetime import datetime
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
from typing import List, Dict, Optional

import openai
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import pandas as pd


class LinkedInScraper:
    """LinkedIn 爬蟲類別"""
    
    def __init__(self, config_file: str = "config.json"):
        """初始化爬蟲"""
        self.config = self.load_config(config_file)
        self.driver = None
        self.setup_logging()
        
    def load_config(self, config_file: str) -> Dict:
        """載入配置文件"""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.error(f"配置文件 {config_file} 不存在")
            return {}
    
    def setup_logging(self):
        """設置日誌"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('linkedin_scraper.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_driver(self):
        """設置 Chrome 驅動"""
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # 如果要在無頭模式運行（可選）
        # chrome_options.add_argument("--headless")
        
        try:
            self.driver = webdriver.Chrome(
                executable_path=self.config.get('chromedriver_path', './chromedriver.exe'),
                options=chrome_options
            )
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.logger.info("Chrome 驅動設置成功")
        except Exception as e:
            self.logger.error(f"Chrome 驅動設置失敗: {e}")
            raise
    
    def login_linkedin(self):
        """登入 LinkedIn"""
        try:
            self.driver.get("https://www.linkedin.com/login")
            time.sleep(3)
            
            # 輸入用戶名
            username_field = self.driver.find_element(By.ID, "username")
            username_field.send_keys(self.config['linkedin']['username'])
            
            # 輸入密碼
            password_field = self.driver.find_element(By.ID, "password")
            password_field.send_keys(self.config['linkedin']['password'])
            
            # 點擊登入
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            login_button.click()
            
            # 等待登入完成
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "global-nav"))
            )
            
            self.logger.info("LinkedIn 登入成功")
            time.sleep(3)
            
        except Exception as e:
            self.logger.error(f"LinkedIn 登入失敗: {e}")
            raise
    
    def search_company_ceo(self, company_name: str) -> Optional[str]:
        """搜尋公司 CEO 的 LinkedIn 個人頁面"""
        try:
            search_query = f"{company_name} CEO"
            search_url = f"https://www.linkedin.com/search/results/people/?keywords={search_query}"
            
            self.driver.get(search_url)
            time.sleep(5)
            
            # 找到第一個搜尋結果（通常是最相關的）
            search_results = self.driver.find_elements(
                By.XPATH, "//a[contains(@href, '/in/')]"
            )
            
            if search_results:
                ceo_profile_url = search_results[0].get_attribute('href')
                self.logger.info(f"找到 CEO 個人頁面: {ceo_profile_url}")
                return ceo_profile_url
            else:
                self.logger.warning(f"未找到 {company_name} CEO 的個人頁面")
                return None
                
        except Exception as e:
            self.logger.error(f"搜尋 CEO 失敗: {e}")
            return None
    
    def scrape_user_posts(self, profile_url: str, max_posts: int = 10) -> List[Dict]:
        """爬取用戶的貼文"""
        try:
            self.driver.get(profile_url + "/recent-activity/")
            time.sleep(5)
            
            posts = []
            
            # 滾動頁面載入更多貼文
            for _ in range(3):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(3)
            
            # 解析頁面內容
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 找到所有貼文
            post_elements = soup.find_all('div', {'class': 'feed-shared-update-v2'})
            
            for i, post_element in enumerate(post_elements[:max_posts]):
                try:
                    # 提取貼文內容
                    content_element = post_element.find('div', {'class': 'feed-shared-text'})
                    content = content_element.get_text().strip() if content_element else ""
                    
                    # 提取時間戳
                    time_element = post_element.find('span', {'class': 'feed-shared-actor__sub-description'})
                    timestamp = time_element.get_text().strip() if time_element else ""
                    
                    # 提取點讚數和評論數
                    reactions = self.extract_post_metrics(post_element)
                    
                    if content:
                        post_data = {
                            'id': i + 1,
                            'content': content,
                            'timestamp': timestamp,
                            'reactions': reactions,
                            'scraped_at': datetime.now().isoformat()
                        }
                        posts.append(post_data)
                        
                except Exception as e:
                    self.logger.warning(f"解析貼文 {i+1} 時出錯: {e}")
                    continue
            
            self.logger.info(f"成功爬取 {len(posts)} 篇貼文")
            return posts
            
        except Exception as e:
            self.logger.error(f"爬取貼文失敗: {e}")
            return []
    
    def extract_post_metrics(self, post_element) -> Dict:
        """提取貼文的互動數據"""
        metrics = {'likes': 0, 'comments': 0, 'shares': 0}
        
        try:
            # 提取點讚數
            likes_element = post_element.find('span', {'class': 'social-counts-reactions__count'})
            if likes_element:
                likes_text = likes_element.get_text().strip()
                metrics['likes'] = self.parse_count(likes_text)
            
            # 提取評論數
            comments_element = post_element.find('button', {'aria-label': lambda x: x and 'comment' in x.lower()})
            if comments_element:
                comments_text = comments_element.get_text().strip()
                metrics['comments'] = self.parse_count(comments_text)
                
        except Exception as e:
            self.logger.warning(f"提取互動數據時出錯: {e}")
            
        return metrics
    
    def parse_count(self, count_text: str) -> int:
        """解析數量文字（如 1.2K -> 1200）"""
        try:
            count_text = count_text.replace(',', '').strip()
            if 'K' in count_text:
                return int(float(count_text.replace('K', '')) * 1000)
            elif 'M' in count_text:
                return int(float(count_text.replace('M', '')) * 1000000)
            else:
                return int(count_text) if count_text.isdigit() else 0
        except:
            return 0
    
    def close(self):
        """關閉瀏覽器"""
        if self.driver:
            self.driver.quit()
            self.logger.info("瀏覽器已關閉")


class OpenAIAnalyzer:
    """OpenAI 分析器"""
    
    def __init__(self, api_key: str):
        """初始化 OpenAI 客戶端"""
        openai.api_key = api_key
        self.logger = logging.getLogger(__name__)
    
    def summarize_post(self, content: str) -> Dict:
        """使用 OpenAI 分析貼文內容"""
        try:
            prompt = f"""
            請分析以下 LinkedIn 貼文內容，並提供：
            1. 簡潔的摘要（50字以內）
            2. 5個關鍵字
            3. 情感分析（正面/中性/負面）
            4. 主要話題分類

            貼文內容：
            {content}

            請以 JSON 格式回覆：
            {{
                "summary": "摘要內容",
                "keywords": ["關鍵字1", "關鍵字2", "關鍵字3", "關鍵字4", "關鍵字5"],
                "sentiment": "正面/中性/負面",
                "category": "話題分類"
            }}
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "你是一個專業的內容分析師，擅長分析社群媒體貼文。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.3
            )
            
            result = response.choices[0].message.content.strip()
            
            # 嘗試解析 JSON 回應
            try:
                analysis = json.loads(result)
                return analysis
            except json.JSONDecodeError:
                # 如果 JSON 解析失敗，返回基本分析
                return {
                    "summary": result[:50] + "..." if len(result) > 50 else result,
                    "keywords": ["分析", "內容", "LinkedIn", "貼文", "商業"],
                    "sentiment": "中性",
                    "category": "一般"
                }
                
        except Exception as e:
            self.logger.error(f"OpenAI 分析失敗: {e}")
            return {
                "summary": "分析失敗",
                "keywords": ["錯誤"],
                "sentiment": "中性",
                "category": "未知"
            }


class EmailSender:
    """郵件發送器"""
    
    def __init__(self, smtp_config: Dict):
        """初始化郵件發送器"""
        self.smtp_config = smtp_config
        self.logger = logging.getLogger(__name__)
    
    def send_report(self, posts_data: List[Dict], recipient_email: str):
        """發送分析報告郵件"""
        try:
            # 創建郵件內容
            subject = f"LinkedIn 貼文分析報告 - {datetime.now().strftime('%Y-%m-%d')}"
            
            # 生成 HTML 報告
            html_content = self.generate_html_report(posts_data)
            
            # 創建郵件
            msg = MimeMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.smtp_config['username']
            msg['To'] = recipient_email
            
            # 添加 HTML 內容
            html_part = MimeText(html_content, 'html', 'utf-8')
            msg.attach(html_part)
            
            # 發送郵件
            with smtplib.SMTP(self.smtp_config['server'], self.smtp_config['port']) as server:
                server.starttls()
                server.login(self.smtp_config['username'], self.smtp_config['password'])
                server.send_message(msg)
            
            self.logger.info(f"報告已發送至 {recipient_email}")
            
        except Exception as e:
            self.logger.error(f"發送郵件失敗: {e}")
    
    def generate_html_report(self, posts_data: List[Dict]) -> str:
        """生成 HTML 報告"""
        html = f"""
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #0077b5; color: white; padding: 20px; text-align: center; }}
                .post {{ border: 1px solid #ddd; margin: 20px 0; padding: 15px; border-radius: 5px; }}
                .summary {{ background-color: #f8f9fa; padding: 10px; border-radius: 3px; }}
                .keywords {{ color: #0077b5; font-weight: bold; }}
                .sentiment {{ padding: 5px 10px; border-radius: 15px; color: white; }}
                .positive {{ background-color: #28a745; }}
                .negative {{ background-color: #dc3545; }}
                .neutral {{ background-color: #6c757d; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>LinkedIn 貼文分析報告</h1>
                <p>生成時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            
            <h2>總覽</h2>
            <p>共分析了 {len(posts_data)} 篇貼文</p>
        """
        
        for i, post in enumerate(posts_data, 1):
            sentiment_class = post.get('analysis', {}).get('sentiment', '中性').lower()
            if sentiment_class == '正面':
                sentiment_class = 'positive'
            elif sentiment_class == '負面':
                sentiment_class = 'negative'
            else:
                sentiment_class = 'neutral'
            
            html += f"""
            <div class="post">
                <h3>貼文 {i}</h3>
                <p><strong>時間:</strong> {post.get('timestamp', '未知')}</p>
                
                <div class="summary">
                    <h4>摘要</h4>
                    <p>{post.get('analysis', {}).get('summary', '無摘要')}</p>
                </div>
                
                <p><strong>關鍵字:</strong> 
                <span class="keywords">{', '.join(post.get('analysis', {}).get('keywords', []))}</span></p>
                
                <p><strong>情感分析:</strong> 
                <span class="sentiment {sentiment_class}">{post.get('analysis', {}).get('sentiment', '中性')}</span></p>
                
                <p><strong>話題分類:</strong> {post.get('analysis', {}).get('category', '未分類')}</p>
                
                <p><strong>互動數據:</strong> 
                點讚: {post.get('reactions', {}).get('likes', 0)}, 
                評論: {post.get('reactions', {}).get('comments', 0)}</p>
                
                <details>
                    <summary>查看原始內容</summary>
                    <p style="background-color: #f8f9fa; padding: 10px; margin-top: 10px;">
                    {post.get('content', '')[:500]}{'...' if len(post.get('content', '')) > 500 else ''}
                    </p>
                </details>
            </div>
            """
        
        html += """
        </body>
        </html>
        """
        
        return html


class LinkedInAutoScraper:
    """LinkedIn 自動爬蟲主程式"""
    
    def __init__(self, config_file: str = "config.json"):
        """初始化主程式"""
        self.config_file = config_file
        self.logger = logging.getLogger(__name__)
        
        # 初始化組件
        self.scraper = LinkedInScraper(config_file)
        
        config = self.scraper.config
        if config.get('openai', {}).get('api_key'):
            self.analyzer = OpenAIAnalyzer(config['openai']['api_key'])
        else:
            self.analyzer = None
            self.logger.warning("未設置 OpenAI API Key，將跳過內容分析")
        
        if config.get('email'):
            self.email_sender = EmailSender(config['email'])
        else:
            self.email_sender = None
            self.logger.warning("未設置郵件配置，將跳過郵件發送")
    
    def run(self, company_name: str, max_posts: int = 10):
        """執行完整的爬蟲流程"""
        try:
            self.logger.info(f"開始爬取 {company_name} CEO 的 LinkedIn 貼文")
            
            # 1. 設置瀏覽器並登入
            self.scraper.setup_driver()
            self.scraper.login_linkedin()
            
            # 2. 搜尋 CEO 個人頁面
            ceo_profile_url = self.scraper.search_company_ceo(company_name)
            if not ceo_profile_url:
                self.logger.error(f"無法找到 {company_name} CEO 的個人頁面")
                return
            
            # 3. 爬取貼文
            posts = self.scraper.scrape_user_posts(ceo_profile_url, max_posts)
            if not posts:
                self.logger.error("未能爬取到任何貼文")
                return
            
            # 4. 使用 OpenAI 分析內容
            if self.analyzer:
                for post in posts:
                    analysis = self.analyzer.summarize_post(post['content'])
                    post['analysis'] = analysis
                    time.sleep(1)  # 避免 API 限制
            
            # 5. 保存數據
            self.save_data(posts, company_name)
            
            # 6. 發送郵件報告
            if self.email_sender and self.scraper.config.get('email', {}).get('recipient'):
                self.email_sender.send_report(
                    posts, 
                    self.scraper.config['email']['recipient']
                )
            
            self.logger.info("爬蟲任務完成")
            
        except Exception as e:
            self.logger.error(f"爬蟲任務失敗: {e}")
        finally:
            self.scraper.close()
    
    def save_data(self, posts: List[Dict], company_name: str):
        """保存數據到文件"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # 保存為 JSON
            json_filename = f"linkedin_posts_{company_name}_{timestamp}.json"
            with open(json_filename, 'w', encoding='utf-8') as f:
                json.dump(posts, f, ensure_ascii=False, indent=2)
            
            # 保存為 CSV
            csv_filename = f"linkedin_posts_{company_name}_{timestamp}.csv"
            df_data = []
            for post in posts:
                row = {
                    'id': post['id'],
                    'content': post['content'][:100] + '...' if len(post['content']) > 100 else post['content'],
                    'timestamp': post['timestamp'],
                    'likes': post.get('reactions', {}).get('likes', 0),
                    'comments': post.get('reactions', {}).get('comments', 0),
                }
                
                if 'analysis' in post:
                    row.update({
                        'summary': post['analysis'].get('summary', ''),
                        'keywords': ', '.join(post['analysis'].get('keywords', [])),
                        'sentiment': post['analysis'].get('sentiment', ''),
                        'category': post['analysis'].get('category', '')
                    })
                
                df_data.append(row)
            
            df = pd.DataFrame(df_data)
            df.to_csv(csv_filename, index=False, encoding='utf-8-sig')
            
            self.logger.info(f"數據已保存: {json_filename}, {csv_filename}")
            
        except Exception as e:
            self.logger.error(f"保存數據失敗: {e}")


def main():
    """主函數"""
    # 檢查配置文件
    if not os.path.exists('config.json'):
        print("請先創建 config.json 配置文件")
        return
    
    # 獲取用戶輸入
    company_name = input("請輸入公司名稱: ").strip()
    if not company_name:
        print("公司名稱不能為空")
        return
    
    max_posts = input("請輸入要爬取的貼文數量（預設10篇）: ").strip()
    max_posts = int(max_posts) if max_posts.isdigit() else 10
    
    # 執行爬蟲
    scraper = LinkedInAutoScraper()
    scraper.run(company_name, max_posts)


if __name__ == "__main__":
    main()