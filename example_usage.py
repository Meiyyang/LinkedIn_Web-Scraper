#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用範例：展示如何使用 LinkedIn 爬蟲系統
"""

from linkedin_scraper_with_ai import LinkedInScraper
import json

# ============================================
# 範例 1: 基本使用（使用 config.json）
# ============================================
def example_1_basic():
    """最簡單的使用方式"""
    print("\n=== 範例 1: 基本使用 ===")
    
    scraper = LinkedInScraper('config.json')
    scraper.run()


# ============================================
# 範例 2: 只爬取數據，不使用 AI 和郵件
# ============================================
def example_2_scrape_only():
    """只爬取並保存數據"""
    print("\n=== 範例 2: 只爬取數據 ===")
    
    # 創建一個臨時配置
    temp_config = {
        "linkedin": {
            "email": "your_email@example.com",
            "password": "your_password",
            "target_profile_url": "https://www.linkedin.com/in/target-user/"
        },
        "openai": {
            "enabled": False,  # 關閉 AI
            "api_key": ""
        },
        "email": {
            "enabled": False  # 關閉郵件
        },
        "max_posts": 5
    }
    
    # 保存臨時配置
    with open('temp_config.json', 'w') as f:
        json.dump(temp_config, f, indent=2)
    
    # 使用臨時配置
    scraper = LinkedInScraper('temp_config.json')
    
    try:
        scraper.init_driver()
        scraper.login()
        posts = scraper.scrape_user_posts(max_posts=5)
        
        print(f"\n成功爬取 {len(posts)} 篇貼文")
        
        # 手動處理數據
        for post in posts:
            print(f"\n貼文 #{post['index']}")
            print(f"作者: {post['author']}")
            print(f"內容: {post['content'][:100]}...")
        
        scraper.save_to_json()
        
    finally:
        scraper.close()


# ============================================
# 範例 3: 自定義處理邏輯
# ============================================
def example_3_custom_processing():
    """展示如何自定義處理爬取的數據"""
    print("\n=== 範例 3: 自定義處理 ===")
    
    scraper = LinkedInScraper('config.json')
    
    try:
        scraper.init_driver()
        scraper.login()
        
        # 爬取貼文
        posts = scraper.scrape_user_posts(max_posts=5)
        
        # 自定義處理：過濾包含特定關鍵字的貼文
        keywords = ['AI', '人工智能', 'ChatGPT', 'OpenAI']
        filtered_posts = []
        
        for post in posts:
            content = post['content'].lower()
            if any(kw.lower() in content for kw in keywords):
                filtered_posts.append(post)
        
        print(f"\n找到 {len(filtered_posts)} 篇包含目標關鍵字的貼文")
        
        # 只對過濾後的貼文使用 AI
        scraper.posts_data = filtered_posts
        if scraper.config['openai']['enabled']:
            scraper.process_posts_with_ai()
        
        # 保存結果
        scraper.save_to_json('filtered_posts.json')
        
        # 可選：發送郵件
        if scraper.config['email']['enabled']:
            scraper.send_email()
    
    finally:
        scraper.close()


# ============================================
# 範例 4: 批量處理多個用戶
# ============================================
def example_4_multiple_users():
    """爬取多個用戶的貼文"""
    print("\n=== 範例 4: 批量處理多個用戶 ===")
    
    # 目標用戶列表
    target_users = [
        "https://www.linkedin.com/in/user1/",
        "https://www.linkedin.com/in/user2/",
        "https://www.linkedin.com/in/user3/"
    ]
    
    all_posts = []
    
    scraper = LinkedInScraper('config.json')
    
    try:
        scraper.init_driver()
        scraper.login()
        
        for idx, user_url in enumerate(target_users, 1):
            print(f"\n處理用戶 {idx}/{len(target_users)}: {user_url}")
            
            # 更新目標 URL
            scraper.target_profile_url = user_url
            
            # 爬取該用戶的貼文
            scraper.posts_data = []  # 清空之前的數據
            posts = scraper.scrape_user_posts(max_posts=3)
            
            # 添加用戶信息
            for post in posts:
                post['source_profile'] = user_url
            
            all_posts.extend(posts)
        
        print(f"\n總共爬取 {len(all_posts)} 篇貼文")
        
        # 使用 AI 處理所有貼文
        scraper.posts_data = all_posts
        if scraper.config['openai']['enabled']:
            scraper.process_posts_with_ai()
        
        # 保存所有數據
        scraper.save_to_json('all_users_posts.json')
        
        # 發送彙總郵件
        if scraper.config['email']['enabled']:
            scraper.send_email()
    
    finally:
        scraper.close()


# ============================================
# 範例 5: 錯誤處理和重試機制
# ============================================
def example_5_error_handling():
    """展示如何添加錯誤處理"""
    print("\n=== 範例 5: 錯誤處理 ===")
    
    import time
    
    max_retries = 3
    retry_delay = 5
    
    for attempt in range(max_retries):
        try:
            print(f"\n嘗試 {attempt + 1}/{max_retries}")
            
            scraper = LinkedInScraper('config.json')
            scraper.run()
            
            print("\n✅ 執行成功！")
            break
        
        except Exception as e:
            print(f"\n❌ 執行失敗: {e}")
            
            if attempt < max_retries - 1:
                print(f"等待 {retry_delay} 秒後重試...")
                time.sleep(retry_delay)
            else:
                print("\n已達最大重試次數，放棄執行")
                raise


# ============================================
# 範例 6: 只使用 OpenAI 分析已有數據
# ============================================
def example_6_analyze_existing_data():
    """對已經爬取的數據進行 AI 分析"""
    print("\n=== 範例 6: 分析現有數據 ===")
    
    # 讀取之前保存的 JSON 文件
    with open('linkedin_posts_20251022_143025.json', 'r', encoding='utf-8') as f:
        existing_posts = json.load(f)
    
    scraper = LinkedInScraper('config.json')
    scraper.posts_data = existing_posts
    
    # 只運行 AI 分析
    if scraper.config['openai']['enabled']:
        scraper.process_posts_with_ai()
        
        # 保存更新後的數據
        scraper.save_to_json('posts_with_ai_analysis.json')
        
        # 發送郵件
        if scraper.config['email']['enabled']:
            scraper.send_email()


# ============================================
# 主程式
# ============================================
def main():
    """運行示例"""
    print("LinkedIn 爬蟲使用範例")
    print("=" * 60)
    
    examples = {
        '1': ('基本使用', example_1_basic),
        '2': ('只爬取數據', example_2_scrape_only),
        '3': ('自定義處理', example_3_custom_processing),
        '4': ('批量處理多個用戶', example_4_multiple_users),
        '5': ('錯誤處理', example_5_error_handling),
        '6': ('分析現有數據', example_6_analyze_existing_data),
    }
    
    print("\n請選擇要運行的範例:")
    for key, (name, _) in examples.items():
        print(f"  {key}. {name}")
    print("  0. 退出")
    
    choice = input("\n請輸入選項 (0-6): ").strip()
    
    if choice == '0':
        print("再見！")
        return
    
    if choice in examples:
        name, func = examples[choice]
        print(f"\n運行範例: {name}")
        print("-" * 60)
        func()
    else:
        print("無效的選項！")


if __name__ == "__main__":
    # 可以直接運行某個範例，或者使用互動式選單
    
    # 方式 1: 直接運行
    # example_1_basic()
    
    # 方式 2: 互動式選單
    main()
