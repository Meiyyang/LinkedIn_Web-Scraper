#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn 貼文爬蟲 + OpenAI 摘要 + 郵件發送
自動爬取特定用戶的 LinkedIn 貼文，使用 OpenAI 進行摘要和關鍵字生成，並發送至郵箱
"""

import os
import json
import time
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import openai


class LinkedInScraper:
    """LinkedIn 爬蟲類"""
    
    def __init__(self, config_file='config.json'):
        """初始化爬蟲"""
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        self.linkedin_email = self.config['linkedin']['email']
        self.linkedin_password = self.config['linkedin']['password']
        self.target_profile_url = self.config['linkedin']['target_profile_url']
        
        # 設置 OpenAI API
        openai.api_key = self.config['openai']['api_key']
        
        self.driver = None
        self.posts_data = []
    
    def init_driver(self):
        """初始化 Chrome WebDriver"""
        print("正在初始化 Chrome 瀏覽器...")
        options = webdriver.ChromeOptions()
        
        # 可選：無頭模式（後台運行）
        # options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # 根據操作系統選擇 driver
        if os.path.exists('chromedriver.exe'):
            self.driver = webdriver.Chrome('chromedriver.exe', options=options)
        else:
            self.driver = webdriver.Chrome(options=options)
        
        self.driver.maximize_window()
    
    def login(self):
        """登入 LinkedIn"""
        print("正在登入 LinkedIn...")
        self.driver.get('https://www.linkedin.com/login')
        time.sleep(2)
        
        try:
            # 輸入帳號
            email_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, 'username'))
            )
            email_field.send_keys(self.linkedin_email)
            
            # 輸入密碼
            password_field = self.driver.find_element(By.ID, 'password')
            password_field.send_keys(self.linkedin_password)
            
            # 點擊登入按鈕
            login_button = self.driver.find_element(By.XPATH, '//button[@type="submit"]')
            login_button.click()
            
            time.sleep(5)
            print("登入成功！")
            
        except Exception as e:
            print(f"登入失敗: {e}")
            raise
    
    def scrape_user_posts(self, max_posts=10):
        """爬取特定用戶的貼文"""
        print(f"正在訪問目標用戶主頁: {self.target_profile_url}")
        
        # 訪問用戶的最近活動頁面
        if '/posts/' not in self.target_profile_url:
            activity_url = self.target_profile_url.rstrip('/') + '/recent-activity/all/'
        else:
            activity_url = self.target_profile_url
        
        self.driver.get(activity_url)
        time.sleep(3)
        
        # 滾動頁面以載入更多貼文
        print(f"正在載入貼文（目標：{max_posts} 篇）...")
        scroll_pause_time = 2
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        
        for i in range(5):  # 滾動次數
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(scroll_pause_time)
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height
        
        # 回到頁面頂部
        self.driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.CONTROL + Keys.HOME)
        time.sleep(2)
        
        # 點擊所有「查看更多」按鈕以展開完整內容
        try:
            see_more_buttons = self.driver.find_elements(By.CLASS_NAME, 'feed-shared-inline-show-more-text__see-more-less-toggle')
            for button in see_more_buttons[:max_posts]:
                try:
                    self.driver.execute_script("arguments[0].click();", button)
                    time.sleep(0.5)
                except:
                    pass
        except:
            pass
        
        # 解析頁面
        soup = BeautifulSoup(self.driver.page_source, 'html.parser')
        posts = soup.find_all('div', {'class': 'feed-shared-update-v2'})
        
        print(f"找到 {len(posts)} 篇貼文")
        
        # 提取貼文內容
        for idx, post in enumerate(posts[:max_posts]):
            try:
                # 提取作者資訊
                author_name = ""
                author_title = ""
                try:
                    author_meta = post.find('div', {'class': 'feed-shared-actor__meta'})
                    if author_meta:
                        author_name = author_meta.find('span', {'dir': 'ltr'}).get_text().strip()
                        author_title_elem = post.find('span', {'class': 'feed-shared-actor__description'})
                        if author_title_elem:
                            author_title = author_title_elem.get_text().strip()
                except:
                    pass
                
                # 提取貼文內容
                content = ""
                try:
                    content_div = post.find('div', {'class': 'feed-shared-text__text-view'})
                    if content_div:
                        content = content_div.get_text().strip()
                except:
                    pass
                
                # 提取時間（如果有）
                post_time = ""
                try:
                    time_elem = post.find('span', {'class': 'feed-shared-actor__sub-description'})
                    if time_elem:
                        post_time = time_elem.get_text().strip()
                except:
                    pass
                
                if content:  # 只保存有內容的貼文
                    post_data = {
                        'index': idx + 1,
                        'author': author_name,
                        'title': author_title,
                        'time': post_time,
                        'content': content,
                        'scraped_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                    self.posts_data.append(post_data)
                    print(f"已提取第 {idx + 1} 篇貼文")
            
            except Exception as e:
                print(f"提取第 {idx + 1} 篇貼文時出錯: {e}")
                continue
        
        print(f"成功提取 {len(self.posts_data)} 篇貼文")
        return self.posts_data
    
    def summarize_with_openai(self, post_content):
        """使用 OpenAI API 進行摘要和關鍵字生成"""
        try:
            prompt = f"""請分析以下 LinkedIn 貼文內容，並提供：
1. 簡短摘要（2-3句話）
2. 5-8個關鍵字標籤

貼文內容：
{post_content}

