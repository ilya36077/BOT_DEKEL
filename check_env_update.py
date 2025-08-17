#!/usr/bin/env python3
"""
בדיקת עדכון קובץ .env
Check .env file update
"""

import os
from dotenv import load_dotenv

def check_env_update():
    """בדיקת עדכון ה-.env"""
    
    print("🔍 בודק עדכון קובץ .env...")
    print("="*50)
    
    # טעינה מחדש של .env
    load_dotenv(override=True)
    
    # בדיקת ה-IDs החדשים שאמורים להיות
    expected_updates = {
        'GROUP_GAMING': '-1002796619405',
        'GROUP_SMARTHOME': '-1002839540516', 
        'GROUP_PHONE_ACCESSORIES': '-1002894563208',
        'GROUP_FITNESS': '-1002781339538'
    }
    
    print("📋 בדיקת עדכונים:")
    all_updated = True
    
    for var_name, expected_id in expected_updates.items():
        current_value = os.getenv(var_name)
        
        if current_value == expected_id:
            print(f"✅ {var_name}: {current_value} (מעודכן)")
        else:
            print(f"❌ {var_name}: {current_value} (צריך להיות: {expected_id})")
            all_updated = False
    
    print("\n" + "="*50)
    
    if all_updated:
        print("🎉 כל העדכונים בוצעו בהצלחה!")
        print("💡 כעת יש לטעון מחדש את settings.py")
        return True
    else:
        print("⚠️ לא כל העדכונים בוצעו")
        print("📝 בדוק את קובץ .env שלך")
        return False

def reload_settings():
    """טעינה מחדש של הגדרות"""
    
    print("\n🔄 טוען מחדש הגדרות...")
    
    # טעינה מחדש של .env
    load_dotenv(override=True)
    
    # ייבוא מחדש של settings
    import importlib
    import sys
    
    if 'settings' in sys.modules:
        importlib.reload(sys.modules['settings'])
    
    from settings import settings
    
    print("✅ הגדרות נטענו מחדש")
    
    # בדיקת הקבוצות המעודכנות
    print("\n📊 קבוצות טלגרם נוכחיות:")
    
    updated_categories = ['gaming', 'smarthome', 'phone_accessories', 'fitness']
    
    for category in updated_categories:
        group_id = settings.TELEGRAM_GROUPS.get(category)
        if group_id and group_id.startswith('-100'):
            print(f"✅ {category}: {group_id} (supergroup)")
        elif group_id:
            print(f"⚠️ {category}: {group_id} (עדיין קבוצה רגילה)")
        else:
            print(f"❌ {category}: לא מוגדר")
    
    return settings

def main():
    """פונקציה ראשית"""
    
    # בדיקת עדכון .env
    env_updated = check_env_update()
    
    if env_updated:
        # טעינה מחדש של הגדרות
        settings = reload_settings()
        
        print("\n🚀 מוכן לבדיקת פרסום!")
        print("💡 הרץ: python test_posting_real.py")
    else:
        print("\n❌ יש לתקן את קובץ .env קודם")
        print("📋 השתמש בקובץ new_chatid.txt שיצרתי")

if __name__ == "__main__":
    main()

