#!/usr/bin/env python3
"""
Test script for posting logs - generates sample posting activity logs
Run this to test the new posting logs filtering in the dashboard
"""

import asyncio
import logging
import time
import random
from datetime import datetime

# Configure logging to match health monitor
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Create posting-related loggers
scheduler_logger = logging.getLogger('scheduler')
bot_logger = logging.getLogger('bot')
ali_logger = logging.getLogger('ali_client_official')
health_logger = logging.getLogger('health_monitor')

async def simulate_posting_activity():
    """Simulate realistic posting activity with various logs"""
    
    print("🧪 מדמה פעילות פרסום לבדיקת הלוגים...")
    
    categories = [
        'smarthome', 'phone_accessories', 'tactical', 'pets', 'fitness',
        'gifts', 'outdoor_gear', 'study', 'toys', 'modesty_beauty',
        'gaming', 'tools', 'makeup', 'office_home', 'mens_clothing'
    ]
    
    # Simulate automatic posting start
    scheduler_logger.info("⏰ מתחיל פרסום אוטומטי מתוזמן...")
    bot_logger.info("✅ פרסום אוטומטי הופעל על ידי משתמש 123456789")
    
    await asyncio.sleep(1)
    
    # Simulate posting cycle
    scheduler_logger.info("🚀 מתחיל פרסום מתוזמן ל-17 קבוצות טלגרם")
    
    for i, category in enumerate(categories[:10], 1):  # Simulate 10 categories
        await asyncio.sleep(0.5)
        
        # Search for products
        ali_logger.info(f"🔍 מחפש מוצרים בקטגוריה {category}...")
        await asyncio.sleep(0.2)
        
        # Simulate different outcomes
        outcome = random.choices(
            ['success', 'no_products', 'telegram_error', 'general_error'],
            weights=[70, 15, 10, 5]
        )[0]
        
        if outcome == 'success':
            product_count = random.randint(5, 25)
            ali_logger.info(f"✅ נמצאו {product_count} מוצרים בקטגוריה {category}")
            
            # Product selection
            products = [
                "Wireless Bluetooth Earbuds",
                "Smart Home Security Camera", 
                "Tactical LED Flashlight",
                "Pet Food Bowl Set",
                "Fitness Resistance Bands"
            ]
            selected_product = random.choice(products)
            price = round(random.uniform(9.99, 89.99), 2)
            
            scheduler_logger.info(f"🎯 נבחר מוצר: {selected_product}... במחיר ${price}")
            scheduler_logger.info(f"📝 יוצר תוכן פרסום לקטגוריה {category}...")
            scheduler_logger.info(f"📄 נבחרה גרסת תוכן {'A' if random.random() > 0.5 else 'B'} לקטגוריה {category}")
            
            # Posting
            group_id = f"-{random.randint(1000000000, 9999999999)}"
            scheduler_logger.info(f"📤 מעבד פרסום לקטגוריה {category} (ID: {group_id})")
            scheduler_logger.info(f"📤 שולח הודעה לקבוצה {group_id} (קטגוריה: {category})...")
            
            message_id = random.randint(1000, 9999)
            scheduler_logger.info(f"✅ הודעה נשלחה בהצלחה לקבוצה {group_id} - Message ID: {message_id}")
            scheduler_logger.info(f"🎉 פרסום הושלם בהצלחה לקטגוריה {category}: {selected_product}...")
            bot_logger.info(f"✅ פרסום הצליח לקטגוריה {category}: {selected_product[:50]}...")
            
        elif outcome == 'no_products':
            ali_logger.warning(f"⚠️ לא נמצאו מוצרים זמינים בקטגוריה {category}")
            scheduler_logger.warning(f"⚠️ לא נמצא מוצר מתאים לפרסום בקטגוריה {category}")
            
        elif outcome == 'telegram_error':
            group_id = f"-{random.randint(1000000000, 9999999999)}"
            ali_logger.info(f"✅ נמצאו {random.randint(5, 15)} מוצרים בקטגוריה {category}")
            scheduler_logger.info(f"📤 מעבד פרסום לקטגוריה {category} (ID: {group_id})")
            
            telegram_errors = [
                "Chat not found",
                "Bot was blocked by the user", 
                "Not enough rights to send photos",
                "Group migrated to supergroup"
            ]
            error = random.choice(telegram_errors)
            scheduler_logger.error(f"📱 שגיאת טלגרם בקטגוריה {category} (קבוצה: {group_id}): {error}")
            bot_logger.error(f"❌ פרסום נכשל לקטגוריה {category}: {error}")
            
        elif outcome == 'general_error':
            scheduler_logger.error(f"💥 שגיאה כללית בקטגוריה {category} (קבוצה: -{random.randint(1000000000, 9999999999)}): Connection timeout")
            bot_logger.error(f"💥 שגיאה חמורה בפרסום לקטגוריה {category}: Connection timeout")
        
        print(f"  {i:2d}. {category}: {outcome}")
    
    # Final summary
    await asyncio.sleep(1)
    successful = sum(1 for cat in categories[:10] if random.random() > 0.3)
    failed = 10 - successful
    success_rate = (successful / 10) * 100
    
    scheduler_logger.info(f"📊 פרסום הושלם: {successful} הצליחו, {failed} נכשלו, 0 דולגו (שיעור הצלחה: {success_rate:.1f}%)")
    bot_logger.info(f"✅ פרסום אוטומטי הושלם: {successful}/17 קבוצות, {failed} כשלונות")
    bot_logger.info(f"📈 שיעור הצלחה: {success_rate:.1f}%")
    
    # Add some health checks
    await asyncio.sleep(2)
    health_logger.info("🏥 Starting Telegram health check...")
    health_logger.info("Telegram health check completed successfully in 245.67ms")
    
    health_logger.info("🏥 Starting AliExpress health check...")
    health_logger.info("AliExpress health check completed successfully in 1234.56ms")
    
    health_logger.info("📊 Health check completed: 4/4 services healthy")
    
    print(f"\n✅ סימולציית פרסום הושלמה!")
    print("💡 עכשיו תוכל לראות את הלוגים החדשים ב-Health Dashboard")
    print("🔍 השתמש בפילטר 'פרסום' כדי לראות רק לוגי פרסום")

