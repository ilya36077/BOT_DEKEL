import os
from dataclasses import dataclass, field
from typing import List, Optional, Tuple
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
    # Portals short-link API configuration
    SITE_ID = os.getenv('SITE_ID')
    ADZONE_ID = os.getenv('ADZONE_ID')
    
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
    
    # Telegram Groups mapping: slug -> group id (no defaults)
    # Make them available as integers if present; missing stay as None
    TELEGRAM_GROUPS = {
        'smarthome': int(os.getenv('GROUP_SMARTHOME')) if os.getenv('GROUP_SMARTHOME') else None,
        'phone_accessories': int(os.getenv('GROUP_PHONE_ACCESSORIES')) if os.getenv('GROUP_PHONE_ACCESSORIES') else None,
        'tactical': int(os.getenv('GROUP_TACTICAL')) if os.getenv('GROUP_TACTICAL') else None,
        'pets': int(os.getenv('GROUP_PETS')) if os.getenv('GROUP_PETS') else None,
        'fitness': int(os.getenv('GROUP_FITNESS')) if os.getenv('GROUP_FITNESS') else None,
        'gifts': int(os.getenv('GROUP_GIFTS')) if os.getenv('GROUP_GIFTS') else None,
        'outdoor_gear': int(os.getenv('GROUP_OUTDOOR_GEAR')) if os.getenv('GROUP_OUTDOOR_GEAR') else None,
        'study': int(os.getenv('GROUP_STUDY')) if os.getenv('GROUP_STUDY') else None,
        'toys': int(os.getenv('GROUP_TOYS')) if os.getenv('GROUP_TOYS') else None,
        'modesty_beauty': int(os.getenv('GROUP_MODESTY_BEAUTY')) if os.getenv('GROUP_MODESTY_BEAUTY') else None,
        'gaming': int(os.getenv('GROUP_GAMING')) if os.getenv('GROUP_GAMING') else None,
        # 'tools': int(os.getenv('GROUP_TOOLS')) if os.getenv('GROUP_TOOLS') else None,  # optional
        'makeup': int(os.getenv('GROUP_MAKEUP')) if os.getenv('GROUP_MAKEUP') else None,
        'office_home': int(os.getenv('GROUP_OFFICE_HOME')) if os.getenv('GROUP_OFFICE_HOME') else None,
        'mens_clothing': int(os.getenv('GROUP_MENS_CLOTHING')) if os.getenv('GROUP_MENS_CLOTHING') else None,
        'deals_heb': int(os.getenv('GROUP_DEALS_HEB')) if os.getenv('GROUP_DEALS_HEB') else None,
        'deals_en': int(os.getenv('GROUP_DEALS_EN')) if os.getenv('GROUP_DEALS_EN') else None,
        'secret_deals': int(os.getenv('GROUP_SECRET_DEALS')) if os.getenv('GROUP_SECRET_DEALS') else None,
        # 'fishing_gear': int(os.getenv('GROUP_FISHING_GEAR')) if os.getenv('GROUP_FISHING_GEAR') else None,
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

# -------- CategorySpec for fine-grained per-category controls --------

@dataclass(frozen=True)
class CategorySpec:
    slug: str
    group_id: Optional[int]
    must_any: List[str]
    positives: List[str]
    negatives: List[str]
    hard_block: List[str]
    price_range: Optional[Tuple[float, float]] = None
    min_orders: int = 20
    min_rating: float = 4.2
    relevance_threshold: float = 4.0
    diversify_by: List[str] = field(default_factory=lambda: ["store_id"])  # can be store_id/brand
    diversify_ttl_days: int = 7

# Provide specs for key categories we use. group_id is sourced from TELEGRAM_GROUPS env if available.
CATEGORY_SPECS = {
    # Phone accessories: block stickers/skins; focus on real accessories
    'phone_accessories': CategorySpec(
        slug='phone_accessories',
        group_id=(int(settings.TELEGRAM_GROUPS.get('phone_accessories')) if settings.TELEGRAM_GROUPS.get('phone_accessories') else None),
        must_any=[
            'case','charger','cable','magsafe','adapter','power bank','screen protector',
            'usb-c','type-c','earbuds','bluetooth','holder','dock','car mount','wireless charger'
        ],
        positives=['iphone','samsung','xiaomi','fast charge','qc','pd','wireless','car charger'],
        negatives=['keyboard','gamepad','laptop'],
        hard_block=['sticker','stickers','decal','decals','skin','skins','vinyl','notebook','planner','diary'],
        price_range=(3, 80),
        min_orders=30,
        min_rating=4.3,
        relevance_threshold=4.8,
    ),

    # Pets: avoid costumes; prefer essentials
    'pets': CategorySpec(
        slug='pets',
        group_id=(int(settings.TELEGRAM_GROUPS.get('pets')) if settings.TELEGRAM_GROUPS.get('pets') else None),
        must_any=[
            'pet','dog','cat','leash','harness','litter','treat','feeder','bowl','groom','scratch','carrier','collar','toy','bed','fountain'
        ],
        positives=['training','poop bag','tick','flea','automatic','dispenser','crate','cage','catnip','clippers','comb'],
        negatives=['archery','bow','arrow','crossbow','hunting','taxidermy'],
        hard_block=['costume','costumes','outfit','outfits','clothes','clothing','dress','skirt','tutu','hat','sweater','hoodie','cosplay','suit'],
        price_range=(2, 120),
        min_orders=15,
        min_rating=4.2,
        relevance_threshold=4.3,
    ),

    # Gaming: exclude stationery; require gaming-related keywords
    'gaming': CategorySpec(
        slug='gaming',
        group_id=(int(settings.TELEGRAM_GROUPS.get('gaming')) if settings.TELEGRAM_GROUPS.get('gaming') else None),
        must_any=[
            'gaming','keyboard','mouse','headset','rgb','mechanical','controller','gamepad','xbox','ps5','playstation','switch','microphone','webcam','dpi','7.1','mousepad','monitor'
        ],
        positives=['rgb','mechanical','wireless','ergonomic','pcs','streaming','mic','webcam'],
        negatives=['pen','pencil','notebook','stationery','marker','highlighter','sticker'],
        hard_block=['pen','pencil','notebook','stationery'],
        price_range=(40, 350),
        min_orders=200,
        min_rating=4.6,
        relevance_threshold=4.6,
    ),

    # Mens clothing: block women/kids
    'mens_clothing': CategorySpec(
        slug='mens_clothing',
        group_id=(int(settings.TELEGRAM_GROUPS.get('mens_clothing')) if settings.TELEGRAM_GROUPS.get('mens_clothing') else None),
        must_any=['men','mens','man','male','shirt','t-shirt','hoodie','sweatshirt','pants','jeans','jacket','suit','blazer'],
        positives=['belt','watch','wallet','backpack','compression','gym'],
        negatives=['women','female','girl','kids','dress','skirt','abaya','kaftan','hijab'],
        hard_block=['women','female','girl','dress','skirt'],
        price_range=(5, 120),
        min_orders=20,
        min_rating=4.2,
        relevance_threshold=4.5,
    ),

    # Toys
    'toys': CategorySpec(
        slug='toys',
        group_id=(int(settings.TELEGRAM_GROUPS.get('toys')) if settings.TELEGRAM_GROUPS.get('toys') else None),
        must_any=['rc','remote control','drone','quadcopter','lego','blocks','bricks','puzzle','board game','doll','plush','robot','toy'],
        positives=['kids','children','educational','STEM','assembly','kit'],
        negatives=['lingerie','sexy','adult','cosmetic','makeup','skincare'],
        hard_block=['lingerie','sexy','adult'],
        price_range=(5, 200),
        min_orders=20,
        min_rating=4.2,
        relevance_threshold=4.2,
    ),

    # Fitness: home workout and gear; avoid stickers/skins/cosmetics
    'fitness': CategorySpec(
        slug='fitness',
        group_id=(int(settings.TELEGRAM_GROUPS.get('fitness')) if settings.TELEGRAM_GROUPS.get('fitness') else None),
        must_any=[
            'fitness','gym','yoga','running','band','dumbbell','kettlebell','jump rope','protector','gloves','resistance','pull up'
        ],
        positives=['home workout','outdoor','hydration','compression','breathable','smartwatch','tracker'],
        negatives=['sticker','skin','decal','fashion only','cosmetic','makeup'],
        hard_block=['sticker','skin','decal'],
        price_range=(20, 300),
        min_orders=30,
        min_rating=4.3,
        relevance_threshold=4.3,
    ),

    # Gifts: general gifts and accessories; avoid stickers/skins
    'gifts': CategorySpec(
        slug='gifts',
        group_id=(int(settings.TELEGRAM_GROUPS.get('gifts')) if settings.TELEGRAM_GROUPS.get('gifts') else None),
        must_any=['gift','present','gadget','bracelet','necklace','watch','wallet','lamp','mug','puzzle','keychain','decor','photo'],
        positives=['couple','his her','anniversary','birthday','romantic','funny','LED','custom','engraved'],
        negatives=['sticker','skin','decal'],
        hard_block=['sticker','skin','decal'],
        price_range=(15, 200),
        min_orders=10,
        min_rating=4.1,
        relevance_threshold=3.8,
    ),

    # Modesty for Jewish women's fashion, explicitly exclude Islamic/Arab terms
    'modesty_beauty': CategorySpec(
        slug='modesty_beauty',
        group_id=(int(settings.TELEGRAM_GROUPS.get('modesty_beauty')) if settings.TELEGRAM_GROUPS.get('modesty_beauty') else None),
        must_any=[
            'modest','tzniut','tznius','jewish','long sleeve','maxi','high neckline','skirt','dress','blouse','cardigan','shell','undershirt'
        ],
        positives=['shabbat','kosher fashion','tichel','headscarf','layering','knee length','elbow length','crew neck'],
        negatives=['hijab','abaya','niqab','burqa','islam','muslim','arab','ramadan','eid','kaftan islamic'],
        hard_block=['hijab','abaya','niqab','burqa','islam','muslim','arab'],
        price_range=(20, 200),
        min_orders=10,
        min_rating=4.2,
        relevance_threshold=4.0,
    ),

    # Office and home organization/accessories
    'office_home': CategorySpec(
        slug='office_home',
        group_id=(int(settings.TELEGRAM_GROUPS.get('office_home')) if settings.TELEGRAM_GROUPS.get('office_home') else None),
        must_any=['desk','organizer','lamp','chair','cushion','shelf','storage','holder'],
        positives=['ergonomic','LED','adjustable','foldable','magnetic'],
        negatives=['sticker','skin','decal'],
        hard_block=['sticker','skin','decal'],
        price_range=(10, 300),
        min_orders=15,
        min_rating=4.2,
        relevance_threshold=4.0,
    ),

    # Outdoor and camping gear
    'outdoor_gear': CategorySpec(
        slug='outdoor_gear',
        group_id=(int(settings.TELEGRAM_GROUPS.get('outdoor_gear')) if settings.TELEGRAM_GROUPS.get('outdoor_gear') else None),
        must_any=['camping','tent','stove','hiking','hammock','backpack','lantern','sleeping'],
        positives=['waterproof','portable','ultralight','folding','windproof'],
        negatives=['sticker','skin','decal','toy'],
        hard_block=['sticker','skin','decal'],
        price_range=(20, 500),
        min_orders=20,
        min_rating=4.2,
        relevance_threshold=4.0,
    ),

    # Study and school supplies
    'study': CategorySpec(
        slug='study',
        group_id=(int(settings.TELEGRAM_GROUPS.get('study')) if settings.TELEGRAM_GROUPS.get('study') else None),
        must_any=['backpack','pen','pens','notebook','whiteboard','organizer','marker','pencil'],
        positives=['school','set','gel','erasable'],
        negatives=['sticker','skin','decal'],
        hard_block=['sticker','skin','decal'],
        price_range=(5, 120),
        min_orders=15,
        min_rating=4.2,
        relevance_threshold=4.0,
    ),

    # Makeup and cosmetics
    'makeup': CategorySpec(
        slug='makeup',
        group_id=(int(settings.TELEGRAM_GROUPS.get('makeup')) if settings.TELEGRAM_GROUPS.get('makeup') else None),
        must_any=['lipstick','foundation','eyeshadow','palette','blender','mascara','concealer','liner'],
        positives=['matte','long lasting','waterproof','set'],
        negatives=[],
        hard_block=[],
        price_range=(5, 120),
        min_orders=20,
        min_rating=4.2,
        relevance_threshold=4.0,
    ),

    # Generic deals (Hebrew)
    'deals_heb': CategorySpec(
        slug='deals_heb',
        group_id=(int(settings.TELEGRAM_GROUPS.get('deals_heb')) if settings.TELEGRAM_GROUPS.get('deals_heb') else None),
        must_any=['deal','sale','discount','coupon','hot'],
        positives=['flash','trending','best seller','gadget'],
        negatives=['sticker','skin','decal'],
        hard_block=['sticker','skin','decal'],
        price_range=None,
        min_orders=10,
        min_rating=4.2,
        relevance_threshold=3.5,
    ),

    # Generic deals (English)
    'deals_en': CategorySpec(
        slug='deals_en',
        group_id=(int(settings.TELEGRAM_GROUPS.get('deals_en')) if settings.TELEGRAM_GROUPS.get('deals_en') else None),
        must_any=['deal','sale','discount','coupon','hot'],
        positives=['flash','trending','best seller','gadget'],
        negatives=['sticker','skin','decal'],
        hard_block=['sticker','skin','decal'],
        price_range=None,
        min_orders=10,
        min_rating=4.2,
        relevance_threshold=3.5,
    ),

    # Secret deals bucket
    'secret_deals': CategorySpec(
        slug='secret_deals',
        group_id=(int(settings.TELEGRAM_GROUPS.get('secret_deals')) if settings.TELEGRAM_GROUPS.get('secret_deals') else None),
        must_any=['secret','exclusive','coupon','hidden','vip','promo'],
        positives=['limited','rare','special','member'],
        negatives=['sticker','skin','decal'],
        hard_block=['sticker','skin','decal'],
        price_range=None,
        min_orders=10,
        min_rating=4.2,
        relevance_threshold=3.5,
    ),

    # Smart home: focus on automation devices (Tuya/Zigbee/WiFi)
    'smarthome': CategorySpec(
        slug='smarthome',
        group_id=(int(settings.TELEGRAM_GROUPS.get('smarthome')) if settings.TELEGRAM_GROUPS.get('smarthome') else None),
        must_any=['smart','wifi','tuya','zigbee','sensor','switch','plug','hub','alexa','google','home'],
        positives=['automation','app control','voice control','door','window','temperature','motion','energy','security'],
        negatives=['sticker','skin','decal'],
        hard_block=['sticker','skin','decal'],
        price_range=(20, 300),
        min_orders=20,
        min_rating=4.2,
        relevance_threshold=4.2,
    ),

    # Tactical / outdoor utility gear
    'tactical': CategorySpec(
        slug='tactical',
        group_id=(int(settings.TELEGRAM_GROUPS.get('tactical')) if settings.TELEGRAM_GROUPS.get('tactical') else None),
        must_any=['tactical','flashlight','torch','molle','backpack','survival','knife','paracord','multitool','compass','pouch'],
        positives=['1000lm','aluminum','waterproof','camp','hiking','edc','battery','rechargeable','holster'],
        negatives=['sticker','skin','decal','toy','archery','crossbow'],
        hard_block=['sticker','skin','decal'],
        price_range=(30, 500),
        min_orders=20,
        min_rating=4.3,
        relevance_threshold=4.3,
    ),
}

# Public slug->group mapping without defaults and with startup validation
CATEGORY_TO_GROUP_ID = settings.TELEGRAM_GROUPS
MISSING = [k for k, v in CATEGORY_TO_GROUP_ID.items() if not isinstance(v, int)]
assert not MISSING, f"Missing group_id for: {MISSING}"