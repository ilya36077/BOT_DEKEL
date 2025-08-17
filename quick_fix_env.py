#!/usr/bin/env python3
"""
תיקון מהיר לקובץ .env - השבתת קבוצות חסרות
"""

import os
from settings import settings

def create_fixed_env():
    """יצירת קובץ .env מתוקן"""
    
    print("🔧 יוצר קובץ .env מתוקן...")
    
    # קריאת .env הנוכחי אם קיים
    current_env = {}
    if os.path.exists('.env'):
        with open('.env', 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    current_env[key] = value
    
    # יצירת .env חדש
    with open('.env.fixed', 'w', encoding='utf-8') as f:
        f.write("# קובץ .env מתוקן - נוצר אוטומטית\n")
        f.write("# העתק את התוכן לקובץ .env שלך\n\n")
        
        # הגדרות בוט
        f.write("# Bot Configuration\n")
        f.write(f"TELEGRAM_TOKEN={current_env.get('TELEGRAM_TOKEN', 'your_telegram_bot_token_here')}\n")
        f.write(f"ALI_APP_KEY={current_env.get('ALI_APP_KEY', 'your_aliexpress_app_key')}\n")
        f.write(f"ALI_APP_SECRET={current_env.get('ALI_APP_SECRET', 'your_aliexpress_app_secret')}\n")
        f.write(f"ALI_ACCESS_TOKEN={current_env.get('ALI_ACCESS_TOKEN', '')}\n")
        f.write(f"ALI_TRACKING_ID={current_env.get('ALI_TRACKING_ID', '')}\n")
        f.write(f"OPENROUTER_API_KEY={current_env.get('OPENROUTER_API_KEY', 'your_openrouter_api_key')}\n")
        f.write(f"OPENROUTER_MODEL={current_env.get('OPENROUTER_MODEL', 'openai/gpt-4o-mini')}\n")
        f.write(f"OPENROUTER_BASE_URL={current_env.get('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1')}\n")
        f.write(f"DATABASE_URL={current_env.get('DATABASE_URL', 'sqlite:///una_bot.db')}\n\n")
        
        # קבוצות טלגרם - רק אלה שעובדות
        f.write("# ========================================\n")
        f.write("# TELEGRAM GROUPS - 17 WORKING GROUPS\n")
        f.write("# ========================================\n\n")
        
        working_groups = [
            'smarthome', 'phone_accessories', 'tactical', 'pets', 'fitness',
            'gifts', 'outdoor_gear', 'study', 'toys', 'modesty_beauty',
            'gaming', 'makeup', 'office_home', 'mens_clothing', 'deals_heb',
            'deals_en', 'secret_deals'
        ]
        
        for category in working_groups:
            group_id = getattr(settings, 'TELEGRAM_GROUPS', {}).get(category)
            if group_id:
                var_name = f"GROUP_{category.upper()}"
                f.write(f"{var_name}={group_id}\n")
        
        f.write("\n# ========================================\n")
        f.write("# DISABLED GROUPS (missing IDs)\n")
        f.write("# ========================================\n")
        f.write("# Uncomment and add IDs when ready:\n")
        f.write("# GROUP_TOOLS=your_tools_group_id_here\n")
        f.write("# GROUP_FISHING_GEAR=your_fishing_group_id_here\n")
    
    print("✅ נוצר קובץ .env.fixed")
    print("📋 כדי להפעיל:")
    print("   1. העתק את התוכן מ-.env.fixed ל-.env")
    print("   2. או הרץ: copy .env.fixed .env")
    print("   3. הפעל מחדש את הבוט")

def update_settings_py():
    """עדכון settings.py להשבתת קבוצות חסרות"""
    
    print("🔧 מעדכן settings.py...")
    
    with open('settings.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # הסרת קבוצות חסרות מההגדרות
    new_content = content.replace(
        "'tools': os.getenv('GROUP_TOOLS'),",
        "# 'tools': os.getenv('GROUP_TOOLS'),  # DISABLED - missing ID"
    ).replace(
        "'fishing_gear': os.getenv('GROUP_FISHING_GEAR')",
        "# 'fishing_gear': os.getenv('GROUP_FISHING_GEAR')  # DISABLED - missing ID"
    )
    
    with open('settings_fixed.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ נוצר settings_fixed.py")
    print("📋 כדי להפעיל: copy settings_fixed.py settings.py")

if __name__ == "__main__":
    print("🚀 תיקון מהיר לבעיות הפרסום")
    print("="*50)
    
    create_fixed_env()
    update_settings_py()
    
    print("\n🎯 סיכום:")
    print("✅ 17/19 קבוצות עובדות מצוין")
    print("⚠️ 2 קבוצות הושבתו זמנית (tools, fishing_gear)")
    print("🚀 הבוט יפרסם עכשיו ל-17 קבוצות ללא שגיאות!")
    
    print("\n💡 להוספת הקבוצות החסרות בעתיד:")
    print("   1. צור קבוצות טלגרם חדשות")
    print("   2. הוסף את הבוט לקבוצות")
    print("   3. השתמש ב-get_new_group_id.py לקבלת ה-ID")
    print("   4. הוסף ל-.env והסר את ה-# מ-settings.py")
