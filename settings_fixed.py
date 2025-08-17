import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    # Telegram Configuration
    TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
    
    # AliExpress Configuration (Official SDK - simplified!)
    ALI_APP_KEY = os.getenv('ALI_APP_KEY')
    ALI_APP_SECRET = os.getenv('ALI_APP_SECRET')
    ALI_ACCESS_TOKEN = os.getenv('ALI_ACCESS_TOKEN')  # Optional for some APIs
    ALI_TRACKING_ID = os.getenv('ALI_TRACKING_ID')   # Optional tracking ID
    
    # OpenRouter Configuration (AI text generation)
    OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')
    OPENROUTER_MODEL = os.getenv('OPENROUTER_MODEL', 'openai/gpt-4o-mini')
    OPENROUTER_BASE_URL = os.getenv('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1')
    
    # Database Configuration
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///una_bot.db')
    
    # Bot Configuration
    BOT_NAME = "SmartMindsAi Aliexpress BOT"
    POSTING_INTERVAL_MINUTES = 30
    MAX_PRODUCTS_PER_SEARCH = 5
    
    # Telegram Groups (18 categories)
    TELEGRAM_GROUPS = {
        'smarthome': os.getenv('GROUP_SMARTHOME'),
        'phone_accessories': os.getenv('GROUP_PHONE_ACCESSORIES'),
        'tactical': os.getenv('GROUP_TACTICAL'),
        'pets': os.getenv('GROUP_PETS'),
        'fitness': os.getenv('GROUP_FITNESS'),
        'gifts': os.getenv('GROUP_GIFTS'),
        'outdoor_gear': os.getenv('GROUP_OUTDOOR_GEAR'),
        'study': os.getenv('GROUP_STUDY'),
        'toys': os.getenv('GROUP_TOYS'),
        'modesty_beauty': os.getenv('GROUP_MODESTY_BEAUTY'),
        'gaming': os.getenv('GROUP_GAMING'),
        # 'tools': os.getenv('GROUP_TOOLS'),  # DISABLED - missing ID
        'makeup': os.getenv('GROUP_MAKEUP'),
        'office_home': os.getenv('GROUP_OFFICE_HOME'),
        'mens_clothing': os.getenv('GROUP_MENS_CLOTHING'),
        'deals_heb': os.getenv('GROUP_DEALS_HEB'),
        'deals_en': os.getenv('GROUP_DEALS_EN'),
        'secret_deals': os.getenv('GROUP_SECRET_DEALS'),
        # 'fishing_gear': os.getenv('GROUP_FISHING_GEAR')  # DISABLED - missing ID
    }
    
    # AliExpress Categories mapping
    ALIEXPRESS_CATEGORIES = {
        'smarthome': 'Consumer Electronics',
        'phone_accessories': 'Consumer Electronics',
        'tactical': 'Sports & Entertainment',
        'pets': 'Pet Products',
        'fitness': 'Sports & Entertainment',
        'gifts': 'Jewelry & Accessories',
        'outdoor_gear': 'Sports & Entertainment',
        'study': 'Office Products',
        'toys': 'Toys & Hobbies',
        'modesty_beauty': 'Beauty & Health',
        'gaming': 'Consumer Electronics',
        'tools': 'Tools',
        'makeup': 'Beauty & Health',
        'office_home': 'Home & Garden',
        'mens_clothing': 'Men\'s Clothing',
        'deals_heb': 'Consumer Electronics',
        'deals_en': 'Consumer Electronics',
        'secret_deals': 'Consumer Electronics',
        'fishing_gear': 'Sports & Entertainment'
    }

# Global settings instance
settings = Settings() 