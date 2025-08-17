#!/usr/bin/env python3
"""
Enhanced Group ID Checker - Finds and organizes all Telegram group IDs
After groups change their IDs, run this script to collect all new IDs
"""

import asyncio
import logging
from datetime import datetime
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from telegram.error import TelegramError
from settings import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class GroupIDCollector:
    def __init__(self):
        self.application = Application.builder().token(settings.TELEGRAM_TOKEN).build()
        self.found_groups = {}
        self.expected_groups = {
            'smarthome': 'בית חכם',
            'phone_accessories': 'אביזרים לנייד',
            'tactical': 'ציוד טקטי',
            'pets': 'עולם חיות',
            'fitness': 'כושר ובריאות',
            'gifts': 'מתנות',
            'outdoor_gear': 'ציוד לטיולים',
            'study': 'ציוד ללימודים',
            'toys': 'משחקים וצעצועים',
            'modesty_beauty': 'צניעות ויופי',
            'gaming': 'גיימינג',
            'tools': 'כלי עבודה',
            'makeup': 'איפור לנשים',
            'office_home': 'משרד ובית',
            'mens_clothing': 'אופנה לגברים',
            'deals_heb': 'מבצעים בעברית',
            'deals_en': 'מבצעים באנגלית',
            'secret_deals': 'מבצעים סודיים',
            'fishing_gear': 'ציוד דיגיטלי'
        }
        
    async def message_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle any message to collect group info"""
        if update.message and update.message.chat:
            chat = update.message.chat
            chat_id = chat.id
            chat_title = chat.title or "פרטי"
            chat_type = chat.type
            chat_username = chat.username or "ללא username"
            
            # Only process group chats
            if chat_type in ['group', 'supergroup']:
                if chat_id not in self.found_groups:
                    self.found_groups[chat_id] = {
                        'title': chat_title,
                        'type': chat_type,
                        'username': chat_username,
                        'timestamp': datetime.now().strftime("%H:%M:%S")
                    }
                    
                    print(f"\n🆕 קבוצה חדשה נמצאה!")
                    print(f"📋 שם: {chat_title}")
                    print(f"🆔 ID: {chat_id}")
                    print(f"📁 סוג: {chat_type}")
                    print(f"👤 Username: @{chat_username}")
                    print(f"🕐 זמן: {self.found_groups[chat_id]['timestamp']}")
                    
                    # Try to match with expected groups
                    suggested_category = self.suggest_category(chat_title)
                    if suggested_category:
                        print(f"💡 ייתכן שזו קבוצת: {suggested_category}")
                    
                    print("-" * 60)
    
    def suggest_category(self, chat_title: str) -> str:
        """Suggest which category this group might belong to"""
        title_lower = chat_title.lower()
        
        # Hebrew keyword matching
        keyword_mapping = {
            'בית': 'smarthome',
            'חכם': 'smarthome',
            'smart': 'smarthome',
            'נייד': 'phone_accessories',
            'פלאפון': 'phone_accessories',
            'אביזר': 'phone_accessories',
            'טקטי': 'tactical',
            'tactical': 'tactical',
            'חיות': 'pets',
            'כלב': 'pets',
            'חתול': 'pets',
            'כושר': 'fitness',
            'בריאות': 'fitness',
            'fitness': 'fitness',
            'מתנות': 'gifts',
            'מתנה': 'gifts',
            'gift': 'gifts',
            'טיול': 'outdoor_gear',
            'outdoor': 'outdoor_gear',
            'קמפינג': 'outdoor_gear',
            'לימוד': 'study',
            'לימודים': 'study',
            'ספר': 'study',
            'משחק': 'toys',
            'צעצוע': 'toys',
            'toy': 'toys',
            'צניעות': 'modesty_beauty',
            'יופי': 'modesty_beauty',
            'beauty': 'modesty_beauty',
            'גיימינג': 'gaming',
            'gaming': 'gaming',
            'משחק': 'gaming',
            'כלי': 'tools',
            'tool': 'tools',
            'עבודה': 'tools',
            'איפור': 'makeup',
            'makeup': 'makeup',
            'קוסמטיק': 'makeup',
            'משרד': 'office_home',
            'office': 'office_home',
            'בית': 'office_home',
            'גברים': 'mens_clothing',
            'אופנה': 'mens_clothing',
            'בגדים': 'mens_clothing',
            'מבצע': 'deals_heb',
            'דיל': 'deals_heb',
            'הנחה': 'deals_heb',
            'deal': 'deals_en',
            'sale': 'deals_en',
            'discount': 'deals_en',
            'סודי': 'secret_deals',
            'secret': 'secret_deals',
            'דייג': 'fishing_gear',
            'fishing': 'fishing_gear',
            'דיגיטלי': 'fishing_gear'
        }
        
        for keyword, category in keyword_mapping.items():
            if keyword in title_lower:
                hebrew_name = self.expected_groups.get(category, category)
                return f"{hebrew_name} ({category})"
        
        return None
    
    def generate_env_output(self):
        """Generate environment file content with collected IDs"""
        output_lines = []
        output_lines.append("# ========================================")
        output_lines.append("# Telegram Groups - Updated IDs")
        output_lines.append(f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        output_lines.append("# ========================================")
        output_lines.append("")
        
        # Sort groups by ID for consistent output
        sorted_groups = sorted(self.found_groups.items())
        
        for chat_id, info in sorted_groups:
            title = info['title']
            chat_type = info['type']
            timestamp = info['timestamp']
            
            # Try to suggest env variable name
            suggested = self.suggest_category(title)
            if suggested:
                category_part = suggested.split('(')[1].replace(')', '') if '(' in suggested else 'UNKNOWN'
                env_var = f"GROUP_{category_part.upper()}"
            else:
                # Create a generic name based on title
                clean_title = ''.join(c for c in title if c.isalnum() or c in ' _').strip()
                env_var = f"GROUP_{clean_title.replace(' ', '_').upper()}"
            
            output_lines.append(f"# {title} ({chat_type}) - Found at {timestamp}")
            output_lines.append(f"{env_var}={chat_id}")
            output_lines.append("")
        
        return '\n'.join(output_lines)
    
    def display_summary(self):
        """Display a summary of found groups"""
        print("\n" + "=" * 80)
        print("📊 סיכום הקבוצות שנמצאו")
        print("=" * 80)
        
        if not self.found_groups:
            print("❌ לא נמצאו קבוצות. ודא שהבוט נוסף לקבוצות ושלחת הודעות.")
            return
        
        print(f"✅ נמצאו {len(self.found_groups)} קבוצות:")
        print()
        
        for i, (chat_id, info) in enumerate(sorted(self.found_groups.items()), 1):
            title = info['title']
            chat_type = info['type']
            timestamp = info['timestamp']
            
            print(f"{i:2d}. {title}")
            print(f"    🆔 ID: {chat_id}")
            print(f"    📁 סוג: {chat_type}")
            print(f"    🕐 נמצא: {timestamp}")
            
            suggested = self.suggest_category(title)
            if suggested:
                print(f"    💡 הצעה: {suggested}")
            print()
        
        print("=" * 80)
        print("📝 הקובץ 'new_group_ids_for_env.txt' נוצר עם התבנית ל-.env")
        print("💡 העתק את התוכן לקובץ ה-.env שלך")
        print("=" * 80)
    
    async def test_existing_groups(self):
        """Test accessibility of existing groups from settings"""
        print("\n🔍 בודק נגישות של קבוצות קיימות...")
        print("-" * 60)
        
        accessible_groups = []
        inaccessible_groups = []
        
        for category, group_id in settings.TELEGRAM_GROUPS.items():
            if not group_id:
                inaccessible_groups.append((category, "לא מוגדר"))
                continue
                
            try:
                chat = await self.application.bot.get_chat(group_id)
                accessible_groups.append((category, group_id, chat.title))
                print(f"✅ {category}: {chat.title} ({group_id})")
            except TelegramError as e:
                inaccessible_groups.append((category, str(e)))
                print(f"❌ {category}: {str(e)} ({group_id})")
        
        print(f"\n📊 סיכום: {len(accessible_groups)} נגישות, {len(inaccessible_groups)} לא נגישות")
        
        if inaccessible_groups:
            print("\n⚠️  קבוצות שצריכות עדכון:")
            for category, error in inaccessible_groups:
                hebrew_name = self.expected_groups.get(category, category)
                print(f"   • {hebrew_name} ({category}): {error}")
        
        return accessible_groups, inaccessible_groups
    
    def run(self):
        """Start the group ID collection process"""
        print("🔍 אוסף מזהי קבוצות חדשים...")
        print("=" * 80)
        print("💡 הוראות:")
        print("1. ודא שהבוט נוסף לכל הקבוצות החדשות")
        print("2. שלח הודעה כלשהי בכל קבוצה (אפילו 'היי')")
        print("3. הבוט יציג את פרטי הקבוצה בזמן אמת")
        print("4. לחץ Ctrl+C כשתסיים לאסוף את כל הקבוצות")
        print("5. הבוט ייצור קובץ עם התבנית ל-.env")
        print("=" * 80)
        print("🚀 מתחיל לאסוף...")
        
        # Add message handler
        self.application.add_handler(MessageHandler(filters.ALL, self.message_handler))
        
        # Run the bot
        try:
            # First test existing groups
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.test_existing_groups())
            loop.close()
            
            print("\n🎯 עכשיו שלח הודעות בקבוצות החדשות...")
            
            # Then start listening for new messages
            self.application.run_polling()
        except KeyboardInterrupt:
            print("\n\n✅ סיום איסוף קבוצות!")
            
            # Display summary
            self.display_summary()
            
            # Generate env file
            env_content = self.generate_env_output()
            with open('new_group_ids_for_env.txt', 'w', encoding='utf-8') as f:
                f.write(env_content)
            
            print("📁 נוצר קובץ: new_group_ids_for_env.txt")

if __name__ == "__main__":
    collector = GroupIDCollector()
    try:
        collector.run()
    except Exception as e:
        print(f"\n❌ שגיאה: {str(e)}")
        print("💡 ודא שה-TELEGRAM_TOKEN מוגדר נכון ב-.env")
