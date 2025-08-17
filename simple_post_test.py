#!/usr/bin/env python3
"""
בדיקת פרסום פשוטה
Simple Post Test
"""

import asyncio
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
from settings import settings

async def test_simple_post():
    """בדיקת פרסום פשוטה"""
    
    # נבדוק קבוצה שאמורה לעבוד
    category = 'gaming'
    group_id = settings.TELEGRAM_GROUPS.get(category)
    
    print(f"🧪 בודק פרסום לקבוצה: {group_id}")
    
    async with Bot(settings.TELEGRAM_TOKEN) as bot:
        try:
            # בדיקה בסיסית של הקבוצה
            chat = await bot.get_chat(group_id)
            print(f"✅ קבוצה: {chat.title}")
            
            # תוכן פשוט לבדיקה
            test_message = """
🧪 בדיקת פרסום אוטומטי

🎮 מוצר לדוגמה לבדיקה
💰 מחיר: $10.99
🔥 הנחה: 50%

זוהי הודעת בדיקה - אנא התעלם
            """.strip()
            
            # יצירת כפתור פשוט
            keyboard = [[InlineKeyboardButton("🛒 קישור לדוגמה", url="https://aliexpress.com")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            print("📤 שולח הודעת בדיקה...")
            
            # שליחת הודעה פשוטה (טקסט בלבד)
            message = await bot.send_message(
                chat_id=group_id,
                text=test_message,
                reply_markup=reply_markup
            )
            
            print(f"🎉 הצלחה! Message ID: {message.message_id}")
            print(f"📅 זמן: {message.date}")
            
            return True
            
        except Exception as e:
            print(f"❌ שגיאה: {str(e)}")
            
            # אם זו מיגרציה, ננסה לחלץ את ה-ID החדש
            error_str = str(e).lower()
            if 'migrated' in error_str:
                import re
                match = re.search(r'chat_id: (-?\d+)', str(e))
                if match:
                    new_id = match.group(1)
                    print(f"🔄 מיגרציה זוהתה! ID חדש: {new_id}")
                    
                    try:
                        # ניסיון עם ID חדש
                        message = await bot.send_message(
                            chat_id=new_id,
                            text=test_message + "\n\n(נשלח עם ID מתוקן)",
                            reply_markup=reply_markup
                        )
                        print(f"✅ הצלחה עם ID חדש! Message ID: {message.message_id}")
                        print(f"📝 עדכן ב-.env: GROUP_{category.upper()}={new_id}")
                        return True
                    except Exception as e2:
                        print(f"❌ גם ID חדש נכשל: {str(e2)}")
            
            return False

async def test_multiple_groups():
    """בדיקת מספר קבוצות"""
    
    test_categories = ['gaming', 'fitness', 'phone_accessories']
    results = {'success': [], 'failed': []}
    
    async with Bot(settings.TELEGRAM_TOKEN) as bot:
        for category in test_categories:
            group_id = settings.TELEGRAM_GROUPS.get(category)
            if not group_id:
                continue
                
            print(f"\n{'='*50}")
            print(f"🧪 בודק קטגוריה: {category} (ID: {group_id})")
            print(f"{'='*50}")
            
            try:
                # בדיקה בסיסית
                chat = await bot.get_chat(group_id)
                print(f"✅ קבוצה: {chat.title}")
                
                # הודעת בדיקה
                test_message = f"""
🧪 בדיקת פרסום - {category}

📦 מוצר לדוגמה לקטגוריה {category}
💰 מחיר: $15.99
🔥 הנחה: 40%

זוהי הודעת בדיקה אוטומטית
                """.strip()
                
                keyboard = [[InlineKeyboardButton("🛒 קישור לדוגמה", url="https://aliexpress.com")]]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                message = await bot.send_message(
                    chat_id=group_id,
                    text=test_message,
                    reply_markup=reply_markup
                )
                
                print(f"✅ הצלחה! Message ID: {message.message_id}")
                results['success'].append(category)
                
            except Exception as e:
                print(f"❌ נכשל: {str(e)}")
                results['failed'].append(category)
                
                # בדיקת מיגרציה
                if 'migrated' in str(e).lower():
                    import re
                    match = re.search(r'chat_id: (-?\d+)', str(e))
                    if match:
                        new_id = match.group(1)
                        print(f"🔄 מיגרציה: {group_id} → {new_id}")
                        print(f"📝 עדכן: GROUP_{category.upper()}={new_id}")
            
            await asyncio.sleep(2)  # השהיה בין פרסומים
    
    # סיכום
    print(f"\n{'='*60}")
    print("📊 סיכום בדיקות פרסום")
    print(f"{'='*60}")
    print(f"✅ הצליחו: {len(results['success'])} - {', '.join(results['success'])}")
    print(f"❌ נכשלו: {len(results['failed'])} - {', '.join(results['failed'])}")
    
    if results['success']:
        print("\n🎉 הפרסום עובד! הבעיה הייתה במיגרציות או בהגדרות")
    else:
        print("\n💥 יש בעיה עמוקה יותר בפרסום")

async def main():
    print("🚀 בדיקת פרסום פשוטה")
    print("="*50)
    
    choice = input("בחר:\n1. בדיקה בודדת\n2. בדיקת מספר קבוצות\nמספר: ").strip()
    
    if choice == '1':
        await test_simple_post()
    elif choice == '2':
        await test_multiple_groups()
    else:
        print("❌ בחירה לא תקינה")

if __name__ == "__main__":
    asyncio.run(main())
