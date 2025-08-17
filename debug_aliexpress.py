#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Debug script לבדיקת AliExpress API
כלי לאבחון ובדיקת חיבור ל-AliExpress API
"""

import os
import sys
from datetime import datetime
import asyncio
from dotenv import load_dotenv

# טען משתני סביבה
load_dotenv()

async def test_aliexpress_connection():
    """בדיקת חיבור ל-AliExpress API"""
    
    print("🔍 בודק הגדרות AliExpress...")
    
    # בדיקת משתני סביבה
    required_vars = ['ALI_APP_KEY', 'ALI_APP_SECRET', 'SITE_ID', 'ADZONE_ID']
    missing_vars = []
    
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing_vars.append(var)
            print(f"❌ {var}: חסר")
        else:
            print(f"✅ {var}: {value[:10]}...")
    
    if missing_vars:
        print(f"\n⚠️ משתני סביבה חסרים: {missing_vars}")
        print("💡 הוסף אותם לקובץ .env")
        return False
    
    print("\n🌐 בודק חיבור ל-AliExpress...")
    
    try:
        # נסה לייבא את הקלאס
        from ali_client import AliExpressClient
        
        # צור חיבור
        client = AliExpressClient()
        
        # בדוק חיפוש פשוט
        print("🔍 מבצע חיפוש בדיקה...")
        test_search = client.search_products(
            category="electronics",
            keywords="phone case",
            max_results=1
        )
        
        if test_search:
            print(f"✅ חיפוש עובד! נמצאו {len(test_search)} מוצרים")
            if test_search:
                product = test_search[0]
                print(f"מוצר לדוגמה: {product.get('title', 'ללא כותרת')[:50]}...")
                print(f"מחיר: ${product.get('price', 'לא צוין')}")
            return True
        else:
            print("❌ החיפוש החזיר תוצאות ריקות")
            return False
            
    except ImportError as e:
        print(f"❌ בעיה בייבוא ali_client: {e}")
        print("💡 ודא שהקבצים ali_client.py ו-settings.py קיימים")
        return False
    except Exception as e:
        print(f"❌ שגיאה בחיפוש: {e}")
        print(f"סוג השגיאה: {type(e).__name__}")
        return False

async def test_specific_search():
    """בדיקת חיפוש ספציפי"""
    
    print("\n🎯 בודק חיפושים ספציפיים...")
    
    try:
        from ali_client import AliExpressClient
        client = AliExpressClient()
        
        # חיפושים שונים לבדיקה
        test_searches = [
            {"keywords": "smart watch", "category": "smarthome"},
            {"keywords": "phone case", "category": "phone_accessories"},
            {"keywords": "fitness tracker", "category": "fitness"},
            {"keywords": "gaming mouse", "category": "gaming"},
        ]
        
        for search in test_searches:
            print(f"\n🔍 מחפש: {search['keywords']} בקטגוריה {search['category']}")
            
            try:
                results = client.search_products(
                    category=search['category'],
                    keywords=search['keywords'],
                    max_results=3
                )
                
                if results:
                    print(f"✅ נמצאו {len(results)} מוצרים")
                    for i, product in enumerate(results[:2]):
                        title = product.get('title', 'ללא כותרת')[:50]
                        price = product.get('price', 'לא צוין')
                        discount = product.get('discount', 0)
                        print(f"   {i+1}. {title}... - ${price} ({discount}% הנחה)")
                else:
                    print("⚠️ לא נמצאו מוצרים")
                    
            except Exception as e:
                print(f"❌ שגיאה בחיפוש {search['category']}: {e}")
                
    except Exception as e:
        print(f"❌ שגיאה כללית: {e}")

def check_api_credentials():
    """בדיקת פרטי API"""
    
    print("\n🔑 בודק פרטי API...")
    
    app_key = os.getenv('ALI_APP_KEY')
    app_secret = os.getenv('ALI_APP_SECRET')
    site_id = os.getenv('SITE_ID')
    adzone_id = os.getenv('ADZONE_ID')
    
    issues = []
    
    if not app_key:
        issues.append("ALI_APP_KEY חסר")
    elif len(app_key) < 10:
        issues.append("ALI_APP_KEY נראה קצר מדי")
    
    if not app_secret:
        issues.append("ALI_APP_SECRET חסר")
    elif len(app_secret) < 20:
        issues.append("ALI_APP_SECRET נראה קצר מדי")
        
    if not site_id:
        issues.append("SITE_ID חסר")
    elif not site_id.isdigit():
        issues.append("SITE_ID צריך להיות מספר")
        
    if not adzone_id:
        issues.append("ADZONE_ID חסר")
    elif not adzone_id.isdigit():
        issues.append("ADZONE_ID צריך להיות מספר")
    
    if issues:
        print("⚠️ בעיות אפשריות:")
        for issue in issues:
            print(f"   - {issue}")
        return False
    else:
        print("✅ פרטי API נראים תקינים")
        return True

def check_environment():
    """בדיקת סביבת הפיתוח"""
    
    print("\n🐍 בודק סביבת Python...")
    
    # בדיקת גרסת Python
    python_version = sys.version_info
    print(f"Python: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    if python_version < (3, 11):
        print("⚠️ מומלץ Python 3.11 ומעלה")
    else:
        print("✅ גרסת Python תקינה")
    
    # בדיקת חבילות נדרשות
    required_packages = [
        'requests',
        'python-dotenv',
        'hashlib',  # built-in
    ]
    
    print("\n📦 בודק חבילות נדרשות...")
    for package in required_packages:
        try:
            if package == 'hashlib':
                import hashlib
            elif package == 'requests':
                import requests
            elif package == 'python-dotenv':
                import dotenv
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - חסר")
            print(f"   התקן עם: pip install {package}")

def test_signature_generation():
    """בדיקת יצירת חתימה"""
    
    print("\n🔐 בודק יצירת חתימה...")
    
    try:
        from ali_client import AliExpressClient
        client = AliExpressClient()
        
        # פרמטרים לדוגמה
        test_params = {
            'app_key': client.app_key,
            'method': 'ali.express.product.search',
            'format': 'json',
            'v': '2.0',
            'sign_method': 'md5',
            'timestamp': '1234567890',
            'keywords': 'test'
        }
        
        signature = client._generate_signature(test_params)
        
        if signature and len(signature) == 32:  # MD5 hash length
            print(f"✅ חתימה נוצרה בהצלחה: {signature[:10]}...")
        else:
            print("❌ בעיה ביצירת חתימה")
            
    except Exception as e:
        print(f"❌ שגיאה ביצירת חתימה: {e}")

async def main():
    """הרצת כל הבדיקות"""
    
    print("=" * 60)
    print("🔧 AliExpress API Debug Tool")
    print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # בדיקת סביבה
    check_environment()
    
    # בדיקת credentials
    credentials_ok = check_api_credentials()
    
    if not credentials_ok:
        print("\n❌ לא ניתן להמשיך ללא פרטי API תקינים")
        print("💡 ודא שהקובץ .env מכיל את כל הפרטים הנדרשים")
        return
    
    # בדיקת חתימה
    test_signature_generation()
    
    # בדיקת חיבור
    print("\n" + "-" * 40)
    connection_ok = await test_aliexpress_connection()
    
    if connection_ok:
        # בדיקות נוספות
        await test_specific_search()
        
        print("\n🎉 כל הבדיקות עברו בהצלחה!")
        print("💡 ה-API מוכן לשימוש")
    else:
        print("\n❌ יש בעיות בחיבור ל-API")
        print("💡 בדוק את פרטי ה-API באתר AliExpress")
    
    print("\n" + "=" * 60)
    print("🏁 בדיקה הושלמה!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⏹️ הבדיקה הופסקה על ידי המשתמש")
    except Exception as e:
        print(f"\n❌ שגיאה לא צפויה: {e}")
        print("💡 אנא בדוק את הגדרות המערכת")