async def simulate_manual_posting():
    """Simulate manual posting activity"""
    
    print("\n🖱️ מדמה פרסום ידני...")
    
    categories = ['gaming', 'tools', 'makeup']
    
    for category in categories:
        await asyncio.sleep(1)
        
        user_id = random.randint(100000000, 999999999)
        bot_logger.info(f"📤 פרסום לקטגוריה {category} - בקשה מהמשתמש {user_id}")
        bot_logger.info(f"🔍 מחפש מוצרים בקטגוריה {category}")
        
        ali_logger.info(f"🔍 מחפש מוצרים בקטגוריה {category}...")
        
        if random.random() > 0.2:  # 80% success rate for manual
            product_count = random.randint(3, 15)
            ali_logger.info(f"✅ נמצאו {product_count} מוצרים בקטגוריה {category}")
            
            product = f"Premium {category.title()} Product"
            price = round(random.uniform(15.99, 129.99), 2)
            
            bot_logger.info(f"🎯 נבחר מוצר: {product}... במחיר ${price}")
            bot_logger.info(f"📝 נוצר תוכן פרסום לקטגוריה {category} (גרסה A)")
            bot_logger.info(f"✅ פרסום ידני הושלם בהצלחה לקטגוריה {category}")
        else:
            ali_logger.warning(f"⚠️ לא נמצאו מוצרים בקטגוריה {category}")
            bot_logger.error(f"💥 שגיאה בפרסום לקטגוריה {category}: No products found")
        
        print(f"  Manual posting to {category}: {'✅' if random.random() > 0.2 else '❌'}")

if __name__ == "__main__":
    async def main():
        await simulate_posting_activity()
        await simulate_manual_posting()
        
        print("\n🎯 הלוגים נוצרו בהצלחה!")
        print("📊 פתח את Health Dashboard ב: http://localhost:8000")
        print("🔍 השתמש בפילטרים החדשים:")
        print("   • 📤 פרסום - לראות כל פעילות הפרסום")
        print("   • ❌ שגיאות פרסום - לראות רק בעיות בפרסום")
        print("   • 🏥 בריאות מערכת - לראות בדיקות בריאות")
    
    asyncio.run(main())
