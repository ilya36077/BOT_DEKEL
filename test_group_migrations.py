#!/usr/bin/env python3
"""
Test script for group migration detection
Simulates the group migration errors you're seeing
"""

import logging
import time
import random
from datetime import datetime

# Configure logging to match scheduler
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

scheduler_logger = logging.getLogger('scheduler')

def simulate_group_migrations():
    """Simulate group migration errors like the one you showed"""
    
    print("🧪 מדמה שגיאות מיגרציית קבוצות...")
    
    # Categories that might have migration issues
    categories_with_migrations = [
        ('phone_accessories', '-1002894563208'),
        ('tools', '-1002756432109'), 
        ('fishing_gear', '-1002887654321'),
        ('makeup', '-1002998877665'),
        ('outdoor_gear', '-1002445566778')
    ]
    
    # Simulate the exact error you showed
    scheduler_logger.error("Telegram error for phone_accessories: Group migrated to supergroup. New chat id: -1002894563208")
    
    # Add some delay
    time.sleep(1)
    
    # Simulate more migration errors
    for category, new_id in categories_with_migrations[1:]:
        time.sleep(random.uniform(0.5, 2.0))
        
        scheduler_logger.error(f"Telegram error for {category}: Group migrated to supergroup. New chat id: {new_id}")
        print(f"  📤 מיגרציה זוהתה: {category} → {new_id}")
    
    print(f"\n✅ סימולציה הושלמה!")
    print(f"🔍 זוהו {len(categories_with_migrations)} מיגרציות קבוצות")
    print("💡 עכשיו תוכל לראות אותן ב-Health Dashboard:")
    print("   1. פתח את Dashboard: http://localhost:8000")
    print("   2. בפאנל System Logs תראה כפתור עם מספר המיגרציות")
    print("   3. לחץ על הכפתור לראות פרטים ולהוריד עדכוני .env")

def simulate_posting_with_migrations():
    """Simulate posting attempts that trigger migrations"""
    
    print("\n🔄 מדמה ניסיונות פרסום שמזהים מיגרציות...")
    
    categories = ['smarthome', 'pets', 'fitness', 'gifts']
    
    for category in categories:
        time.sleep(1)
        
        scheduler_logger.info(f"📤 מעבד פרסום לקטגוריה {category} (ID: -{random.randint(4000000000, 4999999999)})")
        scheduler_logger.info(f"🔍 מחפש מוצרים בקטגוריה {category}...")
        scheduler_logger.info(f"✅ נמצאו {random.randint(5, 20)} מוצרים בקטגוריה {category}")
        
        # Some succeed, some get migration errors
        if random.random() > 0.6:  # 40% chance of migration
            new_supergroup_id = f"-100{random.randint(2000000000, 2999999999)}"
            scheduler_logger.error(f"Telegram error for {category}: Group migrated to supergroup. New chat id: {new_supergroup_id}")
            print(f"  ❌ מיגרציה: {category} → {new_supergroup_id}")
        else:
            scheduler_logger.info(f"✅ פרסום הצליח לקטגוריה {category}: Smart Product...")
            print(f"  ✅ הצלחה: {category}")

def simulate_mixed_activity():
    """Simulate mixed activity with migrations and regular posts"""
    
    print("\n📊 מדמה פעילות מעורבת...")
    
    # Some regular activity
    scheduler_logger.info("🚀 מתחיל פרסום מתוזמן ל-17 קבוצות טלגרם")
    
    # Mix of successes and migrations
    activities = [
        ("gaming", "success", "Gaming Headset Pro"),
        ("study", "migration", "-1002123456789"),
        ("toys", "success", "Educational Toy Set"),
        ("modesty_beauty", "migration", "-1002987654321"),
        ("mens_clothing", "success", "Casual T-Shirt Pack")
    ]
    
    for category, result_type, data in activities:
        time.sleep(0.8)
        
        scheduler_logger.info(f"📤 מעבד פרסום לקטגוריה {category}")
        
        if result_type == "success":
            scheduler_logger.info(f"✅ פרסום הצליח לקטגוריה {category}: {data}")
            print(f"  ✅ {category}: {data}")
        elif result_type == "migration":
            scheduler_logger.error(f"Telegram error for {category}: Group migrated to supergroup. New chat id: {data}")
            print(f"  🔄 {category}: מיגרציה ל-{data}")
    
    # Summary
    time.sleep(1)
    scheduler_logger.info("📊 פרסום הושלם: 3 הצליחו, 2 נכשלו (מיגרציות), 0 דולגו")

if __name__ == "__main__":
    print("🔄 מדמה שגיאות מיגרציית קבוצות לבדיקת Dashboard")
    print("=" * 60)
    
    # Run simulations
    simulate_group_migrations()
    simulate_posting_with_migrations() 
    simulate_mixed_activity()
    
    print("\n" + "=" * 60)
    print("🎯 סימולציה הושלמה!")
    print("\n📋 מה לעשות עכשיו:")
    print("1. 🌐 פתח http://localhost:8000")
    print("2. 👀 חפש כפתור עם מספר ליד 'System Logs'")
    print("3. 🔍 לחץ עליו לראות את המיגרציות")
    print("4. 📥 הורד את עדכוני ה-.env")
    print("5. 📝 העתק את השורות לקובץ ה-.env שלך")
    print("6. 🔄 אתחל את הבוט")
    print("\n💡 אחרי העדכון, המיגרציות ייעלמו והבוט יעבוד שוב!")
