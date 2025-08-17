import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from telegram.error import TelegramError
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
import atexit

from settings import settings
from ali_client_official import AliExpressOfficialClient
from copy_ai import CopyGenerator
from db import get_db, init_db, Post, Product
from scheduler import PostingScheduler
from template_renderer import template_renderer

# Configure logging for posting activities
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class UNABot:
    def __init__(self):
        self.application = Application.builder().token(settings.TELEGRAM_TOKEN).build()
        self.ali_client = AliExpressOfficialClient()
        self.copy_generator = CopyGenerator()
        self.scheduler = PostingScheduler()
        
        # Initialize database
        init_db()
        
        # Setup APScheduler for automatic posting
        self.job_scheduler = AsyncIOScheduler()
        
        # Setup handlers
        self.setup_handlers()
        
        # Setup automatic posting
        self.setup_auto_posting()
    
    def setup_handlers(self):
        """Setup bot command handlers"""
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("test", self.test_command))
        self.application.add_handler(CommandHandler("stats", self.stats_command))
        self.application.add_handler(CommandHandler("post", self.post_command))
        self.application.add_handler(CommandHandler("postall", self.postall_command))
        self.application.add_handler(CommandHandler("categories", self.categories_command))
        self.application.add_handler(CommandHandler("auto_start", self.auto_start_command))
        self.application.add_handler(CommandHandler("auto_stop", self.auto_stop_command))
        self.application.add_handler(CommandHandler("auto_status", self.auto_status_command))
        self.application.add_handler(CallbackQueryHandler(self.button_callback))
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        welcome_message = f"""
🤖 ברוכים הבאים ל-{settings.BOT_NAME}!

אני בוט אוטומטי שמחפש דילים חמים באליאקספרס ומפרסם אותם ב-19 קבוצות טלגרם שונות.

📊 **סטטיסטיקות:**
• 19 קטגוריות שונות
• פוסט אוטומטי כל 15 דקות ⏰
• בדיקות A/B לשיפור ביצועים
• הודעות בעברית ואנגלית מותאמות אישית

🔧 **פקודות עיקריות:**
/help - עזרה מלאה
/auto_start - הפעלת פוסט אוטומטי 🚀
/auto_status - בדיקת מצב
/postall - פרסום ידני לכל הקבוצות
/post - פרסום לקטגוריה ספציפית

🤖 השתמש ב-/auto_start כדי להתחיל!
        """
        
        await update.message.reply_text(welcome_message)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_text = """
📚 **עזרה - פקודות זמינות:**

**📋 פקודות בסיסיות:**
/start - הודעת פתיחה
/help - הצגת עזרה זו
/test - בדיקת מוצר לדוגמה
/stats - הצגת סטטיסטיקות ביצועים
/categories - רשימת כל הקטגוריות

**📤 פקודות פרסום:**
/post - פרסום ידני לקטגוריה ספציפית
/postall - פרסום לכל 19 הקבוצות בבת אחת 🚀

**🤖 פקודות פוסט אוטומטי:**
/auto_start - הפעלת פוסט אוטומטי (כל 15 דקות)
/auto_stop - עצירת פוסט אוטומטי
/auto_status - בדיקת מצב פוסט אוטומטי

🔧 **פונקציונליות:**
• הבוט מחפש מוצר מכל קטגוריה ושולח לקבוצה המתאימה
• כל מוצר מקבל 2 גרסאות של הודעה (A/B)
• הבוט לומד איזו גרסה עובדת טוב יותר
• כל ההודעות נכתבות בעברית עם מחירים בשקלים
• תמונות מוצרים נשלחות אוטומטית
• הקישורים מקוצרים אוטומטית

📊 **19 קטגוריות נתמכות:**
בית חכם, אביזרים לנייד, ציוד טקטי, עולם חיות, כושר ובריאות, מתנות, ציוד לטיולים, ציוד ללימודים, משחקים וצעצועים, צניעות ויופי, גיימינג ולמחשב, כלי עבודה, איפור לנשים, משרד ובית, אופנה לגברים, מבצעים בעברית, מבצעים באנגלית, מבצעים סודיים, ציוד דיגיטלי
        """
        
        await update.message.reply_text(help_text)
    
    async def test_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /test command - test product generation"""
        try:
            await update.message.reply_text("🔍 מחפש מוצר לדוגמה...")
            
            # Get a test product from electronics category
            products = self.ali_client.get_hot_deals('electronics')
            
            if not products:
                await update.message.reply_text("❌ לא נמצאו מוצרים לבדיקה")
                return
            
            product = products[0]
            
            # Generate caption variants
            caption_variants = self.copy_generator.generate_caption_variants(product, 'electronics')
            
            # Create test message
            test_message = f"""
🧪 **בדיקת מוצר לדוגמה:**

