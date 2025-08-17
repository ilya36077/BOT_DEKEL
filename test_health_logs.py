#!/usr/bin/env python3
"""
Test script for health monitor logging functionality
Run this to generate sample logs for testing the dashboard
"""

import asyncio
import logging
import time
from datetime import datetime

# Configure logging to match health monitor
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Create test loggers
test_logger = logging.getLogger('test_health_logs')
bot_logger = logging.getLogger('bot')
scheduler_logger = logging.getLogger('scheduler')
ali_logger = logging.getLogger('ali_client_official')

async def generate_test_logs():
    """Generate various types of logs for testing"""
    
    print("🧪 Generating test logs for health monitor dashboard...")
    
    # Startup logs
    test_logger.info("🚀 Starting test log generation...")
    
    # Simulate various service activities
    activities = [
        (bot_logger.info, "Bot initialized successfully"),
        (scheduler_logger.info, "Scheduler started - posting every 15 minutes"),
        (ali_logger.info, "AliExpress client connected"),
        (test_logger.info, "Health monitor dashboard test started"),
        
        # Some warnings
        (bot_logger.warning, "Group migration detected for group_tools"),
        (scheduler_logger.warning, "Retrying failed post to group: deals_heb"),
        (ali_logger.warning, "API rate limit approaching - slowing down requests"),
        
        # Some errors
        (bot_logger.error, "Failed to send message to group -4618946262: Chat not found"),
        (ali_logger.error, "Product search failed: Invalid category parameter"),
        (scheduler_logger.error, "Post generation failed: OpenRouter API timeout"),
        
        # More info logs
        (test_logger.info, "Processing health check request"),
        (bot_logger.info, "Received /postall command from admin user"),
        (scheduler_logger.info, "Successfully posted to 17/19 groups"),
        (ali_logger.info, "Found 25 hot deals in electronics category"),
        (test_logger.info, "Dashboard logs panel accessed"),
        
        # Debug logs (if debug level is enabled)
        (test_logger.debug, "Checking database connection pool"),
        (bot_logger.debug, "Telegram webhook received"),
        (scheduler_logger.debug, "Selecting best product for category: smarthome"),
        
        # Critical error (rare)
        (test_logger.critical, "System memory usage critical: 95%"),
    ]
    
    print(f"📝 Generating {len(activities)} log entries...")
    
    for i, (log_func, message) in enumerate(activities, 1):
        log_func(f"{message}")
        print(f"  {i:2d}. {message}")
        
        # Add some delay to make logs appear over time
        await asyncio.sleep(0.2)
    
    # Add some periodic logs
    print("\n⏰ Adding periodic health check logs...")
    for i in range(3):
        await asyncio.sleep(1)
        test_logger.info(f"Periodic health check #{i+1} - all services healthy")
        bot_logger.info(f"Active bot sessions: {15 + i}")
        scheduler_logger.info(f"Posts in queue: {3 - i}")
    
    print("\n✅ Test log generation completed!")
    print("💡 You can now check the health monitor dashboard at http://localhost:8000")
    print("🔍 Look for the 'System Logs' panel to see these entries")

if __name__ == "__main__":
    asyncio.run(generate_test_logs())
