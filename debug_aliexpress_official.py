#!/usr/bin/env python3
"""
Debug script for AliExpress Official SDK
Tests the official SDK integration
"""

import os
import sys
import asyncio
import logging
from datetime import datetime
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def check_environment():
    """Check if all required environment variables are set"""
    print("🔑 בודק פרטי API...")
    
    required_vars = ['ALI_APP_KEY', 'ALI_APP_SECRET']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("⚠️ בעיות אפשריות:")
        for var in missing_vars:
            print(f"   - {var} חסר")
        return False
    else:
        print("✅ כל פרטי ה-API מוגדרים")
        return True

def test_official_sdk():
    """Test the official AliExpress SDK"""
    try:
        print("\n📦 בודק SDK רשמי...")
        
        # Import the official client
        from ali_client_official import AliExpressOfficialClient
        
        # Create client
        client = AliExpressOfficialClient()
        print("✅ SDK רשמי נטען בהצלחה")
        
        # Test connection
        print("\n🌐 בודק חיבור ל-API...")
        connection_ok = client.test_connection()
        
        if connection_ok:
            print("✅ חיבור ל-AliExpress API הצליח!")
            
            # Test product search
            print("\n🔍 מבצע חיפוש מוצרים לדוגמה...")
            products = client.search_products("electronics", "wireless headphones", 3)
            
            if products:
                print(f"✅ נמצאו {len(products)} מוצרים:")
                for i, product in enumerate(products, 1):
                    print(f"   {i}. {product['title'][:50]}...")
                    print(f"      מחיר: ${product['price']:.2f}")
                    print(f"      הנחה: {product['discount']:.1f}%")
                    print(f"      דירוג: {product['evaluate_rate']:.1f}/5")
                    print(f"      קישור: {product['aff_link'][:60]}...")
                    print()
                
                # Test affiliate link generation
                print("🔗 בודק יצירת קישורי שותפות...")
                test_url = "https://www.aliexpress.com/item/1234567890.html"
                affiliate_link = client.generate_affiliate_link(test_url)
                
                if affiliate_link != test_url:
                    print("✅ יצירת קישורי שותפות עובדת!")
                    print(f"   קישור מקורי: {test_url}")
                    print(f"   קישור שותפות: {affiliate_link[:80]}...")
                else:
                    print("⚠️ יצירת קישורי שותפות החזירה את הקישור המקורי")
                
            else:
                print("⚠️ לא נמצאו מוצרים - ייתכן שהפרמטרים צריכים התאמה")
        else:
            print("❌ חיבור ל-API נכשל")
            
    except ImportError as e:
        print(f"❌ שגיאה בטעינת SDK: {e}")
        print("💡 ודא שהקובץ ali_client_official.py קיים ותקין")
    except Exception as e:
        print(f"❌ שגיאה כללית: {e}")
        logger.exception("Detailed error:")

def test_iop_sdk():
    """Test the base IOP SDK"""
    try:
        print("\n🔧 בודק IOP SDK בסיסי...")
        
        import iop
        print("✅ IOP SDK נטען בהצלחה")
        
        # Test basic client creation
        if os.getenv('ALI_APP_KEY') and os.getenv('ALI_APP_SECRET'):
            client = iop.IopClient(
                'https://api-sg.aliexpress.com/sync',
                os.getenv('ALI_APP_KEY'),
                os.getenv('ALI_APP_SECRET')
            )
            print("✅ IOP Client נוצר בהצלחה")
            
            # Test basic request creation
            request = iop.IopRequest('aliexpress.affiliate.product.query', 'POST')
            request.set_simplify()
            request.add_api_param('keywords', 'test')
            request.add_api_param('page_size', 1)
            # tracking_id is optional
            
            print("✅ IOP Request נוצר בהצלחה")
            
            # Execute request
            print("🚀 מבצע בקשת API...")
            response = client.execute(request)
            
            print(f"📊 תגובת API:")
            print(f"   Type: {response.type}")
            print(f"   Code: {response.code}")
            print(f"   Message: {response.message}")
            print(f"   Request ID: {response.request_id}")
            
            if response.code == "0":
                print("✅ בקשת API הצליחה!")
            else:
                print(f"⚠️ בקשת API החזירה שגיאה: {response.code} - {response.message}")
                
        else:
            print("⚠️ לא ניתן לבדוק IOP SDK ללא פרטי API")
            
    except ImportError as e:
        print(f"❌ שגיאה בטעינת IOP SDK: {e}")
        print("💡 ודא שהתיקייה iop/ קיימת ומכילה את הקבצים הנדרשים")
    except Exception as e:
        print(f"❌ שגיאה ב-IOP SDK: {e}")
        logger.exception("Detailed error:")

def main():
    """Main debug function"""
    print("=" * 60)
    print("🔧 AliExpress Official SDK Debug Tool")
    print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # Load environment variables
    load_dotenv()
    
    # Check Python environment
    print(f"🐍 Python: {sys.version}")
    
    # Check environment variables
    env_ok = check_environment()
    
    # Test IOP SDK
    test_iop_sdk()
    
    # Test our official client
    if env_ok:
        test_official_sdk()
    else:
        print("\n❌ לא ניתן לבדוק את הלקוח הרשמי ללא פרטי API תקינים")
        print("💡 ודא שהקובץ .env מכיל את הפרמטרים הנדרשים:")
        print("   - ALI_APP_KEY=your_app_key")
        print("   - ALI_APP_SECRET=your_app_secret")
        print("   - ALI_ACCESS_TOKEN=your_access_token (אופציונלי)")
    
    print("\n" + "=" * 60)
    print("🏁 בדיקה הושלמה!")
    print("=" * 60)

if __name__ == "__main__":
    main()