#!/usr/bin/env python3
"""
Test script to verify UNA bot setup
"""

import os
import sys
import logging
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_environment():
    """Test environment variables"""
    logger.info("🔍 Testing environment variables...")
    
    load_dotenv()
    
    required_vars = [
        'TELEGRAM_TOKEN',
        'ALI_APP_KEY', 
        'ALI_APP_SECRET',
        'SITE_ID',
        'ADZONE_ID',
        'OPENAI_API_KEY'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        logger.error(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        return False
    
    logger.info("✅ All required environment variables are set")
    return True

def test_imports():
    """Test Python imports"""
    logger.info("🔍 Testing Python imports...")
    
    try:
        import telegram
        logger.info("✅ python-telegram-bot imported successfully")
    except ImportError as e:
        logger.error(f"❌ Failed to import python-telegram-bot: {e}")
        return False
    
    try:
        import openai
        logger.info("✅ openai imported successfully")
    except ImportError as e:
        logger.error(f"❌ Failed to import openai: {e}")
        return False
    
    try:
        import sqlalchemy
        logger.info("✅ SQLAlchemy imported successfully")
    except ImportError as e:
        logger.error(f"❌ Failed to import SQLAlchemy: {e}")
        return False
    
    try:
        from apscheduler.schedulers.asyncio import AsyncIOScheduler
        logger.info("✅ APScheduler imported successfully")
    except ImportError as e:
        logger.error(f"❌ Failed to import APScheduler: {e}")
        return False
    
    return True

def test_local_imports():
    """Test local module imports"""
    logger.info("🔍 Testing local module imports...")
    
    try:
        from settings import settings
        logger.info("✅ settings module imported successfully")
    except ImportError as e:
        logger.error(f"❌ Failed to import settings: {e}")
        return False
    
    try:
        from db import init_db
        logger.info("✅ db module imported successfully")
    except ImportError as e:
        logger.error(f"❌ Failed to import db: {e}")
        return False
    
    try:
        from ali_client import AliExpressClient
        logger.info("✅ ali_client module imported successfully")
    except ImportError as e:
        logger.error(f"❌ Failed to import ali_client: {e}")
        return False
    
    try:
        from copy_ai import CopyGenerator
        logger.info("✅ copy_ai module imported successfully")
    except ImportError as e:
        logger.error(f"❌ Failed to import copy_ai: {e}")
        return False
    
    return True

def test_database():
    """Test database initialization"""
    logger.info("🔍 Testing database initialization...")
    
    try:
        from db import init_db
        init_db()
        logger.info("✅ Database initialized successfully")
        return True
    except Exception as e:
        logger.error(f"❌ Failed to initialize database: {e}")
        return False

def test_telegram_connection():
    """Test Telegram bot connection"""
    logger.info("🔍 Testing Telegram bot connection...")
    
    try:
        from telegram import Bot
        from settings import settings
        
        bot = Bot(token=settings.TELEGRAM_TOKEN)
        # Try to get bot info
        bot_info = bot.get_me()
        logger.info(f"✅ Connected to Telegram bot: @{bot_info.username}")
        return True
    except Exception as e:
        logger.error(f"❌ Failed to connect to Telegram: {e}")
        return False

def test_openai_connection():
    """Test OpenAI API connection"""
    logger.info("🔍 Testing OpenAI API connection...")
    
    try:
        import openai
        from settings import settings
        
        openai.api_key = settings.OPENAI_API_KEY
        openai.base_url = settings.OPENAI_BASE_URL
        
        # Test with a simple completion
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=5
        )
        
        logger.info("✅ OpenAI API connection successful")
        return True
    except Exception as e:
        logger.error(f"❌ Failed to connect to OpenAI API: {e}")
        return False

def main():
    """Run all tests"""
    logger.info("🚀 Starting UNA bot setup tests...")
    
    tests = [
        ("Environment Variables", test_environment),
        ("Python Imports", test_imports),
        ("Local Module Imports", test_local_imports),
        ("Database Initialization", test_database),
        ("Telegram Connection", test_telegram_connection),
        ("OpenAI Connection", test_openai_connection),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        logger.info(f"\n{'='*50}")
        logger.info(f"Running: {test_name}")
        logger.info('='*50)
        
        try:
            if test_func():
                passed += 1
                logger.info(f"✅ {test_name} PASSED")
            else:
                logger.error(f"❌ {test_name} FAILED")
        except Exception as e:
            logger.error(f"❌ {test_name} FAILED with exception: {e}")
    
    logger.info(f"\n{'='*50}")
    logger.info(f"TEST RESULTS: {passed}/{total} tests passed")
    logger.info('='*50)
    
    if passed == total:
        logger.info("🎉 All tests passed! UNA bot is ready to run.")
        logger.info("Run 'python bot.py' to start the bot.")
        return 0
    else:
        logger.error("❌ Some tests failed. Please fix the issues before running the bot.")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 