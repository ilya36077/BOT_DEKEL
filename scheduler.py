import asyncio
import logging
from datetime import datetime, timedelta
# Removed APScheduler imports - using Telegram's job queue instead
from telegram import Bot
from telegram.error import TelegramError

from settings import settings, CATEGORY_TO_GROUP_ID
from ali_client_official import AliExpressOfficialClient
from copy_ai import CopyGenerator
from db import get_db, add_product, add_post, get_best_performing_variant, get_recently_posted_products, filter_new_products, get_all_posted_products
from template_renderer import template_renderer

# Configure detailed logging for posting activities
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class PostingScheduler:
    def __init__(self):
        self.bot = Bot(token=settings.TELEGRAM_TOKEN)
        self.ali_client = AliExpressOfficialClient()
        self.copy_generator = CopyGenerator()
        # No longer using AsyncIOScheduler
    
    async def post_to_all_groups(self, feedback_callback=None):
        """Post deals to all Telegram groups with detailed feedback"""
        total_groups = len([g for g in settings.TELEGRAM_GROUPS.values() if g])
        logger.info(f"🚀 מתחיל פרסום מתוזמן ל-{total_groups} קבוצות טלגרם")
        
        results = {
            'successful': [],
            'failed': [],
            'skipped': []
        }
        
        for category, group_id in settings.TELEGRAM_GROUPS.items():
            if not group_id:
                error_msg = f"❌ {category}: לא מוגדר GROUP ID ב-.env"
                results['skipped'].append({'category': category, 'error': error_msg})
                logger.warning(f"⚠️ קטגוריה {category} דולגה - אין GROUP ID מוגדר ב-.env")
                if feedback_callback:
                    await feedback_callback(error_msg)
                continue
                
            try:
                logger.info(f"📤 מעבד פרסום לקטגוריה {category} (ID: {group_id})")
                result = await self.post_to_category_group(category, group_id, feedback_callback)
                if result['success']:
                    results['successful'].append(result)
                    logger.info(f"✅ פרסום הצליח לקטגוריה {category}: {result.get('product_title', 'Unknown')[:50]}...")
                else:
                    results['failed'].append(result)
                    logger.error(f"❌ פרסום נכשל לקטגוריה {category}: {result.get('error', 'Unknown error')}")
                    
                # Add delay between posts to avoid rate limiting
                await asyncio.sleep(5)
                
            except Exception as e:
                error_msg = f"❌ {category}: שגיאה כללית - {str(e)}"
                results['failed'].append({'category': category, 'error': error_msg, 'success': False})
                logger.error(f"Error posting to category {category}: {str(e)}")
                if feedback_callback:
                    await feedback_callback(error_msg)
        
        # Final summary
        if feedback_callback:
            summary = f"""
📊 **סיכום פרסום לכל הקבוצות:**

✅ **הצליחו**: {len(results['successful'])} קבוצות
❌ **נכשלו**: {len(results['failed'])} קבוצות  
⚠️ **דולגו**: {len(results['skipped'])} קבוצות

**סה"כ**: {len(results['successful'])}/{len(settings.TELEGRAM_GROUPS)} קבוצות"""
            await feedback_callback(summary)
        
        return results
    
    async def post_to_category_group(self, category, group_id, feedback_callback=None):
        """Post deals to a specific category group"""
        try:
            # Get database connection
            db = next(get_db())
            
            # Get hot deals for this category
            products = self.ali_client.get_hot_deals(category)
            
            if not products:
                error_msg = f"❌ {category}: לא נמצאו מוצרים רלוונטיים"
                logger.warning(f"No products found for category: {category}")
                if feedback_callback:
                    await feedback_callback(error_msg)
                return {'success': False, 'category': category, 'error': error_msg}
            
            # Filter out products that were posted recently (last 3 days for more variety)
            recently_posted = get_recently_posted_products(db, category, days=3)
            logger.info(f"Found {len(recently_posted)} products posted in last 3 days for {category}")
            new_products = filter_new_products(products, recently_posted)
            logger.info(f"After filtering: {len(new_products)} new products for {category}")
            
            if not new_products:
                # If no new products in last 3 days, try last 7 days
                recently_posted_7d = get_recently_posted_products(db, category, days=7)
                logger.info(f"Expanding to 7 days: {len(recently_posted_7d)} products posted for {category}")
                new_products = filter_new_products(products, recently_posted_7d)
                
                if not new_products:
                    # If filters exhaust inventory, first try excluding last 30 days to increase variety
                    recently_posted_30d = get_recently_posted_products(db, category, days=30)
                    fallback_candidates = filter_new_products(products, recently_posted_30d)
                    if fallback_candidates:
                        new_products = fallback_candidates[:10]
                    else:
                        # Final fallback: still send something, but log lack of variety
                        logger.warning(f"No unposted products for {category} in last 30 days. Falling back to best available.")
                        new_products = products[:10] if products else []
                    if not new_products:
                        error_msg = f"❌ {category}: לא נמצאו מוצרים חדשים לאחר סינון"
                        if feedback_callback:
                            await feedback_callback(error_msg)
                        return {'success': False, 'category': category, 'error': error_msg}
            
            # Use filtered products
            products = new_products
            logger.info(f"Found {len(products)} new products for {category} (filtered from recently posted)")
            
            # Select best product using smart scoring
            # Enforce diversity for gaming: avoid same store/brand as recent posts
            if category == 'gaming':
                # Get last 90 days posts and exclude same ali_id, and try to avoid same store/brand
                recently_posted_90d = get_recently_posted_products(db, category, days=90)
                diversified = [p for p in products if p.get('ali_id') not in recently_posted_90d]
                if diversified:
                    products = diversified

            best_product = self._select_best_product_for_category(products, category)
            if not best_product:
                error_msg = f"❌ {category}: no_candidate:{category}"
                if feedback_callback:
                    await feedback_callback(error_msg)
                return {'success': False, 'category': category, 'error': error_msg}
            product_title = best_product['title'][:40] + "..." if len(best_product['title']) > 40 else best_product['title']
            
            # Get best performing variant for this category
            best_variant = get_best_performing_variant(db, category)
            
            # Generate caption using new template system
            caption = self.copy_generator.generate_template_message(best_product, category)
            # Ensure a short link is present at the end even if template generation failed
            if 'http' not in caption:
                raw_link = (
                    best_product.get('aff_link')
                    or best_product.get('promotion_link')
                    or best_product.get('affiliate_url')
                    or best_product.get('product_detail_url')
                    or ''
                )
                if raw_link:
                    short_link = template_renderer.generate_short_link(raw_link)
                    caption = f"{caption}\n\n👉 {short_link}"
            
            # No inline button: include short link directly in caption
            reply_markup = None
            
            # Save product to database
            add_product(
                db,
                best_product['ali_id'],
                category,
                best_product['title'],
                best_product['price'],
                best_product['original_price'],
                best_product['discount'],
                best_product['image_url'],
                best_product['aff_link']
            )
            
            # Validate group id from strict mapping
            mapped_group_id = CATEGORY_TO_GROUP_ID.get(category)
            if not isinstance(mapped_group_id, int):
                error_msg = f"❌ {category}: no_group_for_slug:{category}"
                if feedback_callback:
                    await feedback_callback(error_msg)
                return {'success': False, 'category': category, 'error': error_msg}

            # Post to Telegram group
            try:
                message = await self.bot.send_photo(
                    chat_id=mapped_group_id,
                    photo=best_product['image_url'],
                    caption=caption,
                    reply_markup=reply_markup,
                    parse_mode='HTML'
                )
                
                # Save post to database
                add_post(
                    db,
                    best_product['ali_id'],
                    category,
                    best_variant,
                    caption,
                    group_id,
                    message.message_id
                )
                
                success_msg = f"✅ {category}: {product_title} (₪{best_product['price']}, {best_product['discount']}% הנחה)"
                logger.info(f"Successfully posted to {category} group (variant {best_variant})")
                if feedback_callback:
                    await feedback_callback(success_msg)
                
                return {
                    'success': True, 
                    'category': category, 
                    'product': product_title,
                    'price': best_product['price'],
                    'discount': best_product['discount']
                }
                
            except Exception as telegram_error:
                # Handle specific Telegram errors
                error_details = self._parse_telegram_error(str(telegram_error))
                error_msg = f"❌ {category}: {error_details}"
                logger.error(f"Telegram error for {category}: {telegram_error}")
                if feedback_callback:
                    await feedback_callback(error_msg)
                
                return {'success': False, 'category': category, 'error': error_msg}
            
        except Exception as e:
            error_msg = f"❌ {category}: שגיאה כללית - {str(e)}"
            logger.error(f"Error posting to category {category}: {str(e)}")
            if feedback_callback:
                await feedback_callback(error_msg)
            return {'success': False, 'category': category, 'error': error_msg}
    
    def _parse_telegram_error(self, error_str):
        """Parse Telegram error messages to Hebrew explanations"""
        error_str_lower = error_str.lower()
        
        if 'chat not found' in error_str_lower:
            return "הבוט לא נמצא בקבוצה או הקבוצה לא קיימת"
        elif 'not enough rights' in error_str_lower:
            return "לבוט אין הרשאות לשלוח תמונות בקבוצה"
        elif 'bot was blocked' in error_str_lower:
            return "הבוט נחסם בקבוצה"
        elif 'message is too long' in error_str_lower:
            return "ההודעה ארוכה מדי"
        elif 'invalid chat_id' in error_str_lower:
            return "מזהה קבוצה לא תקין"
        elif 'bad request' in error_str_lower:
            return "בקשה לא תקינה לטלגרם"
        elif 'unauthorized' in error_str_lower:
            return "הבוט לא מורשה (בעיה בטוקן)"
        elif 'network' in error_str_lower or 'timeout' in error_str_lower:
            return "בעיית רשת או timeout"
        else:
            return f"שגיאת טלגרם: {error_str[:50]}..."
    
    def _select_best_product_for_category(self, products, category):
        """Select the best product for a specific category using smart scoring"""
        def calculate_product_score(product):
            score = 0

            # Discount score: threshold at 20%, diminishing returns after
            discount = float(product.get('discount', 0))
            if discount >= 20:
                score += min(discount - 20, 15)  # 0..15 points above threshold
            else:
                score -= 10  # penalize weak discount
            
            # Price range bonus (0-20 points) - prefer mid-range prices
            price = float(product.get('price', 0))
            if 5 <= price <= 50:  # Sweet spot for most categories
                score += 20
            elif 1 <= price <= 100:
                score += 10
            
            # Rating bonus (0-15 points)
            rating = float(product.get('evaluate_rate', 0))
            if rating >= 4.5:
                score += 15
            elif rating >= 4.0:
                score += 10
            elif rating >= 3.5:
                score += 5
            
            # Category relevance bonus (0-25 points)
            title = product.get('title', '').lower()
            category_keywords = self._get_category_relevance_keywords(category)
            
            relevance_score = 0
            for keyword in category_keywords:
                if keyword.lower() in title:
                    relevance_score += 5
                    if relevance_score >= 25:  # Cap at 25 points
                        break
            score += relevance_score
            
            # Sales volume bonus (0-10 points)
            volume = int(product.get('volume', 0))
            if volume > 1000:
                score += 10
            elif volume > 100:
                score += 5
            elif volume > 10:
                score += 2
            
            return score
        
        # Calculate scores and select best product
        best_product = max(products, key=calculate_product_score)
        best_score = calculate_product_score(best_product)
        
        logger.info(f"Selected product for {category}: {best_product.get('title', 'Unknown')[:50]}... (Score: {best_score:.1f})")
        return best_product
    
    def _get_category_relevance_keywords(self, category):
        """Get keywords that indicate relevance to category"""
        relevance_keywords = {
            'smarthome': ['smart', 'home', 'device', 'wifi', 'switch', 'tuya', 'sensor', 'plug', 'zigbee', 'hub'],
            'phone_accessories': ['phone', 'case', 'usb-c', 'cable', 'magsafe', 'charger', 'tempered', 'glass'],
            'office_home': ['desktop', 'organizer', 'led', 'desk', 'lamp', 'ergonomic', 'chair', 'cushion'],
            'tactical': ['tactical', 'flashlight', 'molle', 'backpack', 'survival', 'knife', '1000lm', 'torch'],
            'fitness': ['resistance', 'bands', 'yoga', 'mat', 'adjustable', 'dumbbell', 'smart', 'jump', 'rope'],
            'outdoor_gear': ['camping', 'tent', 'portable', 'gas', 'stove', 'hiking', 'pole', 'waterproof', 'hammock'],
            'fishing_gear': ['spinning', 'reel', 'braided', 'fishing', 'line', 'lure', 'set', 'telescopic', 'rod'],
            'gaming': ['mechanical', 'keyboard', 'rgb', 'gaming', 'mouse', 'wireless', 'headset', '7.1'],
            'toys': ['stem', 'robot', 'kit', 'remote', 'control', 'car', 'lego', 'compatible', 'blocks'],
            'study': ['backpack', 'school', 'gel', 'pens', 'set', 'ipad', 'stylus', 'desk', 'whiteboard'],
            'pets': ['cat', 'water', 'fountain', 'dog', 'chew', 'toy', 'automatic', 'feeder', 'grooming', 'brush'],
            'gifts': ['romantic', 'gift', 'box', 'men', 'wallet', 'leather', 'custom', 'photo', 'lamp'],
            'modesty_beauty': ['modest', 'tzniut', 'tznius', 'jewish', 'dress', 'long', 'sleeve', 'maxi', 'high', 'neckline', 'pencil', 'skirt', 'blouse', 'shabbat', 'crew', 'neck', 'sweater'],
            'makeup': ['liquid', 'foundation', 'matte', 'lipstick', 'set', 'eyeshadow', 'palette', 'beauty', 'blender'],
            'mens_clothing': ['men', 'polo', 'shirt', 'cargo', 'shorts', 'slim', 'fit', 'blazer', 'gym', 'compression', 'set'],
            'tools': ['cordless', 'drill', 'ratchet', 'wrench', 'set', 'laser', 'level', 'magnetic', 'screwdriver'],
            'deals_heb': ['flash', 'deal', 'best', 'seller', 'coupon', 'center', 'trending', 'gadgets'],
            'deals_en': ['flash', 'deal', 'trending', 'gadget', 'hot', 'sale', 'top', 'rated', 'product'],
            'secret_deals': ['hidden', 'coupon', 'exclusive', 'price', 'promo', 'code', 'vip', 'deal']
        }
        return relevance_keywords.get(category, [category])
    
    async def stop(self):
        """Stop the scheduler"""
        self.scheduler.shutdown()
        logger.info("Scheduler stopped")

async def main():
    """Main function to run the scheduler"""
    scheduler = PostingScheduler()
    
    try:
        await scheduler.start()
        
        # Keep the scheduler running
        while True:
            await asyncio.sleep(60)
            
    except KeyboardInterrupt:
        logger.info("Shutting down scheduler...")
        await scheduler.stop()
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        await scheduler.stop()

if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run the scheduler
    asyncio.run(main()) 