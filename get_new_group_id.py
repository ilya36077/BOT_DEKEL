#!/usr/bin/env python3
"""
Helper to get new group IDs - run this and then send a message in the target group
"""

import asyncio
import logging
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from settings import settings

# Configure logging to see chat IDs
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class GroupIDFinder:
    def __init__(self):
        self.application = Application.builder().token(settings.TELEGRAM_TOKEN).build()
        self.found_groups = set()
        
    async def message_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle any message to get group info"""
        if update.message and update.message.chat:
            chat = update.message.chat
            chat_id = chat.id
            chat_title = chat.title or "פרטי"
            chat_type = chat.type
            
            if chat_id not in self.found_groups:
                self.found_groups.add(chat_id)
                
                print(f"\n🆕 קבוצה חדשה נמצאה!")
                print(f"📋 שם: {chat_title}")
                print(f"🆔 ID: {chat_id}")
                print(f"📁 סוג: {chat_type}")
                
                # Check if this might be one of our missing groups
                if "tools" in chat_title.lower() or "כלי" in chat_title.lower():
                    print(f"🔧 ייתכן שזו קבוצת הכלים!")
                    print(f"   עדכן ב-.env: GROUP_TOOLS={chat_id}")
                
                if "fishing" in chat_title.lower() or "דייג" in chat_title.lower():
                    print(f"🎣 ייתכן שזו קבוצת הדייג!")
                    print(f"   עדכן ב-.env: GROUP_FISHING_GEAR={chat_id}")
                
                print("-" * 50)
    
    def run(self):
        """Start the bot to listen for messages"""
        print("🔍 מחפש קבוצות חדשות...")
        print("=" * 50)
        print("💡 הוראות:")
        print("1. הוסף את הבוט לקבוצות החדשות")
        print("2. שלח הודעה כלשהי בכל קבוצה")
        print("3. הבוט יציג את ה-ID של הקבוצה")
        print("4. עצור עם Ctrl+C כשתסיים")
        print("=" * 50)
        
        # Add message handler
        self.application.add_handler(MessageHandler(filters.ALL, self.message_handler))
        
        # Run the bot
        self.application.run_polling()

if __name__ == "__main__":
    finder = GroupIDFinder()
    try:
        finder.run()
    except KeyboardInterrupt:
        print("\n\n✅ סיימתי לחפש קבוצות!")
        print("🔧 עכשיו עדכן את ה-.env עם ה-ID החדשים")