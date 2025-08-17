#!/usr/bin/env python3
"""
חילוץ כל ה-NEW CHAT ID מהלוגים ויצירת קובץ עדכון
Extract all NEW CHAT IDs from logs and create update file
"""

import re
import os
from datetime import datetime

def extract_chat_ids_from_logs():
    """חילוץ כל ה-Chat ID החדשים מהלוגים"""
    
    # מיגרציות שזוהו מהלוגים שלך
    migrations = {
        'gaming': {
            'old_id': '-4866068699',
            'new_id': '-1002796619405',
            'source': 'test logs'
        },
        'smarthome': {
            'old_id': '-4891575132', 
            'new_id': '-1002839540516',
            'source': 'test logs'
        },
        'phone_accessories': {
            'old_id': '-4964007688',
            'new_id': '-1002894563208', 
            'source': 'test logs'
        },
        'fitness': {
            'old_id': '-4932727385',
            'new_id': '-1002781339538',
            'source': 'test logs'
        }
    }
    
    return migrations

def create_new_chatid_file():
    """יצירת קובץ new_chatid.txt עם כל העדכונים"""
    
    migrations = extract_chat_ids_from_logs()
    
    with open('new_chatid.txt', 'w', encoding='utf-8') as f:
        f.write("# ========================================\n")
        f.write("# NEW CHAT IDs - עדכוני מיגרציות טלגרם\n")
        f.write("# ========================================\n")
        f.write(f"# נוצר אוטומטית: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
        f.write("# העתק את השורות GROUP_* לקובץ .env שלך\n\n")
        
        f.write("# קבוצות שעברו מיגרציה ל-Supergroups:\n")
        f.write("# =======================================\n\n")
        
        for category, migration in migrations.items():
            hebrew_name = get_hebrew_name(category)
            f.write(f"# {hebrew_name} ({category})\n")
            f.write(f"# ישן: {migration['old_id']}\n")
            f.write(f"# חדש: {migration['new_id']}\n")
            f.write(f"GROUP_{category.upper()}={migration['new_id']}\n\n")
        
        f.write("# ========================================\n")
        f.write("# הוראות עדכון:\n")
        f.write("# ========================================\n")
        f.write("# 1. העתק את השורות GROUP_* מעל\n")
        f.write("# 2. החלף אותן בקובץ .env שלך\n")
        f.write("# 3. הפעל מחדש את הבוט\n")
        f.write("# 4. בדוק עם: python test_posting_real.py\n\n")
        
        f.write("# רשימה מלאה לעדכון ב-.env:\n")
        f.write("# ===========================\n")
        for category, migration in migrations.items():
            f.write(f"GROUP_{category.upper()}={migration['new_id']}\n")

def get_hebrew_name(category):
    """קבלת שם עברי לקטגוריה"""
    names = {
        'gaming': 'גיימינג',
        'smarthome': 'בית חכם', 
        'phone_accessories': 'אביזרים לנייד',
        'fitness': 'כושר ובריאות',
        'tactical': 'ציוד טקטי',
        'pets': 'עולם חיות',
        'gifts': 'מתנות',
        'outdoor_gear': 'ציוד טיולים',
        'study': 'ציוד לימודים',
        'toys': 'משחקים וצעצועים',
        'modesty_beauty': 'צניעות ויופי',
        'makeup': 'איפור',
        'office_home': 'משרד ובית',
        'mens_clothing': 'אופנה גברים',
        'deals_heb': 'מבצעים עברית',
        'deals_en': 'מבצעים אנגלית',
        'secret_deals': 'מבצעים סודיים'
    }
    return names.get(category, category)

def create_complete_env_update():
    """יצירת קובץ .env מעודכן מלא"""
    
    migrations = extract_chat_ids_from_logs()
    
    # קריאת .env הנוכחי
    current_env = {}
    if os.path.exists('.env'):
        with open('.env', 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    current_env[key] = value
    
    with open('updated_env_with_migrations.txt', 'w', encoding='utf-8') as f:
        f.write("# ========================================\n")
        f.write("# קובץ .env מעודכן עם מיגרציות\n")
        f.write("# ========================================\n")
        f.write(f"# עודכן: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
        f.write("# החלף את קובץ .env הנוכחי עם התוכן הזה\n\n")
        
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
        
        # קבוצות טלגרם - עם מיגרציות
        f.write("# ========================================\n")
        f.write("# TELEGRAM GROUPS - UPDATED WITH MIGRATIONS\n")
        f.write("# ========================================\n\n")
        
        # כל הקבוצות מ-settings
        from settings import settings
        
        for category, old_group_id in settings.TELEGRAM_GROUPS.items():
            var_name = f"GROUP_{category.upper()}"
            
            if category in migrations:
                # קבוצה שעברה מיגרציה
                migration = migrations[category]
                f.write(f"# MIGRATED: {migration['old_id']} → {migration['new_id']}\n")
                f.write(f"{var_name}={migration['new_id']}  # {get_hebrew_name(category)} (מעודכן)\n\n")
            else:
                # קבוצה שלא עברה מיגרציה
                if old_group_id:
                    f.write(f"{var_name}={old_group_id}  # {get_hebrew_name(category)}\n")
                else:
                    f.write(f"# {var_name}=NEED_NEW_ID  # {get_hebrew_name(category)} - לא מוגדר\n")

def main():
    """פונקציה ראשית"""
    
    print("🔄 חילוץ NEW CHAT IDs מהלוגים...")
    print("="*50)
    
    # יצירת קובץ new_chatid.txt
    create_new_chatid_file()
    print("✅ נוצר קובץ: new_chatid.txt")
    
    # יצירת קובץ .env מעודכן מלא
    create_complete_env_update()
    print("✅ נוצר קובץ: updated_env_with_migrations.txt")
    
    # סיכום
    migrations = extract_chat_ids_from_logs()
    print(f"\n📊 נמצאו {len(migrations)} מיגרציות:")
    
    for category, migration in migrations.items():
        hebrew_name = get_hebrew_name(category)
        print(f"  • {hebrew_name} ({category}): {migration['old_id']} → {migration['new_id']}")
    
    print(f"\n📋 הוראות שימוש:")
    print("1. פתח את קובץ new_chatid.txt")
    print("2. העתק את השורות GROUP_* לקובץ .env שלך")
    print("3. או החלף את כל קובץ .env עם updated_env_with_migrations.txt")
    print("4. הפעל מחדש את הבוט")
    print("5. בדוק שהפרסום עובד")

if __name__ == "__main__":
    main()