請以以下 JSON 格式回覆：
{{
    "summary": "摘要內容",
    "keywords": ["關鍵字1", "關鍵字2", ...]
}}
"""
            
            response = openai.ChatCompletion.create(
                model=self.config['openai'].get('model', 'gpt-3.5-turbo'),
                messages=[
                    {"role": "system", "content": "你是一個專業的內容分析助手，擅長摘要和關鍵字提取。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # 嘗試解析 JSON 回應
            try:
                result = json.loads(result_text)
                return result.get('summary', ''), result.get('keywords', [])
            except:
                # 如果無法解析 JSON，返回原始文本
                return result_text, []
        
        except Exception as e:
            print(f"OpenAI API 調用失敗: {e}")
            return f"摘要生成失敗: {e}", []
    
    def process_posts_with_ai(self):
        """處理所有貼文，添加 AI 摘要和關鍵字"""
        print("\n正在使用 OpenAI 分析貼文...")
        
        for post in self.posts_data:
            print(f"正在分析第 {post['index']} 篇貼文...")
            summary, keywords = self.summarize_with_openai(post['content'])
            post['summary'] = summary
            post['keywords'] = keywords
            time.sleep(1)  # 避免 API 限流
        
        print("所有貼文分析完成！")
    
    def send_email(self):
        """發送郵件"""
        print("\n正在準備郵件...")
        
        email_config = self.config['email']
        
        # 創建郵件內容
        subject = f"LinkedIn 貼文摘要 - {datetime.now().strftime('%Y-%m-%d')}"
        
        html_content = self._generate_email_html()
        
        # 創建郵件
        msg = MIMEMultipart('alternative')
        msg['From'] = email_config['sender_email']
        msg['To'] = email_config['recipient_email']
        msg['Subject'] = subject
        
        msg.attach(MIMEText(html_content, 'html', 'utf-8'))
        
        # 發送郵件
        try:
            print(f"正在發送郵件至 {email_config['recipient_email']}...")
            
            if email_config['smtp_server'] == 'smtp.gmail.com':
                # Gmail
                server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
                server.starttls()
            else:
                # 其他郵件服務
                server = smtplib.SMTP_SSL(email_config['smtp_server'], email_config['smtp_port'])
            
            server.login(email_config['sender_email'], email_config['sender_password'])
            server.send_message(msg)
            server.quit()
            
            print("郵件發送成功！")
            
        except Exception as e:
            print(f"郵件發送失敗: {e}")
            raise
    
    def _generate_email_html(self):
        """生成郵件 HTML 內容"""
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .header {{ background-color: #0077B5; color: white; padding: 20px; text-align: center; }}
                .post {{ margin: 20px; padding: 20px; border: 1px solid #ddd; border-radius: 8px; background-color: #f9f9f9; }}
                .post-header {{ font-size: 16px; font-weight: bold; color: #0077B5; margin-bottom: 10px; }}
                .post-meta {{ color: #666; font-size: 14px; margin-bottom: 10px; }}
                .summary {{ background-color: #e7f3ff; padding: 15px; border-left: 4px solid #0077B5; margin: 10px 0; }}
                .keywords {{ margin: 10px 0; }}
                .keyword {{ display: inline-block; background-color: #0077B5; color: white; padding: 5px 10px; margin: 3px; border-radius: 15px; font-size: 12px; }}
                .content {{ margin-top: 15px; padding: 15px; background-color: white; border-radius: 5px; }}
                .footer {{ text-align: center; padding: 20px; color: #666; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>LinkedIn 貼文自動摘要報告</h1>
                <p>生成時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
        """
        
        for post in self.posts_data:
            keywords_html = ''.join([f'<span class="keyword">{kw}</span>' for kw in post.get('keywords', [])])
            
            html += f"""
            <div class="post">
                <div class="post-header">貼文 #{post['index']}</div>
                <div class="post-meta">
                    <strong>作者:</strong> {post['author']}<br>
                    <strong>職位:</strong> {post['title']}<br>
                    <strong>時間:</strong> {post['time']}
                </div>
                
                <div class="summary">
                    <strong>🤖 AI 摘要:</strong><br>
                    {post.get('summary', '無摘要')}
                </div>
                
                <div class="keywords">
                    <strong>🏷️ 關鍵字:</strong><br>
                    {keywords_html if keywords_html else '無關鍵字'}
                </div>
                
                <div class="content">
                    <strong>📄 原始內容:</strong><br>
                    {post['content'][:500]}{'...' if len(post['content']) > 500 else ''}
                </div>
            </div>
            """
        
        html += """
            <div class="footer">
                <p>此郵件由 LinkedIn 自動爬蟲系統生成</p>
                <p>Powered by OpenAI GPT</p>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def save_to_json(self, filename=None):
        """將結果保存為 JSON 文件"""
        if filename is None:
            filename = f"linkedin_posts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.posts_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n數據已保存至: {filename}")
    
    def close(self):
        """關閉瀏覽器"""
        if self.driver:
            self.driver.quit()
            print("瀏覽器已關閉")
    
    def run(self):
        """執行完整流程"""
        try:
            # 1. 初始化瀏覽器並登入
            self.init_driver()
            self.login()
            
            # 2. 爬取貼文
            max_posts = self.config.get('max_posts', 10)
            self.scrape_user_posts(max_posts=max_posts)
            
            # 3. 使用 OpenAI 分析貼文
            if self.config['openai']['enabled']:
                self.process_posts_with_ai()
            
            # 4. 保存結果
            self.save_to_json()
            
            # 5. 發送郵件
            if self.config['email']['enabled']:
                self.send_email()
            
            print("\n✅ 所有任務完成！")
            
        except Exception as e:
            print(f"\n❌ 執行過程中發生錯誤: {e}")
            raise
        
        finally:
            self.close()


def main():
    """主函數"""
    print("="*60)
    print("LinkedIn 貼文爬蟲 + AI 摘要 + 郵件發送系統")
    print("="*60)
    
    scraper = LinkedInScraper('config.json')
    scraper.run()


if __name__ == "__main__":
    main()
