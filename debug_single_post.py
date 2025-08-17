#!/usr/bin/env python3
"""
דיבוג פרסום בודד - מה באמת קורה?
Debug Single Post - What's Really Happening?
"""

import asyncio
import logging
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import TelegramError

from settings import settings
from ali_client_official import AliExpressOfficialClient
from copy_ai import CopyGenerator

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def debug_post():
    """דיבוג פרסום בודד"""
    
    # בחירת קבוצה לבדיקה
    category = 'gaming'
    group_id = settings.TELEGRAM_GROUPS.get(category)
    
    print(f"🧪 מנתח פרסום לקטגוריה {category}")
    print(f"📍 Group ID: {group_id}")
    
    bot = Bot(token=settings.TELEGRAM_TOKEN)
    
    # Initialize bot
    await bot.initialize()
    
    ali_client = AliExpressOfficialClient()
    copy_generator = CopyGenerator()
    
    try:
        # שלב 1: בדיקת גישה לקבוצה
        print("\n🔍 שלב 1: בדיקת גישה לקבוצה...")
        chat = await bot.get_chat(group_id)
        print(f"✅ קבוצה נמצאה: {chat.title}")
        print(f"   סוג: {chat.type}")
        print(f"   ID: {chat.id}")
        
        # שלב 2: בדיקת סטטוס הבוט
        print("\n👤 שלב 2: בדיקת סטטוס הבוט...")
        bot_member = await bot.get_chat_member(group_id, bot.id)
        print(f"✅ סטטוס בוט: {bot_member.status}")
        
        # בדיקת הרשאות
        if hasattr(bot_member, 'can_send_messages'):
            print(f"   הרשאות הודעות: {bot_member.can_send_messages}")
        if hasattr(bot_member, 'can_send_photos'):
            print(f"   הרשאות תמונות: {bot_member.can_send_photos}")
        
        # שלב 3: חיפוש מוצר פשוט
        print("\n🔍 שלב 3: חיפוש מוצר...")
        products = ali_client.get_hot_deals(category)
        if not products:
            print("❌ לא נמצאו מוצרים!")
            return
        
        product = products[0]
        print(f"✅ נמצא מוצר: {product['title'][:50]}...")
        print(f"   מחיר: ${product['price']}")
        print(f"   תמונה: {product['image_url'][:50]}...")
        print(f"   קישור: {product['aff_link'][:50]}...")
        
        # שלב 4: יצירת תוכן פשוט
        print("\n📝 שלב 4: יצירת תוכן...")
        
        # תוכן פשוט ללא AI
        simple_caption = f"""
🎮 {product['title'][:100]}

💰 מחיר מיוחד: ${product['price']}
🔥 הנחה: {product['discount']}%

#gaming #deals
        """.strip()
        
        print(f"✅ תוכן נוצר: {len(simple_caption)} תווים")
        print(f"תוכן: {simple_caption[:100]}...")
        
        # שלב 5: יצירת כפתור
        print("\n🔘 שלב 5: יצירת כפתור...")
        keyboard = [[InlineKeyboardButton("🛒 קנה עכשיו!", url=product['aff_link'])]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        print("✅ כפתור נוצר")
        
        # שלב 6: בדיקת תמונה
        print("\n🖼️ שלב 6: בדיקת תמונה...")
        image_url = product['image_url']
        print(f"URL תמונה: {image_url}")
        
        # ניסיון לגשת לתמונה
        import requests
        try:
            response = requests.head(image_url, timeout=10)
            print(f"✅ תמונה נגישה: {response.status_code}")
            print(f"   סוג: {response.headers.get('content-type', 'unknown')}")
            print(f"   גודל: {response.headers.get('content-length', 'unknown')} bytes")
        except Exception as img_e:
            print(f"❌ בעיה בתמונה: {str(img_e)}")
            
        # שלב 7: פרסום בפועל
        print(f"\n📤 שלב 7: פרסום בפועל לקבוצה {group_id}...")
        
        try:
            message = await bot.send_photo(
                chat_id=group_id,
                photo=image_url,
                caption=simple_caption,
                reply_markup=reply_markup,
                parse_mode=None  # ללא HTML/Markdown
            )
            
            print(f"🎉 הצלחה! הודעה נשלחה!")
            print(f"   Message ID: {message.message_id}")
            print(f"   תאריך: {message.date}")
            print(f"   Chat ID: {message.chat.id}")
            
        except TelegramError as te:
            print(f"❌ שגיאת טלגרם: {str(te)}")
            
            # ניתוח מפורט של השגיאה
            error_str = str(te).lower()
            
            if 'migrated' in error_str:
                print("🔄 הקבוצה עברה מיגרציה!")
                # חילוץ ID חדש
                import re
                match = re.search(r'chat_id: (-?\d+)', str(te))
                if match:
                    new_id = match.group(1)
                    print(f"   ID חדש: {new_id}")
                    
                    # ניסיון עם ID חדש
                    print(f"🔄 מנסה עם ID חדש...")
                    try:
                        message = await bot.send_photo(
                            chat_id=new_id,
                            photo=image_url,
                            caption=simple_caption,
                            reply_markup=reply_markup,
                            parse_mode=None
                        )
                        print(f"🎉 הצלחה עם ID חדש! Message ID: {message.message_id}")
                    except Exception as e2:
                        print(f"❌ גם ID חדש נכשל: {str(e2)}")
            
            elif 'not found' in error_str:
                print("❌ הקבוצה לא נמצאה")
            elif 'rights' in error_str:
                print("❌ אין הרשאות")
            elif 'blocked' in error_str:
                print("❌ הבוט חסום")
            else:
                print(f"❌ שגיאה לא מוכרת: {str(te)}")
                
        except Exception as e:
            print(f"❌ שגיאה כללית: {str(e)}")
            import traceback
            print(traceback.format_exc())
    
    except Exception as main_e:
        print(f"💥 שגיאה חמורה: {str(main_e)}")
        import traceback
        print(traceback.format_exc())
    
    finally:
        # Close bot
        await bot.shutdown()

async def main():
    print("🔍 דיבוג פרסום מפורט")
    print("="*50)
    
    await debug_post()
    
    print("\n✅ דיבוג הושלם!")

if __name__ == "__main__":
    asyncio.run(main())
