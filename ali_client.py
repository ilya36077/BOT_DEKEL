import requests
import hashlib
import time
import json
from urllib.parse import urlencode
from settings import settings
import logging

logger = logging.getLogger(__name__)

class AliExpressClient:
    def __init__(self):
        self.app_key = settings.ALI_APP_KEY
        self.app_secret = settings.ALI_APP_SECRET
        self.site_id = settings.SITE_ID
        self.adzone_id = settings.ADZONE_ID

        
    def _generate_signature(self, params):
        """Generate signature for AliExpress API"""
        # Sort parameters alphabetically
        sorted_params = sorted(params.items())
        
        # Create string to sign
        string_to_sign = self.app_secret or ""
        for key, value in sorted_params:
            string_to_sign += f"{key}{value or ''}"
        string_to_sign += self.app_secret or ""
        
        # Generate MD5 hash
        return hashlib.md5(string_to_sign.encode('utf-8')).hexdigest().upper()
    
    def search_products(self, category, keywords=None, max_results=5):
        """Search for products in AliExpress using official API"""
        try:
            # Use the correct API method according to documentation
            params = {
                'app_key': self.app_key,
                'method': 'aliexpress.affiliate.product.query',  # Correct API method
                'format': 'json',
                'v': '2.0',
                'sign_method': 'md5',
                'timestamp': str(int(time.time() * 1000)),  # Milliseconds timestamp
                'fields': 'commission_rate,discount,evaluate_rate,first_level_category_id,first_level_category_name,lastest_volume,original_price,product_detail_url,product_id,product_main_image_url,product_small_image_urls,product_title,product_video_url,promotion_available_time,promotion_link,sale_price,second_level_category_id,second_level_category_name,shop_id,shop_url,target_app_sale_price,target_app_sale_price_currency,target_original_price,target_original_price_currency,target_sale_price,target_sale_price_currency',
                'keywords': keywords or self._get_category_keywords(category),
                'category_ids': self._get_category_id(category),
                'sort': 'SALE_PRICE_ASC',
                'page_size': min(max_results, 50),  # Max 50 per request
                'page_no': 1,
                'target_currency': 'USD',
                'target_language': 'EN',
                'tracking_id': self.adzone_id,
                'ship_to_country': 'US'
            }
            
            # Generate signature
            params['sign'] = self._generate_signature(params)
            
            # Use correct API endpoint
            base_url = "https://api-sg.aliexpress.com/sync"
            response = requests.get(base_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"API Response: {json.dumps(data, indent=2)}")
            
            # Handle the correct response structure
            if 'aliexpress_affiliate_product_query_response' in data:
                result = data['aliexpress_affiliate_product_query_response']['resp_result']
                if result.get('result') and result['result'].get('products'):
                    products = []
                    for product in result['result']['products']:
                        if self._is_valid_product(product):
                            formatted_product = self._format_product(product)
                            if formatted_product:
                                products.append(formatted_product)
                    
                    logger.info(f"Found {len(products)} valid products for category: {category}")
                    return products
                else:
                    logger.warning(f"No products found for category: {category}")
                    return []
            else:
                logger.error(f"Unexpected API response structure: {data}")
                return []
                
        except Exception as e:
            logger.error(f"Error searching products for category {category}: {str(e)}")
            return []
    
    def _get_category_id(self, category):
        """Get AliExpress category ID based on our category name"""
        # This is a simplified mapping - you might need to expand this
        category_mapping = {
            'smarthome': '509',        # Consumer Electronics
            'phone_accessories': '509', # Consumer Electronics
            'tactical': '21',          # Sports & Entertainment
            'pets': '1420',           # Pet Products
            'fitness': '21',          # Sports & Entertainment
            'gifts': '36',            # Jewelry & Accessories
            'outdoor_gear': '21',     # Sports & Entertainment
            'study': '1420',          # Office Products
            'toys': '26',             # Toys & Hobbies
            'modesty_beauty': '18',   # Beauty & Health
            'gaming': '509',          # Consumer Electronics
            'tools': '1420',          # Tools
            'makeup': '18',           # Beauty & Health
            'office_home': '15',      # Home & Garden
            'mens_clothing': '30',    # Men's Clothing
            'deals_heb': '509',       # Consumer Electronics
            'deals_en': '509',        # Consumer Electronics
            'secret_deals': '509',    # Consumer Electronics
            'digital_gear': '21'      # Sports & Entertainment
        }
        return category_mapping.get(category, '509')  # Default to electronics
    
    def _get_category_keywords(self, category):
        """Get relevant keywords for category search"""
        keywords_mapping = {
            'smarthome': 'smart home automation wifi',
            'phone_accessories': 'phone case charger cable',
            'tactical': 'tactical gear military outdoor',
            'pets': 'pet supplies dog cat toy',
            'fitness': 'fitness equipment exercise workout',
            'gifts': 'gift present unique creative',
            'outdoor_gear': 'outdoor camping hiking gear',
            'study': 'study supplies notebook pen',
            'toys': 'toys kids children educational',
            'modesty_beauty': 'beauty skincare makeup modest',
            'gaming': 'gaming accessories keyboard mouse',
            'tools': 'tools hardware diy repair',
            'makeup': 'makeup cosmetics beauty',
            'office_home': 'home office desk organizer',
            'mens_clothing': 'men clothing shirt pants',
            'deals_heb': 'deals discount sale',
            'deals_en': 'deals discount sale',
            'secret_deals': 'flash sale limited time',
            'digital_gear': 'digital electronics gadget'
        }
        return keywords_mapping.get(category, category)
    
    def _is_valid_product(self, product):
        """Check if product is valid for posting"""
        try:
            # Check if product has required fields (updated field names)
            required_fields = ['product_id', 'product_title', 'product_main_image_url']
            for field in required_fields:
                if not product.get(field):
                    return False
            
            # Check prices using new field names
            original_price = float(product.get('target_original_price', 0))
            current_price = float(product.get('target_sale_price', 0))
            
            # Must have a valid current price
            if current_price <= 0:
                return False
            
            # Check if product has a reasonable discount (at least 10%)
            if original_price > 0:
                discount_percent = ((original_price - current_price) / original_price) * 100
                if discount_percent < 10:  # Less than 10% discount
                    return False
            
            # Check if price is reasonable (not too expensive)
            if current_price > 100:  # Skip products over $100
                return False
            
            # Check if product has good evaluation rate
            evaluate_rate = float(product.get('evaluate_rate', 0))
            if evaluate_rate < 4.0:  # Skip products with low ratings
                return False
                
            return True
            
        except Exception as e:
            logger.error(f"Error validating product: {str(e)}")
            return False
    
    def _format_product(self, product):
        """Format product data for our use"""
        try:
            # Use new field names from API response
            original_price = float(product.get('target_original_price', 0))
            current_price = float(product.get('target_sale_price', 0))
            
            discount_percent = 0
            if original_price > 0:
                discount_percent = ((original_price - current_price) / original_price) * 100
            
            # Use promotion_link if available, otherwise generate affiliate link
            affiliate_link = product.get('promotion_link')
            if not affiliate_link:
                affiliate_link = self._generate_affiliate_link(product['product_id'])
            
            return {
                'ali_id': str(product['product_id']),
                'title': product['product_title'],
                'price': current_price,
                'original_price': original_price,
                'discount': round(discount_percent, 1),
                'image_url': product['product_main_image_url'],
                'aff_link': affiliate_link,
                'commission_rate': product.get('commission_rate', 0),
                'evaluate_rate': product.get('evaluate_rate', 0),
                'volume': product.get('lastest_volume', 0),
                'category': product.get('first_level_category_name', ''),
                'shop_url': product.get('shop_url', ''),
                'detail_url': product.get('product_detail_url', ''),
                'currency': product.get('target_sale_price_currency', 'USD')
            }
        except Exception as e:
            logger.error(f"Error formatting product: {str(e)}")
            return None
    
    def _generate_affiliate_link(self, product_id):
        """Generate affiliate link using AliExpress API"""
        try:
            # Use the official promotion link generation API
            params = {
                'app_key': self.app_key,
                'method': 'aliexpress.affiliate.link.generate',
                'format': 'json',
                'v': '2.0',
                'sign_method': 'md5',
                'timestamp': str(int(time.time() * 1000)),
                'promotion_link_type': '0',  # Default promotion link
                'source_values': f"https://www.aliexpress.com/item/{product_id}.html",
                'tracking_id': self.adzone_id
            }
            
            # Generate signature
            params['sign'] = self._generate_signature(params)
            
            # Make API request
            base_url = "https://api-sg.aliexpress.com/sync"
            response = requests.get(base_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract promotion link from response
            if 'aliexpress_affiliate_link_generate_response' in data:
                result = data['aliexpress_affiliate_link_generate_response']['resp_result']
                if result.get('result') and result['result'].get('promotion_links'):
                    promotion_links = result['result']['promotion_links']
                    if promotion_links and len(promotion_links) > 0:
                        return promotion_links[0].get('promotion_link', '')
            
            # Fallback to basic affiliate link structure
            base_url = "https://s.click.aliexpress.com/deep_link.htm"
            fallback_params = {
                'aff_short_key': self.app_key,
                'dl_target_url': f"https://www.aliexpress.com/item/{product_id}.html",
                'site_id': self.site_id,
                'adzone_id': self.adzone_id
            }
            
            return f"{base_url}?{urlencode(fallback_params)}"
            
        except Exception as e:
            logger.error(f"Error generating affiliate link: {str(e)}")
            return f"https://www.aliexpress.com/item/{product_id}.html"
    
    def get_hot_deals(self, category):
        """Get hot deals for a specific category"""
        # Add trending keywords for better results
        trending_keywords = {
            'electronics': ['wireless', 'bluetooth', 'smart', 'portable'],
            'fashion': ['trendy', 'stylish', 'fashion', 'designer'],
            'home': ['modern', 'decorative', 'practical', 'storage'],
            'beauty': ['natural', 'organic', 'anti-aging', 'skincare'],
            'sports': ['fitness', 'training', 'outdoor', 'exercise'],
            'toys': ['educational', 'creative', 'fun', 'learning'],
            'automotive': ['car', 'vehicle', 'accessory', 'maintenance'],
            'health': ['wellness', 'fitness', 'nutrition', 'supplement'],
            'garden': ['plant', 'flower', 'gardening', 'outdoor'],
            'office': ['desk', 'organizer', 'productivity', 'work'],
            'pet': ['pet', 'dog', 'cat', 'accessory'],
            'baby': ['baby', 'toddler', 'safety', 'educational'],
            'jewelry': ['fashion', 'trendy', 'elegant', 'accessory'],
            'tools': ['professional', 'diy', 'handy', 'utility'],
            'outdoor': ['camping', 'hiking', 'adventure', 'nature'],
            'kitchen': ['cooking', 'baking', 'utensil', 'appliance'],
            'bathroom': ['bath', 'shower', 'hygiene', 'accessory'],
            'lighting': ['led', 'modern', 'decorative', 'energy-saving']
        }
        
        keywords = trending_keywords.get(category, [category])
        
        # Try different keywords to find good deals
        for keyword in keywords:
            products = self.search_products(category, keyword, settings.MAX_PRODUCTS_PER_SEARCH)
            if products:
                return products
        
        # Fallback to basic category search
        return self.search_products(category, max_results=settings.MAX_PRODUCTS_PER_SEARCH) 