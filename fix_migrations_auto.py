#!/usr/bin/env python3
"""
תיקון אוטומטי של מיגרציות קבוצות טלגרם
Auto-fix Telegram Group Migrations
"""

import asyncio
import logging
import os
from telegram import Bot
from telegram.error import TelegramError
from settings import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MigrationFixer:
    def __init__(self):
        self.bot = Bot(token=settings.TELEGRAM_TOKEN)
        self.migrations = {}
        
    async def detect_all_migrations(self):
        """זיהוי כל המיגרציות הנדרשות"""
        logger.info("🔍 מזהה מיגרציות קבוצות...")
        
        for category, group_id in settings.TELEGRAM_GROUPS.items():
            if not group_id:
                continue
                
            try:
                # ניסיון לגשת לקבוצה
                await self.bot.get_chat(group_id)
                logger.info(f"✅ {category}: עובד תקין")
                
            except TelegramError as e:
                error_str = str(e).lower()
                
                if 'migrated' in error_str:
                    # חילוץ ה-ID החדש
                    new_id = self._extract_new_id(str(e))
                    if new_id:
                        self.migrations[category] = {
                            'old_id': group_id,
                            'new_id': new_id,
                            'status': 'detected'
                        }
                        logger.info(f"🔄 {category}: מיגרציה זוהתה {group_id} → {new_id}")
                    else:
                        logger.error(f"❌ {category}: לא ניתן לחלץ ID חדש מ-{str(e)}")
                else:
                    logger.warning(f"⚠️ {category}: שגיאה אחרת - {str(e)}")
            
            await asyncio.sleep(0.5)  # השהיה קטנה
        
        logger.info(f"📊 נמצאו {len(self.migrations)} מיגרציות")
        return self.migrations
    
    def _extract_new_id(self, error_message):
        """חילוץ ה-ID החדש מהודעת השגיאה"""
        import re
        
        # תבניות שונות של מיגרציה
        patterns = [
            r'migrate to chat_id (-?\d+)',
            r'New chat id: (-?\d+)',
            r'chat_id: (-?\d+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, error_message)
            if match:
                return match.group(1)
        
        return None
    
    async def verify_new_ids(self):
        """אימות שה-ID החדשים עובדים"""
        logger.info("✅ מאמת ID חדשים...")
        
        for category, migration in self.migrations.items():
            new_id = migration['new_id']
            
            try:
                chat = await self.bot.get_chat(new_id)
                migration['verified'] = True
                migration['title'] = chat.title
                logger.info(f"✅ {category}: ID חדש מאומת - {chat.title}")
                
            except TelegramError as e:
                migration['verified'] = False
                migration['error'] = str(e)
                logger.error(f"❌ {category}: ID חדש לא עובד - {str(e)}")
            
            await asyncio.sleep(0.5)
    
    def create_updated_env(self):
        """יצירת קובץ .env מעודכן"""
        logger.info("📝 יוצר קובץ .env מעודכן...")
        
        # קריאת .env הנוכחי
        current_env = {}
        if os.path.exists('.env'):
            with open('.env', 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        current_env[key] = value
        
        # יצירת .env חדש עם המיגרציות
        with open('.env.migrated', 'w', encoding='utf-8') as f:
            f.write("# קובץ .env מעודכן עם מיגרציות - נוצר אוטומטית\n")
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
            
            # קבוצות טלגרם עם מיגרציות
            f.write("# ========================================\n")
            f.write("# TELEGRAM GROUPS - UPDATED WITH MIGRATIONS\n")
            f.write("# ========================================\n\n")
            
            for category, group_id in settings.TELEGRAM_GROUPS.items():
                var_name = f"GROUP_{category.upper()}"
                
                if category in self.migrations:
                    migration = self.migrations[category]
                    if migration.get('verified', False):
                        f.write(f"# MIGRATED: {migration['old_id']} → {migration['new_id']}\n")
                        f.write(f"{var_name}={migration['new_id']}  # {migration.get('title', 'Migrated group')}\n\n")
                    else:
                        f.write(f"# MIGRATION FAILED: {category}\n")
                        f.write(f"# {var_name}={migration['new_id']}  # Failed verification\n\n")
                else:
                    if group_id:
                        f.write(f"{var_name}={group_id}\n")
                    else:
                        f.write(f"# {var_name}=NEED_NEW_ID  # Not configured\n")
        
        logger.info("✅ קובץ .env.migrated נוצר")
    
    def create_migration_report(self):
        """יצירת דו"ח מיגרציה מפורט"""
        
        with open('migration_report.txt', 'w', encoding='utf-8') as f:
            f.write("דו\"ח מיגרציות קבוצות טלגרם\n")
            f.write("="*50 + "\n\n")
            
            f.write(f"תאריך: {asyncio.get_event_loop().time()}\n")
            f.write(f"סה\"כ מיגרציות: {len(self.migrations)}\n\n")
            
            for category, migration in self.migrations.items():
                f.write(f"קטגוריה: {category}\n")
                f.write(f"  ID ישן: {migration['old_id']}\n")
                f.write(f"  ID חדש: {migration['new_id']}\n")
                f.write(f"  מאומת: {'✅' if migration.get('verified', False) else '❌'}\n")
                if migration.get('title'):
                    f.write(f"  שם קבוצה: {migration['title']}\n")
                f.write("-" * 30 + "\n")
        
        logger.info("📄 דו\"ח מיגרציה נשמר ב-migration_report.txt")
    
    async def test_fixed_groups(self):
        """בדיקה שהקבוצות המתוקנות עובדות"""
        logger.info("🧪 בודק קבוצות מתוקנות...")
        
        working = 0
        total = len(self.migrations)
        
        for category, migration in self.migrations.items():
            if not migration.get('verified', False):
                continue
                
            new_id = migration['new_id']
            
            try:
                # ניסיון לשלוח הודעת בדיקה (לא באמת נשלח)
                chat = await self.bot.get_chat(new_id)
                bot_member = await self.bot.get_chat_member(new_id, self.bot.id)
                
                if bot_member.status in ['administrator', 'member']:
                    working += 1
                    logger.info(f"✅ {category}: עובד תקין - {chat.title}")
                else:
                    logger.warning(f"⚠️ {category}: הבוט לא חבר בקבוצה")
                    
            except Exception as e:
                logger.error(f"❌ {category}: שגיאה - {str(e)}")
        
        logger.info(f"📊 תוצאות: {working}/{total} קבוצות עובדות אחרי מיגרציה")
        return working == total

async def main():
    """פונקציה ראשית"""
    
    print("🔄 תיקון אוטומטי של מיגרציות קבוצות")
    print("="*50)
    
    fixer = MigrationFixer()
    
    # שלב 1: זיהוי מיגרציות
    migrations = await fixer.detect_all_migrations()
    
    if not migrations:
        print("🎉 לא נמצאו מיגרציות - כל הקבוצות עובדות!")
        return
    
    # שלב 2: אימות ID חדשים
    await fixer.verify_new_ids()
    
    # שלב 3: יצירת קבצים מעודכנים
    fixer.create_updated_env()
    fixer.create_migration_report()
    
    # שלב 4: בדיקה סופית
    all_good = await fixer.test_fixed_groups()
    
    # סיכום
    print("\n" + "="*50)
    print("📋 סיכום תיקון מיגרציות")
    print("="*50)
    
    verified_count = sum(1 for m in migrations.values() if m.get('verified', False))
    
    print(f"🔍 מיגרציות זוהו: {len(migrations)}")
    print(f"✅ מיגרציות מאומתות: {verified_count}")
    
    if verified_count == len(migrations):
        print("🎉 כל המיגרציות תוקנו בהצלחה!")
        print("\n📋 כדי להפעיל:")
        print("1. copy .env.migrated .env")
        print("2. הפעל מחדש את הבוט")
        print("3. בדוק עם: python test_posting_real.py")
    else:
        print("⚠️ חלק מהמיגרציות נכשלו - בדוק את הדו\"ח")
    
    print(f"\n📄 דו\"ח מפורט: migration_report.txt")

if __name__ == "__main__":
    asyncio.run(main())
