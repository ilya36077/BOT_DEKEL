#!/usr/bin/env python3
"""
כלי לאבחון ותיקון בעיות פרסום
Fix Posting Issues - Diagnostic and Repair Tool
"""

import asyncio
import logging
import os
from datetime import datetime
from telegram import Bot
from telegram.error import TelegramError
from settings import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class PostingIssuesFixer:
    def __init__(self):
        self.bot = Bot(token=settings.TELEGRAM_TOKEN)
        self.issues_found = []
        self.fixes_applied = []
        
    async def diagnose_all_issues(self):
        """אבחון כל הבעיות בפרסום"""
        logger.info("🔍 מתחיל אבחון מקיף של בעיות הפרסום...")
        
        # 1. בדיקת הגדרות בסיסיות
        await self._check_basic_configuration()
        
        # 2. בדיקת קבוצות טלגרם
        await self._check_telegram_groups()
        
        # 3. בדיקת חיבור לאליאקספרס
        await self._check_aliexpress_connection()
        
        # 4. בדיקת מערכת AI
        await self._check_ai_system()
        
        # הצגת דו"ח מקיף
        await self._generate_diagnostic_report()
        
    async def _check_basic_configuration(self):
        """בדיקת הגדרות בסיסיות"""
        logger.info("📋 בודק הגדרות בסיסיות...")
        
        # בדיקת טוקן טלגרם
        if not settings.TELEGRAM_TOKEN:
            self.issues_found.append({
                'type': 'critical',
                'category': 'config',
                'issue': 'TELEGRAM_TOKEN לא מוגדר ב-.env',
                'fix': 'הוסף TELEGRAM_TOKEN=your_bot_token ל-.env'
            })
        else:
            try:
                me = await self.bot.get_me()
                logger.info(f"✅ הבוט מחובר: @{me.username}")
            except Exception as e:
                self.issues_found.append({
                    'type': 'critical',
                    'category': 'config',
                    'issue': f'טוקן הבוט לא תקין: {str(e)}',
                    'fix': 'בדוק את הטוקן ב-.env או צור בוט חדש ב-@BotFather'
                })
        
        # בדיקת הגדרות אליאקספרס
        if not settings.ALI_APP_KEY or not settings.ALI_APP_SECRET:
            self.issues_found.append({
                'type': 'critical',
                'category': 'config',
                'issue': 'הגדרות AliExpress חסרות',
                'fix': 'הוסף ALI_APP_KEY ו-ALI_APP_SECRET ל-.env'
            })
        
        # בדיקת הגדרות AI
        if not settings.OPENROUTER_API_KEY:
            self.issues_found.append({
                'type': 'warning',
                'category': 'config',
                'issue': 'OPENROUTER_API_KEY לא מוגדר',
                'fix': 'הוסף OPENROUTER_API_KEY ל-.env לתוכן AI מתקדם'
            })
    
    async def _check_telegram_groups(self):
        """בדיקת כל קבוצות הטלגרם"""
        logger.info("📱 בודק קבוצות טלגרם...")
        
        working_groups = []
        broken_groups = []
        missing_groups = []
        
        for category, group_id in settings.TELEGRAM_GROUPS.items():
            if not group_id:
                missing_groups.append(category)
                self.issues_found.append({
                    'type': 'error',
                    'category': 'telegram',
                    'issue': f'קבוצה {category} לא מוגדרת (אין GROUP_ID)',
                    'fix': f'הוסף GROUP_{category.upper()}=your_group_id ל-.env'
                })
                continue
            
            try:
                # ניסיון לקבל מידע על הקבוצה
                chat = await self.bot.get_chat(group_id)
                
                # בדיקת הרשאות
                bot_member = await self.bot.get_chat_member(group_id, self.bot.id)
                
                if bot_member.status in ['administrator', 'member']:
                    # בדיקת הרשאות - רק עבור administrators יש הרשאות ספציפיות
                    if bot_member.status == 'administrator':
                        can_post = getattr(bot_member, 'can_send_messages', True) and getattr(bot_member, 'can_send_photos', True)
                    else:
                        can_post = True  # members רגילים יכולים לשלוח בדרך כלל
                    
                    if can_post:
                        working_groups.append({
                            'category': category,
                            'id': group_id,
                            'title': chat.title,
                            'status': 'working'
                        })
                        logger.info(f"✅ {category}: {chat.title}")
                    else:
                        broken_groups.append({
                            'category': category,
                            'id': group_id,
                            'title': chat.title,
                            'error': 'אין הרשאות לשלוח הודעות/תמונות'
                        })
                        self.issues_found.append({
                            'type': 'error',
                            'category': 'telegram',
                            'issue': f'קבוצה {category}: אין הרשאות לשלוח תמונות',
                            'fix': f'תן לבוט הרשאות admin או הרשאות שליחת תמונות בקבוצה'
                        })
                else:
                    broken_groups.append({
                        'category': category,
                        'id': group_id,
                        'title': chat.title,
                        'error': f'סטטוס בוט: {bot_member.status}'
                    })
                    self.issues_found.append({
                        'type': 'error',
                        'category': 'telegram',
                        'issue': f'קבוצה {category}: הבוט חסום או לא חבר בקבוצה',
                        'fix': f'הוסף את הבוט לקבוצה או בטל חסימה'
                    })
                    
            except TelegramError as e:
                error_msg = str(e).lower()
                
                if 'chat not found' in error_msg:
                    broken_groups.append({
                        'category': category,
                        'id': group_id,
                        'error': 'קבוצה לא נמצאה'
                    })
                    self.issues_found.append({
                        'type': 'error',
                        'category': 'telegram',
                        'issue': f'קבוצה {category}: Chat not found (ID: {group_id})',
                        'fix': f'עדכן את ה-GROUP_ID עבור {category} או הוסף את הבוט לקבוצה'
                    })
                elif 'migrated' in error_msg:
                    # נסה לחלץ את ה-ID החדש
                    new_id = self._extract_migrated_id(str(e))
                    broken_groups.append({
                        'category': category,
                        'id': group_id,
                        'error': f'עברה מיגרציה ל-supergroup (ID חדש: {new_id})'
                    })
                    self.issues_found.append({
                        'type': 'fixable',
                        'category': 'telegram',
                        'issue': f'קבוצה {category}: עברה מיגרציה ל-supergroup',
                        'fix': f'עדכן ב-.env: GROUP_{category.upper()}={new_id}',
                        'old_id': group_id,
                        'new_id': new_id
                    })
                else:
                    broken_groups.append({
                        'category': category,
                        'id': group_id,
                        'error': str(e)
                    })
                    self.issues_found.append({
                        'type': 'error',
                        'category': 'telegram',
                        'issue': f'קבוצה {category}: {str(e)}',
                        'fix': f'בדוק את הקבוצה ואת הרשאות הבוט'
                    })
            
            # השהיה קטנה בין בדיקות
            await asyncio.sleep(0.5)
        
        # סיכום בדיקת קבוצות
        logger.info(f"📊 סיכום קבוצות: {len(working_groups)} עובדות, {len(broken_groups)} שבורות, {len(missing_groups)} חסרות")
        
        return {
            'working': working_groups,
            'broken': broken_groups,
            'missing': missing_groups
        }
    
    async def _check_aliexpress_connection(self):
        """בדיקת חיבור לאליאקספרס"""
        logger.info("🛒 בודק חיבור לאליאקספרס...")
        
        try:
            from ali_client_official import AliExpressOfficialClient
            ali_client = AliExpressOfficialClient()
            
            # ניסיון לחפש מוצרים בקטגוריה פשוטה
            products = ali_client.get_hot_deals('electronics')
            
            if products and len(products) > 0:
                logger.info(f"✅ אליאקספרס: נמצאו {len(products)} מוצרים")
            else:
                self.issues_found.append({
                    'type': 'warning',
                    'category': 'aliexpress',
                    'issue': 'לא נמצאו מוצרים בחיפוש בסיסי',
                    'fix': 'בדוק את הגדרות ה-API או הרשאות החשבון'
                })
                
        except Exception as e:
            self.issues_found.append({
                'type': 'error',
                'category': 'aliexpress',
                'issue': f'שגיאה בחיבור לאליאקספרס: {str(e)}',
                'fix': 'בדוק את ALI_APP_KEY ו-ALI_APP_SECRET ב-.env'
            })
    
    async def _check_ai_system(self):
        """בדיקת מערכת ה-AI"""
        logger.info("🤖 בודק מערכת AI...")
        
        try:
            from copy_ai import CopyGenerator
            copy_gen = CopyGenerator()
            
            # בדיקה בסיסית של יצירת תוכן
            test_product = {
                'title': 'Test Product',
                'price': 10.99,
                'original_price': 19.99,
                'discount': 45,
                'image_url': 'https://example.com/image.jpg',
                'aff_link': 'https://example.com/product'
            }
            
            caption = copy_gen.generate_template_message(test_product, 'electronics')
            
            if caption and len(caption) > 10:
                logger.info("✅ מערכת AI: עובדת תקין")
            else:
                self.issues_found.append({
                    'type': 'warning',
                    'category': 'ai',
                    'issue': 'מערכת ה-AI לא יוצרת תוכן תקין',
                    'fix': 'בדוק את OPENROUTER_API_KEY או השתמש בתבניות סטטיות'
                })
                
        except Exception as e:
            self.issues_found.append({
                'type': 'warning',
                'category': 'ai',
                'issue': f'שגיאה במערכת AI: {str(e)}',
                'fix': 'מערכת AI לא זמינה - הבוט יעבוד עם תבניות בסיסיות'
            })
    
    def _extract_migrated_id(self, error_message):
        """חילוץ ID חדש ממסר שגיאת מיגרציה"""
        import re
        match = re.search(r'migrate to chat_id (-?\d+)', error_message)
        if match:
            return match.group(1)
        return None
    
    async def _generate_diagnostic_report(self):
        """יצירת דו"ח אבחון מקיף"""
        logger.info("\n" + "="*60)
        logger.info("📋 דו\"ח אבחון בעיות פרסום")
        logger.info("="*60)
        
        if not self.issues_found:
            logger.info("🎉 לא נמצאו בעיות! המערכת עובדת תקין.")
            return
        
        # קיבוץ בעיות לפי סוג
        critical_issues = [i for i in self.issues_found if i['type'] == 'critical']
        error_issues = [i for i in self.issues_found if i['type'] == 'error']
        warning_issues = [i for i in self.issues_found if i['type'] == 'warning']
        fixable_issues = [i for i in self.issues_found if i['type'] == 'fixable']
        
        if critical_issues:
            logger.error("\n🚨 בעיות קריטיות (חייבות תיקון מיידי):")
            for i, issue in enumerate(critical_issues, 1):
                logger.error(f"  {i}. {issue['issue']}")
                logger.error(f"     💡 פתרון: {issue['fix']}")
        
        if error_issues:
            logger.error(f"\n❌ שגיאות ({len(error_issues)} נמצאו):")
            for i, issue in enumerate(error_issues, 1):
                logger.error(f"  {i}. {issue['issue']}")
                logger.error(f"     💡 פתרון: {issue['fix']}")
        
        if fixable_issues:
            logger.info(f"\n🔧 בעיות שניתן לתקן אוטומטית ({len(fixable_issues)} נמצאו):")
            for i, issue in enumerate(fixable_issues, 1):
                logger.info(f"  {i}. {issue['issue']}")
                logger.info(f"     💡 פתרון: {issue['fix']}")
        
        if warning_issues:
            logger.warning(f"\n⚠️ אזהרות ({len(warning_issues)} נמצאו):")
            for i, issue in enumerate(warning_issues, 1):
                logger.warning(f"  {i}. {issue['issue']}")
                logger.warning(f"     💡 פתרון: {issue['fix']}")
        
        # הצעת פתרונות
        logger.info("\n" + "="*60)
        logger.info("🛠️ המלצות לתיקון:")
        logger.info("="*60)
        
        if critical_issues:
            logger.info("1. ⚡ תקן בעיות קריטיות ראשון - הבוט לא יעבוד בלעדיהן")
        
        if fixable_issues:
            logger.info("2. 🔧 הרץ fix_posting_issues.py --auto-fix לתיקון אוטומטי")
        
        if error_issues:
            logger.info("3. ❌ בדוק קבוצות שבורות והוסף את הבוט שוב")
        
        if len([i for i in self.issues_found if i['category'] == 'telegram']) > 5:
            logger.info("4. 📱 השתמש ב-get_new_group_id.py לקבלת ID קבוצות חדשים")
        
        logger.info("5. 📊 הרץ את הבדיקה שוב אחרי התיקונים")
        
        # שמירת דו"ח לקובץ
        await self._save_diagnostic_report()
    
    async def _save_diagnostic_report(self):
        """שמירת דו"ח לקובץ"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"diagnostic_report_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"דו\"ח אבחון בעיות פרסום - {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
            f.write("="*80 + "\n\n")
            
            f.write(f"סה\"כ בעיות נמצאו: {len(self.issues_found)}\n\n")
            
            for issue in self.issues_found:
                f.write(f"סוג: {issue['type'].upper()}\n")
                f.write(f"קטגוריה: {issue['category']}\n")
                f.write(f"בעיה: {issue['issue']}\n")
                f.write(f"פתרון: {issue['fix']}\n")
                f.write("-" * 40 + "\n")
        
        logger.info(f"💾 דו\"ח נשמר ב: {filename}")
    
    async def auto_fix_issues(self):
        """תיקון אוטומטי של בעיות שניתן לתקן"""
        logger.info("🔧 מתחיל תיקון אוטומטי של בעיות...")
        
        # מחפש בעיות מיגרציה שניתן לתקן
        migration_fixes = [i for i in self.issues_found if i['type'] == 'fixable' and 'migrated' in i['issue'].lower()]
        
        if migration_fixes:
            logger.info(f"🔄 מתקן {len(migration_fixes)} בעיות מיגרציה...")
            await self._fix_migrations(migration_fixes)
        
        # יצירת קובץ .env מתוקן
        await self._generate_fixed_env_file()
        
        logger.info("✅ תיקון אוטומטי הושלם!")
    
    async def _fix_migrations(self, migration_fixes):
        """תיקון בעיות מיגרציה"""
        for fix in migration_fixes:
            if 'old_id' in fix and 'new_id' in fix:
                logger.info(f"🔄 מתקן מיגרציה עבור {fix['category']}: {fix['old_id']} → {fix['new_id']}")
                self.fixes_applied.append({
                    'category': fix['category'],
                    'old_id': fix['old_id'],
                    'new_id': fix['new_id'],
                    'type': 'migration'
                })
    
    async def _generate_fixed_env_file(self):
        """יצירת קובץ .env מתוקן"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"fixed_env_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"# קובץ .env מתוקן - נוצר אוטומטית ב-{datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
            f.write("# העתק את התוכן לקובץ .env שלך\n\n")
            
            f.write("# Bot Configuration\n")
            f.write("TELEGRAM_TOKEN=your_telegram_bot_token_here\n")
            f.write("ALI_APP_KEY=your_aliexpress_app_key\n")
            f.write("ALI_APP_SECRET=your_aliexpress_app_secret\n")
            f.write("OPENROUTER_API_KEY=your_openrouter_api_key\n\n")
            
            f.write("# Telegram Groups - Fixed IDs\n")
            for category, group_id in settings.TELEGRAM_GROUPS.items():
                # חיפוש תיקונים עבור הקטגוריה הזו
                fixed_id = group_id
                for fix in self.fixes_applied:
                    if fix['category'] == category and fix['type'] == 'migration':
                        fixed_id = fix['new_id']
                        break
                
                var_name = f"GROUP_{category.upper()}"
                if fixed_id:
                    f.write(f"{var_name}={fixed_id}\n")
                else:
                    f.write(f"# {var_name}=NEED_NEW_ID  # צריך להגדיר\n")
        
        logger.info(f"💾 קובץ .env מתוקן נשמר ב: {filename}")

async def main():
    """פונקציה ראשית"""
    import sys
    
    fixer = PostingIssuesFixer()
    
    if len(sys.argv) > 1 and sys.argv[1] == '--auto-fix':
        logger.info("🔧 מצב תיקון אוטומטי")
        await fixer.diagnose_all_issues()
        await fixer.auto_fix_issues()
    else:
        logger.info("🔍 מצב אבחון בלבד")
        await fixer.diagnose_all_issues()
        
        if fixer.issues_found:
            logger.info("\n💡 להרצת תיקון אוטומטי: python fix_posting_issues.py --auto-fix")

if __name__ == "__main__":
    asyncio.run(main())
