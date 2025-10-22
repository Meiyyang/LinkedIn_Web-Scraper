#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn 爬蟲快速啟動腳本

這個腳本提供了最簡單的方式來使用 LinkedIn 爬蟲
"""

import os
import json
import sys

def check_requirements():
    """檢查必要的文件和配置"""
    missing_items = []
    
    # 檢查 ChromeDriver
    if not os.path.exists('chromedriver.exe'):
        missing_items.append("chromedriver.exe")
    
    # 檢查配置文件
    if not os.path.exists('config.json'):
        missing_items.append("config.json")
    else:
        # 檢查配置內容
        try:
            with open('config.json', 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            if not config.get('linkedin', {}).get('username') or 'example.com' in config.get('linkedin', {}).get('username', ''):
                missing_items.append("LinkedIn 登入配置")
            
            if not config.get('openai', {}).get('api_key') or 'your_openai' in config.get('openai', {}).get('api_key', ''):
                print("⚠️  警告: 未配置 OpenAI API Key，將跳過內容分析功能")
            
            if not config.get('email', {}).get('username') or 'example.com' in config.get('email', {}).get('username', ''):
                print("⚠️  警告: 未配置郵件設定，將跳過郵件發送功能")
                
        except Exception as e:
            missing_items.append(f"config.json 格式錯誤: {e}")
    
    return missing_items

def create_config_template():
    """創建配置文件模板"""
    config_template = {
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
    
    with open('config.json', 'w', encoding='utf-8') as f:
        json.dump(config_template, f, indent=2, ensure_ascii=False)
    
    print("✅ 已創建 config.json 模板文件")

def install_requirements():
    """安裝必要的 Python 包"""
    print("正在安裝必要的 Python 包...")
    os.system("pip install -r requirements.txt")
    print("✅ Python 包安裝完成")

def download_chromedriver_guide():
    """顯示 ChromeDriver 下載指南"""
    print("""
📥 ChromeDriver 下載指南:

1. 查看你的 Chrome 瀏覽器版本:
   - 打開 Chrome
   - 點擊右上角三個點 → 說明 → 關於 Google Chrome
   - 記下版本號

2. 下載對應版本的 ChromeDriver:
   - 前往: https://chromedriver.chromium.org/
   - 選擇與你的 Chrome 版本相符的 ChromeDriver
   - 下載後解壓到當前目錄，確保文件名為 chromedriver.exe

3. 或者使用自動下載 (需要網路連接):
   - 運行: pip install webdriver-manager
   - 程式會自動下載合適的 ChromeDriver
""")

def main():
    """主函數"""
    print("🚀 LinkedIn 自動爬蟲 - 快速啟動")
    print("=" * 50)
    
    # 檢查必要條件
    missing_items = check_requirements()
    
    if missing_items:
        print("❌ 發現以下缺失項目:")
        for item in missing_items:
            print(f"   - {item}")
        
        print("\n🔧 正在進行自動設置...")
        
        # 自動修復
        if "config.json" in missing_items:
            create_config_template()
            print("   請編輯 config.json 文件，填入你的真實配置信息")
        
        if "chromedriver.exe" in missing_items:
            download_chromedriver_guide()
        
        # 安裝依賴
        if os.path.exists('requirements.txt'):
            install_requirements()
        
        print("\n⚠️  請完成上述設置後重新運行此腳本")
        return
    
    print("✅ 所有必要條件已滿足")
    
    # 獲取用戶輸入
    print("\n📝 請輸入爬取參數:")
    
    company_name = input("公司名稱 (例如: Tesla, Apple, Microsoft): ").strip()
    if not company_name:
        print("❌ 公司名稱不能為空")
        return
    
    max_posts_input = input("要爬取的貼文數量 (預設 10): ").strip()
    max_posts = int(max_posts_input) if max_posts_input.isdigit() else 10
    
    # 確認設置
    print(f"\n📋 爬取設置:")
    print(f"   公司: {company_name}")
    print(f"   貼文數量: {max_posts}")
    
    confirm = input("\n是否開始爬取? (y/N): ").strip().lower()
    if confirm != 'y':
        print("❌ 已取消")
        return
    
    # 開始爬取
    print(f"\n🔍 開始爬取 {company_name} CEO 的 LinkedIn 貼文...")
    
    try:
        from linkedin_auto_scraper import LinkedInAutoScraper
        
        scraper = LinkedInAutoScraper()
        scraper.run(company_name, max_posts)
        
        print("\n🎉 爬取任務完成!")
        print("📁 請查看生成的文件:")
        print("   - JSON 格式: linkedin_posts_*.json")
        print("   - CSV 格式: linkedin_posts_*.csv") 
        print("   - 日誌文件: linkedin_scraper.log")
        
    except ImportError as e:
        print(f"❌ 缺少必要的 Python 包: {e}")
        print("請運行: pip install -r requirements.txt")
    except Exception as e:
        print(f"❌ 爬取過程中發生錯誤: {e}")
        print("請查看 linkedin_scraper.log 文件獲取詳細錯誤信息")

if __name__ == "__main__":
    main()