📦 **מוצר:** {product['title']}
💰 **מחיר:** ${product['price']} (במקום ${product['original_price']})
🎯 **הנחה:** {product['discount']}%

📝 **גרסה A (דחיפות):**
{caption_variants['A']}

📝 **גרסה B (ערך):**
{caption_variants['B']}

🔗 **קישור מקוצר:** {self.copy_generator.shorten_aliexpress_link(product['aff_link'])}
            """
            
            await update.message.reply_text(test_message)
            
        except Exception as e:
            logger.error(f"Error in test command: {str(e)}")
            await update.message.reply_text(f"❌ שגיאה בבדיקה: {str(e)}")
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /stats command - show performance statistics"""
        try:
            db = next(get_db())
            
            # Get basic stats
            total_posts = db.query(Post).count()
            total_products = db.query(Product).count()
            
            # Get performance by variant
            variant_a_posts = db.query(Post).filter(Post.variant == 'A').count()
            variant_b_posts = db.query(Post).filter(Post.variant == 'B').count()
            
            stats_message = f"""
📊 **סטטיסטיקות {settings.BOT_NAME}:**

📈 **כללי:**
• סה"כ פוסטים: {total_posts}
• סה"כ מוצרים: {total_products}

🎯 **בדיקות A/B:**
• גרסה A: {variant_a_posts} פוסטים
• גרסה B: {variant_b_posts} פוסטים

🔄 **סטטוס:**
• פוסטים אוטומטיים: פעיל
• תדירות: כל {settings.POSTING_INTERVAL_MINUTES} דקות
• קטגוריות פעילות: {len([g for g in settings.TELEGRAM_GROUPS.values() if g])}/18
            """
            
            await update.message.reply_text(stats_message)
            
        except Exception as e:
            logger.error(f"Error in stats command: {str(e)}")
            await update.message.reply_text(f"❌ שגיאה בטעינת סטטיסטיקות: {str(e)}")
    
    async def postall_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /postall command - post to all 19 groups with live feedback"""
        try:
            user_id = update.effective_user.id if update.effective_user else "Unknown"
            logger.info(f"📤 פרסום לכל הקבוצות - בקשה מהמשתמש {user_id}")
            
            # Determine the chat to reply to (message or callback query)
            if update.callback_query:
                reply_func = update.callback_query.message.reply_text
            else:
                reply_func = update.message.reply_text
            
            await reply_func("🚀 מתחיל פרסום לכל 19 הקבוצות...")
            await reply_func("⏳ אקבל עדכון על כל קבוצה...")
            logger.info("🚀 מתחיל פרסום אוטומטי לכל הקבוצות")
            
            # Create feedback callback for live updates
            async def feedback_callback(message):
                try:
                    await reply_func(message)
                except Exception as feedback_error:
                    logger.warning(f"Failed to send feedback: {feedback_error}")
            
            # Use the scheduler to post to all groups with feedback
            results = await self.scheduler.post_to_all_groups(feedback_callback)
            
            # Final detailed summary (already sent by scheduler, but log it)
            successful_count = len(results.get('successful', []))
            failed_count = len(results.get('failed', []))
            skipped_count = len(results.get('skipped', []))
            
            logger.info(f"✅ פרסום הושלם: {successful_count} הצליחו, {failed_count} נכשלו, {skipped_count} דולגו")
            
            # Log details about failed posts
            if results.get('failed'):
                for failed in results['failed']:
                    logger.warning(f"❌ פרסום נכשל לקבוצה {failed.get('group', 'unknown')}: {failed.get('error', 'unknown error')}")
            
        except Exception as e:
            logger.error(f"💥 שגיאה חמורה בפרסום לכל הקבוצות: {str(e)}")
            # Handle error reply properly
            if update.callback_query:
                await update.callback_query.message.reply_text(f"❌ שגיאה כללית בפרסום: {str(e)}")
            else:
                await update.message.reply_text(f"❌ שגיאה כללית בפרסום: {str(e)}")
    
    async def post_to_category(self, category: str, update: Update):
        """Post to a specific category"""
        try:
            user_id = update.effective_user.id if update.effective_user else "Unknown"
            logger.info(f"📤 פרסום לקטגוריה {category} - בקשה מהמשתמש {user_id}")
            
            # Determine the chat to reply to (message or callback query)
            if update.callback_query:
                chat = update.callback_query.message.chat
                reply_func = update.callback_query.message.reply_text
                reply_photo_func = update.callback_query.message.reply_photo
            else:
                chat = update.message.chat
                reply_func = update.message.reply_text
                reply_photo_func = update.message.reply_photo
            
            await reply_func(f"🔍 מחפש דילים בקטגוריית {category}...")
            logger.info(f"🔍 מחפש מוצרים בקטגוריית {category}")
            
            products = self.ali_client.get_hot_deals(category)
            
            if not products:
                logger.warning(f"⚠️ לא נמצאו מוצרים בקטגוריית {category}")
                await reply_func(f"❌ לא נמצאו מוצרים בקטגוריית {category}")
                return
            
            logger.info(f"✅ נמצאו {len(products)} מוצרים בקטגוריית {category}")
            
            product = self.scheduler._select_best_product_for_category(products, category)
            logger.info(f"🎯 נבחר מוצר: {product.get('title', 'Unknown')[:50]}... במחיר ${product.get('price', 'N/A')}")
            
            # Generate caption
            caption_variants = self.copy_generator.generate_caption_variants(product, category)
            caption = caption_variants['A']  # Use variant A for manual posts
            # Append a real shortened link to the caption
            raw_link = (
                product.get('aff_link')
                or product.get('promotion_link')
                or product.get('affiliate_url')
                or product.get('product_detail_url')
                or ''
            )
            if raw_link:
                short_link = template_renderer.generate_short_link(raw_link)
                caption = f"{caption}\n\n👉 {short_link}"
            logger.info(f"📝 נוצר תוכן פרסום לקטגוריית {category} (גרסה A)")
            
            # No inline button: show short link in caption itself
            reply_markup = None
            
            # Send to user
            await reply_photo_func(
                photo=product['image_url'],
                caption=caption,
                reply_markup=reply_markup
            )
            logger.info(f"✅ פרסום ידני הושלם בהצלחה לקטגוריית {category}")
            
        except Exception as e:
            logger.error(f"💥 שגיאה בפרסום לקטגוריית {category}: {str(e)}")
            # Handle error reply properly
            if update.callback_query:
                await update.callback_query.message.reply_text(f"❌ שגיאה בפרסום: {str(e)}")
            else:
                await update.message.reply_text(f"❌ שגיאה בפרסום: {str(e)}")
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle button callbacks"""
        query = update.callback_query
        await query.answer()
        
        slug = query.data
        if slug not in settings.TELEGRAM_GROUPS:
            await query.message.reply_text("❌ קטגוריה לא מוכרת. השתמש ב-slug תקין.")
            return
        await self.post_to_category(slug, update)
    
    async def _scheduled_post(self, context):
        """Scheduled posting callback for job queue"""
        await self.scheduler.post_to_all_groups()
    
    def setup_auto_posting(self):
        """Setup automatic posting every 15 minutes"""
        try:
            # Add job to post to all groups every 15 minutes
            self.job_scheduler.add_job(
                func=self.auto_postall_job,
                trigger=IntervalTrigger(minutes=15),
                id='auto_postall',
                name='Auto PostAll Job',
                replace_existing=True
            )
            logger.info("🕐 Automatic posting scheduled every 15 minutes")
        except Exception as e:
            logger.error(f"Error setting up auto posting: {str(e)}")
    
    async def auto_postall_job(self):
        """Automatic postall job that runs every 15 minutes"""
        try:
            logger.info("⏰ מתחיל פרסום אוטומטי מתוזמן...")
            
            # Get all categories from settings
            categories = list(settings.TELEGRAM_GROUPS.keys())
            
            # Run postall for all categories
            results = await self.scheduler.post_to_all_groups(
                feedback_callback=self.auto_feedback_callback
            )
            
            # Log results
            successful_count = len(results.get('successful', []))
            failed_count = len(results.get('failed', []))
            total_groups = len(settings.TELEGRAM_GROUPS)
            
            logger.info(f"✅ פרסום אוטומטי הושלם: {successful_count}/{total_groups} קבוצות, {failed_count} כשלונות")
            
            # Log performance metrics
            success_rate = (successful_count / total_groups * 100) if total_groups > 0 else 0
            logger.info(f"📊 שיעור הצלחה: {success_rate:.1f}%")
            
        except Exception as e:
            logger.error(f"💥 שגיאה חמורה בפרסום האוטומטי: {str(e)}")
    
    async def auto_feedback_callback(self, message):
        """Feedback callback for automatic posting (logs only)"""
        logger.info(f"Auto-posting: {message}")
    
    async def auto_start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start automatic posting"""
        try:
            user_id = update.effective_user.id if update.effective_user else "Unknown"
            if not self.job_scheduler.running:
                self.job_scheduler.start()
                await update.message.reply_text(
                    "🚀 **פוסט אוטומטי הופעל!**\n\n"
                    "הבוט יפרסם כעת אוטומטית כל 15 דקות לכל הקבוצות.\n"
                    "השתמש ב-/auto_stop כדי לעצור."
                )
                logger.info(f"✅ פרסום אוטומטי הופעל על ידי משתמש {user_id}")
            else:
                logger.warning(f"⚠️ ניסיון להפעיל פרסום אוטומטי שכבר פועל על ידי משתמש {user_id}")
                await update.message.reply_text("⚠️ פוסט אוטומטי כבר פועל!")
        except Exception as e:
            await update.message.reply_text(f"❌ שגיאה בהפעלת פוסט אוטומטי: {str(e)}")
            logger.error(f"Error starting auto posting: {str(e)}")
    
    async def auto_stop_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Stop automatic posting"""
        try:
            user_id = update.effective_user.id if update.effective_user else "Unknown"
            if self.job_scheduler.running:
                self.job_scheduler.shutdown(wait=False)
                await update.message.reply_text(
                    "⏹️ **פוסט אוטומטי הופסק!**\n\n"
                    "הבוט לא יפרסם יותר אוטומטית.\n"
                    "השתמש ב-/auto_start כדי להפעיל שוב."
                )
                logger.info(f"🛑 פרסום אוטומטי הופסק על ידי משתמש {user_id}")
            else:
                logger.warning(f"⚠️ ניסיון לעצור פרסום אוטומטי שלא פועל על ידי משתמש {user_id}")
                await update.message.reply_text("⚠️ פוסט אוטומטי לא פועל כרגע!")
        except Exception as e:
            await update.message.reply_text(f"❌ שגיאה בעצירת פוסט אוטומטי: {str(e)}")
            logger.error(f"Error stopping auto posting: {str(e)}")
    
    async def auto_status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Check automatic posting status"""
        try:
            is_running = self.job_scheduler.running
            status = "🟢 פועל" if is_running else "🔴 לא פועל"
            
            # Get next run time if running
            next_run = "לא זמין"
            if is_running:
                jobs = self.job_scheduler.get_jobs()
                for job in jobs:
                    if job.id == 'auto_postall':
                        next_run = job.next_run_time.strftime("%H:%M:%S") if job.next_run_time else "לא זמין"
                        break
            
            await update.message.reply_text(
                f"📊 **סטטוס פוסט אוטומטי:**\n\n"
                f"🔄 מצב: {status}\n"
                f"⏰ תדירות: כל 15 דקות\n"
                f"⏭️ הפעלה הבאה: {next_run}\n\n"
                f"💡 **פקודות זמינות:**\n"
                f"• /auto_start - הפעלת פוסט אוטומטי\n"
                f"• /auto_stop - עצירת פוסט אוטומטי\n"
                f"• /auto_status - בדיקת מצב"
            )
        except Exception as e:
            await update.message.reply_text(f"❌ שגיאה בבדיקת סטטוס: {str(e)}")
            logger.error(f"Error checking auto posting status: {str(e)}")
    
    async def categories_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /categories command - show all categories"""
        categories_text = "📂 **קטגוריות נתמכות:**\n\n"
        
        for i, (category, group_id) in enumerate(settings.TELEGRAM_GROUPS.items(), 1):
            status = "✅" if group_id else "❌"
            hebrew_name = self.copy_generator._get_category_hebrew(category)
            categories_text += f"{i}. {status} {hebrew_name} ({category})\n"
        
        categories_text += f'\nסה"כ: {len([g for g in settings.TELEGRAM_GROUPS.values() if g])}/18 קטגוריות פעילות'
        
        await update.message.reply_text(categories_text)
    
    async def post_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /post command - manual posting"""
        if not context.args:
            # Show category selection
            keyboard = []
            for category, group_id in settings.TELEGRAM_GROUPS.items():
                if group_id:
                    hebrew_name = self.copy_generator._get_category_hebrew(category)
                    keyboard.append([InlineKeyboardButton(
                        hebrew_name,
                        callback_data=category
                    )])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(
                "📤 בחר קטגוריה לפרסום ידני:",
                reply_markup=reply_markup
            )
        else:
            # Direct posting to specified category
            category = context.args[0]
            if category in settings.TELEGRAM_GROUPS:
                await self.post_to_category(category, update)
            else:
                await update.message.reply_text(f"❌ קטגוריה '{category}' לא קיימת")
    
    def setup(self):
        """Set up the bot"""
        logger.info(f"🤖 מפעיל את {settings.BOT_NAME}...")
        logger.info(f"📊 מוגדרות {len([g for g in settings.TELEGRAM_GROUPS.values() if g])}/{len(settings.TELEGRAM_GROUPS)} קבוצות טלגרם")
        
        # Initialize the database
        init_db()
        
        # Note: Automatic scheduling disabled to avoid event loop conflicts
        # Use /post command for manual posting
        logger.info("✅ הבוט מוכן לפרסום ידני ואוטומטי")
        logger.info("💡 השתמש ב-/auto_start כדי להפעיל פרסום אוטומטי")

async def main():
    """Main function"""
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create and run bot
    bot = UNABot()
    await bot.run()

if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create and run bot
    bot = UNABot()
    bot.setup()
    bot.application.run_polling()