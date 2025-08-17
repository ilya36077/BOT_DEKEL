#!/usr/bin/env python3
"""
בדיקת פרסום אמיתי - לא סימולציה
Real Posting Test - Not Simulation
"""

import asyncio
import logging
from datetime import datetime
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import TelegramError

from settings import settings
from ali_client_official import AliExpressOfficialClient
from copy_ai import CopyGenerator
from scheduler import PostingScheduler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class PostingTester:
    def __init__(self):
        self.bot = Bot(token=settings.TELEGRAM_TOKEN)
        self.ali_client = AliExpressOfficialClient()
        self.copy_generator = CopyGenerator()
        self.scheduler = PostingScheduler()
        
    async def test_single_post(self, category=None):
        """בדיקת פרסום בודד לקטגוריה ספציפית"""
        
        # בחירת קטגוריה לבדיקה
        if not category:
            # קטגוריות בטוחות לבדיקה
            test_categories = ['gaming', 'fitness', 'phone_accessories']
            category = test_categories[0]
        
        group_id = settings.TELEGRAM_GROUPS.get(category)
        if not group_id:
            logger.error(f"❌ קטגוריה {category} לא מוגדרת")
            return False
            
        logger.info(f"🧪 בודק פרסום לקטגוריה {category} (ID: {group_id})")
        
        try:
            # שלב 1: חיפוש מוצרים
            logger.info("🔍 שלב 1: חיפוש מוצרים...")
            products = self.ali_client.get_hot_deals(category)
            
            if not products:
                logger.error(f"❌ לא נמצאו מוצרים עבור {category}")
                return False
                
            logger.info(f"✅ נמצאו {len(products)} מוצרים")
            
            # שלב 2: בחירת מוצר
            logger.info("🎯 שלב 2: בחירת מוצר הטוב ביותר...")
            best_product = self.scheduler._select_best_product_for_category(products, category)
            logger.info(f"✅ נבחר: {best_product['title'][:50]}... (${best_product['price']})")
            
            # שלב 3: יצירת תוכן
            logger.info("📝 שלב 3: יצירת תוכן פרסום...")
            caption = self.copy_generator.generate_template_message(best_product, category)
            logger.info(f"✅ תוכן נוצר: {len(caption)} תווים")
            
            # שלב 4: יצירת כפתור
            logger.info("🔘 שלב 4: יצירת כפתור קנייה...")
            keyboard = [[InlineKeyboardButton("🛒 קנה עכשיו!", url=best_product['aff_link'])]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            # שלב 5: פרסום בפועל
            logger.info(f"📤 שלב 5: פרסום בפועל לקבוצה {group_id}...")
            
            message = await self.bot.send_photo(
                chat_id=group_id,
                photo=best_product['image_url'],
                caption=caption,
                reply_markup=reply_markup,
                parse_mode='HTML'
            )
            
            logger.info(f"🎉 הצלחה! הודעה נשלחה - Message ID: {message.message_id}")
            
            # פרטים נוספים
            logger.info(f"📊 פרטי המוצר:")
            logger.info(f"   • שם: {best_product['title']}")
            logger.info(f"   • מחיר: ${best_product['price']} (במקום ${best_product['original_price']})")
            logger.info(f"   • הנחה: {best_product['discount']}%")
            logger.info(f"   • קישור: {best_product['aff_link'][:50]}...")
            
            return True
            
        except TelegramError as e:
            logger.error(f"❌ שגיאת טלגרם: {str(e)}")
            
            # ניתוח שגיאות ספציפיות
            error_str = str(e).lower()
            if 'chat not found' in error_str:
                logger.error("💡 פתרון: הקבוצה לא נמצאה - בדוק את ה-GROUP_ID")
            elif 'not enough rights' in error_str:
                logger.error("💡 פתרון: אין הרשאות - הוסף את הבוט כ-admin או תן הרשאות שליחת תמונות")
            elif 'bot was blocked' in error_str:
                logger.error("💡 פתרון: הבוט נחסם - הסר חסימה והוסף שוב לקבוצה")
            elif 'migrated' in error_str:
                logger.error("💡 פתרון: הקבוצה עברה מיגרציה - עדכן את ה-GROUP_ID")
            else:
                logger.error(f"💡 שגיאה לא מוכרת: {str(e)}")
                
            return False
            
        except Exception as e:
            logger.error(f"❌ שגיאה כללית: {str(e)}")
            return False
    
    async def test_multiple_posts(self, num_categories=3):
        """בדיקת פרסום למספר קטגוריות"""
        
        logger.info(f"🧪 בודק פרסום ל-{num_categories} קטגוריות...")
        
        # בחירת קטגוריות לבדיקה
        available_categories = [cat for cat, group_id in settings.TELEGRAM_GROUPS.items() if group_id]
        test_categories = available_categories[:num_categories]
        
        results = {
            'successful': [],
            'failed': []
        }
        
        for i, category in enumerate(test_categories, 1):
            logger.info(f"\n{'='*50}")
            logger.info(f"📤 בדיקה {i}/{len(test_categories)}: {category}")
            logger.info(f"{'='*50}")
            
            success = await self.test_single_post(category)
            
            if success:
                results['successful'].append(category)
                logger.info(f"✅ {category}: הצליח")
            else:
                results['failed'].append(category)
                logger.error(f"❌ {category}: נכשל")
            
            # השהיה בין פרסומים
            if i < len(test_categories):
                logger.info("⏳ השהיה 10 שניות...")
                await asyncio.sleep(10)
        
        # סיכום
        logger.info(f"\n{'='*60}")
        logger.info("📊 סיכום בדיקת פרסום")
        logger.info(f"{'='*60}")
        logger.info(f"✅ הצליחו: {len(results['successful'])}")
        logger.info(f"❌ נכשלו: {len(results['failed'])}")
        
        if results['successful']:
            logger.info(f"🎉 קטגוריות שהצליחו: {', '.join(results['successful'])}")
            
        if results['failed']:
            logger.error(f"💥 קטגוריות שנכשלו: {', '.join(results['failed'])}")
        
        success_rate = (len(results['successful']) / len(test_categories)) * 100
        logger.info(f"📈 שיעור הצלחה: {success_rate:.1f}%")
        
        return results
    
    async def test_scheduler_posting(self):
        """בדיקת פרסום דרך הScheduler"""
        
        logger.info("🤖 בודק פרסום דרך הScheduler...")
        
        async def feedback_callback(message):
            logger.info(f"📢 Scheduler: {message}")
        
        # בדיקה של 3 קטגוריות דרך הScheduler
        test_categories = ['gaming', 'fitness', 'phone_accessories']
        
        for category in test_categories:
            group_id = settings.TELEGRAM_GROUPS.get(category)
            if not group_id:
                continue
                
            logger.info(f"🧪 בודק Scheduler עבור {category}...")
            
            result = await self.scheduler.post_to_category_group(
                category, group_id, feedback_callback
            )
            
            if result['success']:
                logger.info(f"✅ Scheduler: {category} הצליח")
            else:
                logger.error(f"❌ Scheduler: {category} נכשל - {result.get('error', 'Unknown')}")
            
            await asyncio.sleep(5)

async def main():
    """פונקציה ראשית"""
    
    tester = PostingTester()
    
    print("🧪 בדיקת פרסום אמיתי")
    print("="*50)
    
    # בחירת סוג בדיקה
    print("בחר סוג בדיקה:")
    print("1. בדיקה בודדת (קטגוריה אחת)")
    print("2. בדיקה מרובה (3 קטגוריות)")
    print("3. בדיקת Scheduler")
    print("4. בדיקה מלאה (הכל)")
    
    choice = input("הכנס מספר (1-4): ").strip()
    
    if choice == '1':
        await tester.test_single_post('gaming')
    elif choice == '2':
        await tester.test_multiple_posts(3)
    elif choice == '3':
        await tester.test_scheduler_posting()
    elif choice == '4':
        print("\n🚀 מתחיל בדיקה מלאה...")
        await tester.test_single_post('gaming')
        await asyncio.sleep(5)
        await tester.test_multiple_posts(2)
        await asyncio.sleep(5)
        await tester.test_scheduler_posting()
    else:
        print("❌ בחירה לא תקינה")
        return
    
    print("\n✅ בדיקה הושלמה!")

if __name__ == "__main__":
    asyncio.run(main())
