#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn 自動爬蟲使用示例

這個腳本展示了如何使用 LinkedIn 自動爬蟲系統
"""

from linkedin_auto_scraper import LinkedInAutoScraper
import json
import os

def setup_config_example():
    """創建配置文件示例"""
    config_example = {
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
    
    if not os.path.exists('config.json'):
        with open('config_example.json', 'w', encoding='utf-8') as f:
            json.dump(config_example, f, indent=2, ensure_ascii=False)
        print("已創建 config_example.json，請複製為 config.json 並填入真實配置")
        return False
    return True

def example_single_company():
    """示例：爬取單一公司 CEO 的貼文"""
    print("=== 示例 1: 爬取單一公司 CEO 貼文 ===")
    
    if not setup_config_example():
        return
    
    # 初始化爬蟲
    scraper = LinkedInAutoScraper()
    
    # 爬取 Tesla CEO 的貼文
    company_name = "Tesla"
    max_posts = 5
    
    print(f"開始爬取 {company_name} CEO 的 {max_posts} 篇貼文...")
    scraper.run(company_name, max_posts)

def example_multiple_companies():
    """示例：批量爬取多個公司 CEO 的貼文"""
    print("=== 示例 2: 批量爬取多個公司 CEO 貼文 ===")
    
    if not setup_config_example():
        return
    
    # 要爬取的公司列表
    companies = ["Tesla", "Apple", "Microsoft", "Google", "Amazon"]
    
    scraper = LinkedInAutoScraper()
    
    for company in companies:
        print(f"\n正在處理 {company}...")
        try:
            scraper.run(company, max_posts=3)
            print(f"{company} 處理完成")
        except Exception as e:
            print(f"{company} 處理失敗: {e}")
        
        # 在處理下一個公司前等待一段時間
        import time
        time.sleep(30)  # 等待30秒避免被限制

def example_custom_analysis():
    """示例：自定義分析功能"""
    print("=== 示例 3: 自定義分析功能 ===")
    
    from linkedin_auto_scraper import OpenAIAnalyzer
    
    # 假設你有 OpenAI API Key
    api_key = "your_openai_api_key"
    analyzer = OpenAIAnalyzer(api_key)
    
    # 示例貼文內容
    sample_post = """
    很高興宣布我們公司在人工智能領域取得了重大突破！
    我們的新產品將徹底改變客戶體驗，提升效率50%。
    感謝團隊的辛勤工作，讓我們一起迎接未來！
    #AI #創新 #團隊合作
    """
    
    # 分析貼文
    analysis = analyzer.summarize_post(sample_post)
    
    print("分析結果:")
    print(f"摘要: {analysis['summary']}")
    print(f"關鍵字: {', '.join(analysis['keywords'])}")
    print(f"情感: {analysis['sentiment']}")
    print(f"分類: {analysis['category']}")

def main():
    """主函數"""
    print("LinkedIn 自動爬蟲系統 - 使用示例")
    print("=" * 50)
    
    while True:
        print("\n請選擇示例:")
        print("1. 爬取單一公司 CEO 貼文")
        print("2. 批量爬取多個公司 CEO 貼文") 
        print("3. 自定義分析功能示例")
        print("4. 退出")
        
        choice = input("\n請輸入選項 (1-4): ").strip()
        
        if choice == "1":
            example_single_company()
        elif choice == "2":
            example_multiple_companies()
        elif choice == "3":
            example_custom_analysis()
        elif choice == "4":
            print("再見！")
            break
        else:
            print("無效選項，請重新選擇")

if __name__ == "__main__":
    main()