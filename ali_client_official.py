#!/usr/bin/env python3
"""
Official AliExpress API Client using the official SDK
This replaces our custom implementation with the official one
"""

import iop
import json
import logging
from settings import settings, CATEGORY_SPECS, CategorySpec
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

class AliExpressOfficialClient:
    def __init__(self):
        """Initialize with official AliExpress SDK"""
        self.app_key = settings.ALI_APP_KEY
        self.app_secret = settings.ALI_APP_SECRET
        self.access_token = getattr(settings, 'ALI_ACCESS_TOKEN', None)  # Optional
        self.tracking_id = getattr(settings, 'ALI_TRACKING_ID', None)   # Optional
        
        # Initialize official SDK client
        # Use production URL: https://api-sg.aliexpress.com/sync
        self.client = iop.IopClient(
            'https://api-sg.aliexpress.com/sync',
            self.app_key,
            self.app_secret
        )
        
        logger.info("AliExpress Official SDK Client initialized")
    
    def search_products(self, category: str, keywords: Optional[str] = None, max_results: int = 5, page: int = 1) -> List[Dict]:
        # Store current category for product formatting
        self.current_search_category = category
        """Search for products using official API"""
        try:
            # Create request using official SDK
            request = iop.IopRequest('aliexpress.affiliate.product.query', 'POST')
            request.set_simplify()
            
            # Add parameters
            search_keywords = keywords or self._build_keywords_for_category(category)
            # Block generic searches for unknown slugs (no explicit keywords provided)
            if not keywords and category not in CATEGORY_SPECS:
                logger.error(f"Unknown category slug '{category}'. Refusing generic search.")
                return []
            request.add_api_param('keywords', search_keywords)
            # Constrain by category only when mapping is reliable
            category_id = self._get_category_id(category)
            if category_id:
                request.add_api_param('category_ids', category_id)
            request.add_api_param('sort', 'LAST_VOLUME_DESC')  # Prioritize recent order volume
            request.add_api_param('page_size', min(max_results, 50))
            request.add_api_param('page_no', page)
            request.add_api_param('target_currency', 'ILS')
            request.add_api_param('target_language', 'EN')  # Force English content for consistency
            request.add_api_param('ship_to_country', 'IL')  # Availability/prices for Israel
            # Add tracking_id if available
            if self.tracking_id:
                request.add_api_param('tracking_id', self.tracking_id)
            
            # Execute request
            response = self.client.execute(request, self.access_token)

            # Evaluate response codes and handle 405 as empty page, not an error
            resp = response.body.get('resp_result') if response.body else None
            if not resp:
                logger.error(f"API bad structure: {response.body}")
                return []

            code = resp.get('resp_code')
            if code == 200:
                pass  # continue to parsing
            elif code == 405:
                logger.info("Empty page (405) – no results for this query/page")
                return []
            else:
                logger.error(f"API Error {code}: {resp.get('resp_msg')}")
                return []
            
            # Parse response
            if response.body and 'resp_result' in response.body:
                result = response.body['resp_result']
                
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
                logger.error(f"Unexpected API response structure")
                return []
                
        except Exception as e:
            logger.error(f"Error searching products for category {category}: {str(e)}")
            return []
    
    def generate_affiliate_link(self, product_url: str) -> str:
        """Generate affiliate link using official API; prefer short link if provided."""
        try:
            # Create request for link generation
            request = iop.IopRequest('aliexpress.affiliate.link.generate', 'POST')
            request.set_simplify()
            
            # Add parameters
            request.add_api_param('promotion_link_type', '0')
            request.add_api_param('source_values', product_url)
            if self.tracking_id:
                request.add_api_param('tracking_id', self.tracking_id)
            
            # Execute request
            response = self.client.execute(request, self.access_token)
            
            # Check for errors
            if response.code != "0":
                logger.error(f"Link generation error: {response.code} - {response.message}")
                return product_url  # Return original URL as fallback
            
            # Parse response
            if response.body and 'aliexpress_affiliate_link_generate_response' in response.body:
                result = response.body['aliexpress_affiliate_link_generate_response']['resp_result']
                
                if result.get('result') and result['result'].get('promotion_links'):
                    promotion_links = result['result']['promotion_links']
                    if promotion_links and len(promotion_links) > 0:
                        link_info = promotion_links[0]
                        # Prefer short link if any known key is present
                        for key in (
                            'promotion_short_link',
                            'short_promotion_link',
                            'shortLinkUrl',
                            'short_url',
                            'shortUrl',
                        ):
                            short_val = link_info.get(key)
                            if short_val:
                                return short_val
                        return link_info.get('promotion_link', product_url)
            
            return product_url  # Fallback to original URL
            
        except Exception as e:
            logger.error(f"Error generating affiliate link: {str(e)}")
            return product_url
    
    def _get_category_id(self, category: str) -> str:
        """Get AliExpress category ID based on our category name"""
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
            # Avoid Beauty category which tends to return cosmetics; rely on keywords instead
            'modesty_beauty': '',
            'gaming': '509',          # Consumer Electronics
            'tools': '1420',          # Tools
            'makeup': '18',           # Beauty & Health
            'office_home': '15',      # Home & Garden
            'mens_clothing': '30',    # Men's Clothing
            'deals_heb': '509',       # Consumer Electronics
            'deals_en': '509',        # Consumer Electronics
            'secret_deals': '509',    # Consumer Electronics
            'fishing_gear': '21'      # Sports & Entertainment
        }
        # Do not default to a generic category; return None if unknown
        return category_mapping.get(category)
    
    def _get_category_keywords(self, category: str) -> str:
        """Get relevant keywords for category search"""
        keywords_mapping = {
            'smarthome': 'smart home device wifi switch tuya sensor smart plug zigbee hub',
            'phone_accessories': 'phone case screen protector tempered glass film usb-c cable magsafe charger wireless charger power bank car mount holder tripod selfie ring light earphones earbuds bluetooth headset',
            'office_home': 'desktop organizer led desk lamp ergonomic chair cushion',
            'tactical': 'tactical flashlight molle backpack survival knife 1000lm torch',
            'fitness': 'resistance bands yoga mat adjustable dumbbell smart jump rope',
            'outdoor_gear': 'camping tent portable gas stove hiking pole waterproof hammock',
            'fishing_gear': 'spinning reel braided fishing line lure set telescopic rod',
            'gaming': 'mechanical keyboard rgb gaming mouse wireless headset 7.1 gamepad controller ps5 xbox switch pc monitor mousepad laptop stand gaming chair microphone webcam streamer',
            'toys': 'rc car remote control car drone quadcopter helicopter mini drone doll plush board game puzzle jigsaw lego building blocks bricks robot toy kids',
            'study': 'backpack school gel pens set ipad stylus desk whiteboard',
            'pets': 'dog leash collar harness cat water fountain feeder bowl litter scooper grooming brush shampoo nail clipper bed crate carrier poop bag scratcher toy',
            'gifts': 'romantic gift box men wallet leather custom photo lamp',
            'modesty_beauty': 'modest jewish clothing tzniut tznius dress long sleeve maxi dress high neckline modest skirt pencil skirt a-line midi skirt modest blouse cardigan sweater shell top undershirt layering top shabbat dress evening dress formal dress',
            'makeup': 'liquid foundation matte lipstick set eyeshadow palette beauty blender',
            'mens_clothing': 'men shirt t-shirt polo hoodie sweatshirt jacket coat cargo shorts pants jeans chino suit blazer gym compression set socks belt tie',
            'tools': 'cordless drill ratchet wrench set laser level magnetic screwdriver',
            'deals_heb': 'flash deal best seller coupon center trending gadgets',
            'deals_en': 'flash deal trending gadget hot sale top rated product',
            'secret_deals': 'hidden coupon exclusive price promo code vip deal'
        }
        return keywords_mapping.get(category, category)

    def _build_keywords_for_category(self, slug: str) -> str:
        """Build an OR-based keyword string from CategorySpec when available."""
        spec: CategorySpec | None = CATEGORY_SPECS.get(slug)
        if not spec:
            return self._get_category_keywords(slug)
        must = " OR ".join([f'"{w}"' for w in spec.must_any[:8]]) if spec.must_any else ""
        pos = " OR ".join([f'"{w}"' for w in spec.positives[:5]]) if spec.positives else ""
        return f"({must}) ({pos})" if must and pos else f"({must})" if must else (pos or self._get_category_keywords(slug))

    def _build_targeted_queries_for_category(self, slug: str, max_queries: int = 12) -> List[str]:
        """Generate targeted query phrases: core anchor + specific secondary terms.
        Example: for gaming → ["gaming keyboard", "gaming mouse", ...].
        Falls back to simple OR keywords if spec is missing.
        """
        spec: CategorySpec | None = CATEGORY_SPECS.get(slug)
        if not spec:
            return [self._get_category_keywords(slug)]

        # 1) Curated multi-term phrases per category (anchor + 2-3 terms) for high precision
        curated_query_map: Dict[str, List[str]] = {
            'gaming': [
                'gaming mechanical keyboard rgb',
                'gaming mouse wireless dpi',
                'gaming headset 7.1 surround',
                'gaming webcam microphone streaming'
            ],
            'phone_accessories': [
                'phone case shockproof',
                'usb c cable fast charge',
                'magsafe wireless charger',
                'screen protector tempered glass'
            ],
            'smarthome': [
                'smart tuya zigbee switch',
                'smart wifi door window sensor',
                'smart plug energy monitor',
                'smart home alexa google hub'
            ],
            'tactical': [
                'tactical flashlight 1000lm waterproof',
                'tactical molle backpack',
                'tactical survival knife edc'
            ],
            'pets': [
                'dog leash harness reflective',
                'cat water fountain automatic',
                'pet feeder automatic dispenser'
            ],
            'fitness': [
                'fitness resistance bands set',
                'adjustable dumbbell home workout',
                'yoga mat non slip'
            ],
            'gifts': [
                'romantic gift custom engraved',
                'men wallet leather gift',
                'led photo lamp gift'
            ],
            'office_home': [
                'desktop organizer storage',
                'led desk lamp adjustable',
                'ergonomic chair cushion'
            ],
            'outdoor_gear': [
                'camping tent waterproof',
                'portable gas stove',
                'hammock lightweight'
            ],
            'study': [
                'school backpack waterproof',
                'gel pens set',
                'whiteboard organizer'
            ],
            'toys': [
                'rc car remote control',
                'mini drone quadcopter',
                'lego compatible building blocks'
            ],
            'makeup': [
                'matte lipstick set',
                'liquid foundation long lasting',
                'eyeshadow palette waterproof'
            ],
            'mens_clothing': [
                'men t shirt cotton',
                'mens cargo shorts',
                'men blazer slim fit'
            ],
            'modesty_beauty': [
                'modest dress long sleeve',
                'jewish modest skirt midi',
                'modest blouse high neckline'
            ],
        }

        curated = curated_query_map.get(slug, [])

        core_anchor_map: Dict[str, List[str]] = {
            'gaming': ['gaming'],
            'phone_accessories': ['phone', 'iphone', 'samsung'],
            'smarthome': ['smart', 'tuya', 'zigbee'],
            'tactical': ['tactical'],
            'pets': ['pet', 'dog', 'cat'],
            'fitness': ['fitness', 'gym', 'yoga'],
            'gifts': ['gift', 'present'],
            'office_home': ['desk', 'office'],
            'outdoor_gear': ['camping', 'hiking'],
            'study': ['school', 'study'],
            'toys': ['toy', 'rc'],
            'makeup': ['makeup'],
            'mens_clothing': ['men', 'mens'],
            'modesty_beauty': ['modest', 'jewish'],
        }

        anchors = core_anchor_map.get(slug) or (spec.must_any[:2] if spec.must_any else [])
        secondaries_source: List[str] = []
        if spec.must_any:
            secondaries_source.extend(spec.must_any)
        if spec.positives:
            secondaries_source.extend(spec.positives)

        normalized_anchors = {a.lower() for a in anchors if a}
        seen = set()
        secondaries: List[str] = []
        for term in secondaries_source:
            t = (term or '').strip().lower()
            if not t or t in normalized_anchors or t in seen:
                continue
            seen.add(t)
            secondaries.append(t)

        phrases: List[str] = []
        # Start with curated phrases (3-4 highly targeted queries)
        phrases.extend(curated[:4])
        for a in anchors:
            a_low = a.lower()
            picks = [s for s in secondaries if 2 <= len(s) <= 20][: max(3, min(6, max_queries // max(1, len(anchors))))]
            for s in picks:
                phrases.append(f"{a_low} {s}")
        if not phrases and anchors:
            phrases = anchors[:3]

        unique_phrases: List[str] = []
        seenp = set()
        for p in phrases:
            if p not in seenp:
                seenp.add(p)
                unique_phrases.append(p)
            if len(unique_phrases) >= max_queries:
                break
        return unique_phrases or [self._get_category_keywords(slug)]
    
    def _get_generic_category_terms(self, category: str) -> str:
        """Get generic terms for broader category search"""
        generic_terms = {
            'smarthome': 'smart home wifi automation iot',
            'phone_accessories': 'phone mobile accessories protection',
            'office_home': 'office desk home workspace ergonomic',
            'tactical': 'tactical military outdoor survival',
            'fitness': 'fitness exercise workout gym equipment',
            'outdoor_gear': 'outdoor camping hiking adventure gear',
            'fishing_gear': 'fishing tackle rod reel bait',
            'gaming': 'gaming keyboard mouse headset rgb',
            'toys': 'toy kids children educational play',
            'study': 'school study office supplies stationery',
            'pets': 'pet dog cat animal supplies care',
            'gifts': 'gift present romantic custom personalized',
            'modesty_beauty': 'modest jewish clothing tzniut tznius dress long sleeve skirt blouse shirt formal wear',
            'makeup': 'makeup cosmetics beauty foundation lipstick',
            'mens_clothing': 'men clothing fashion shirt pants blazer',
            'tools': 'tools drill hardware repair professional',
            'deals_heb': 'deal sale discount trending gadget',
            'deals_en': 'deal sale trending hot popular',
            'secret_deals': 'exclusive hidden vip premium deal'
        }
        return generic_terms.get(category, category)
    
    def _get_negative_keywords(self, category: str) -> List[str]:
        """Get negative keywords to filter out unwanted products by category"""
        negative_keywords = {
            'modesty_beauty': [
                # Exclude cosmetics/beauty items
                'makeup', 'cosmetic', 'lipstick', 'foundation', 'eyeshadow',
                'mascara', 'nail polish', 'perfume', 'fragrance', 'beauty cream',
                'face mask', 'serum', 'cleanser', 'moisturizer', 'sunscreen',
                'hair dye', 'shampoo', 'conditioner', 'hair oil', 'styling gel'
            ],
            'gaming': [
                # Exclude stationery from gaming
                'pen', 'pencil', 'gel pen', 'notebook', 'stationery', 'sticker',
                'calligraphy', 'brush', 'marker', 'highlighter'
            ],
            'phone_accessories': [
                # Exclude stickers/decals/skins and non-accessory paper items
                'sticker', 'stickers', 'decal', 'decals', 'skin', 'skins', 'vinyl',
                'wall sticker', 'cute sticker', 'cartoon sticker', 'anime sticker',
                'paper', 'notebook', 'diary', 'planner', 'keycap', 'key caps'
            ],
            'toys': [
                # Exclude unrelated adult items and cosmetics
                'lingerie', 'sexy', 'adult', 'cosmetic', 'makeup', 'skincare'
            ],
            'mens_clothing': [
                # Exclude women/kids and cosmetics
                'women', 'female', 'girl', 'kids', 'dress', 'skirt', 'bra',
                'leggings', 'makeup', 'lipstick', 'cosmetic'
            ],
            'pets': [
                # Exclude pet costumes/clothing
                'costume', 'costumes', 'outfit', 'outfits', 'clothes', 'clothing',
                'dress', 'skirt', 'tutu', 'hat', 'sweater', 'hoodie', 'cosplay', 'suit'
            ],
        }
        return negative_keywords.get(category, [])
    
    def _filter_by_category_relevance(self, products: List[Dict], category: str) -> List[Dict]:
        """Tiered quality + flexible relevance filter.
        - Quality Tiers:
          T1: rating>=4.5, orders>=100, discount>=30
          T2: rating>=4.2, orders>=50,  discount>=20
          T3: rating>=4.0, orders>=20,  discount>=15
        - Relevance: require at least 2 hits from must/positives/basic terms and score >= 2.5.
          Score = 2*must_hits + 1*pos_hits + 0.5*basic_hits (bonus for more keywords).
        - Hard blocks/negatives and price_range are enforced strictly.
        """
        if not products:
            return []

        spec: CategorySpec | None = CATEGORY_SPECS.get(category)

        def title_of(prod: Dict) -> str:
            return (prod.get('title') or prod.get('product_title') or '').lower()

        def quality_tier(prod: Dict) -> int:
            rating = float(prod.get('rating') or prod.get('evaluate_rate') or 0)
            orders = int(prod.get('review_count') or prod.get('volume') or 0)
            discount = float(prod.get('discount') or 0)

            if rating >= 4.5 and orders >= 100 and discount >= 30:
                return 1
            if rating >= 4.2 and orders >= 50 and discount >= 20:
                return 2
            if rating >= 4.0 and orders >= 20 and discount >= 15:
                return 3
            return 0

        def within_price_range(prod: Dict) -> bool:
            price = float(prod.get('price') or 0)
            if spec and spec.price_range:
                low, high = spec.price_range
                return low <= price <= high
            return price > 0

        def passes_text_relevance(prod: Dict) -> tuple[bool, float, int, int, int]:
            t = title_of(prod)
            # Hard blocks first
            if spec and spec.hard_block and any((b or '').lower() in t for b in spec.hard_block):
                return (False, 0.0, 0, 0, 0)
            # Negatives
            negatives = set(spec.negatives) if spec else set(self._get_negative_keywords(category))
            if any((n or '').lower() in t for n in negatives if n):
                return (False, 0.0, 0, 0, 0)

            must_any = [w.lower() for w in (spec.must_any if spec else []) if w]
            positives = [w.lower() for w in (spec.positives if spec else []) if w]
            basic_terms = (self._get_category_keywords(category) or '').lower().split()

            must_hits = sum(1 for w in must_any if w in t)
            pos_hits = sum(1 for w in positives if w in t)
            basic_hits = sum(1 for w in basic_terms if len(w) > 2 and w in t)

            # Special anchor for pets to avoid unrelated items
            if category == 'pets' and (must_hits + pos_hits + basic_hits) < 2:
                animal_anchors = ['pet', 'dog', 'cat', 'puppy', 'kitten', 'canine', 'feline']
                if not any(a in t for a in animal_anchors):
                    return (False, 0.0, 0, 0, 0)

            total_hits = must_hits + pos_hits + basic_hits
            score = 2.0 * must_hits + 1.0 * pos_hits + 0.5 * basic_hits
            if total_hits < 2 or score < 2.5:
                return (False, score, must_hits, pos_hits, basic_hits)
            return (True, score, must_hits, pos_hits, basic_hits)

        candidates: List[tuple[int, float, Dict]] = []
        for p in products:
            # Enforce price range and gaming API mis-categorization
            if not within_price_range(p):
                continue
            api_cat = (p.get('first_level_category_name') or '').lower()
            if category == 'gaming' and any(x in api_cat for x in ['office', 'school', 'stationery', 'education']):
                continue

            ok_rel, rel_score, _, _, _ = passes_text_relevance(p)
            if not ok_rel:
                continue

            tier = quality_tier(p)
            if tier == 0:
                continue
            candidates.append((tier, rel_score, p))

        # Prefer T1 then T2 then T3, and within each sort by relevance, rating, orders, discount desc, price asc
        def sort_key(item: tuple[int, float, Dict]):
            tier, rel, x = item
            rating = float(x.get('rating') or x.get('evaluate_rate') or 0)
            orders = int(x.get('review_count') or x.get('volume') or 0)
            discount = float(x.get('discount') or 0)
            price = float(x.get('price') or 9_999)
            return (tier, -rel, -rating, -orders, -discount, price)

        candidates.sort(key=sort_key)
        return [p for _, __, p in candidates]

    def _soft_category_filter(self, products: List[Dict], category: str) -> List[Dict]:
        """Lenient filter: keep items that show at least one clear category signal,
        while respecting hard blocks/negatives. Used only as a fallback.
        Signals considered:
        - Any spec.must_any hit OR any spec.positives hit OR any basic keyword hit.
        """
        if not products:
            return []

        spec: CategorySpec | None = CATEGORY_SPECS.get(category)

        def title_of(prod: Dict) -> str:
            return (prod.get('title') or prod.get('product_title') or '').lower()

        def keep(prod: Dict) -> bool:
            t = title_of(prod)
            # Block on hard blocks
            if spec and spec.hard_block and any(b for b in spec.hard_block if b and b.lower() in t):
                return False
            # Block on negatives
            negatives = set(spec.negatives) if spec else set(self._get_negative_keywords(category))
            if any(n for n in negatives if n and n.lower() in t):
                return False

            basic_terms = (self._get_category_keywords(category) or '').lower().split()
            must_hits = sum(1 for w in (spec.must_any if spec else []) if w and w.lower() in t)
            pos_hits = sum(1 for w in (spec.positives if spec else []) if w and w.lower() in t)
            basic_hits = sum(1 for w in basic_terms if len(w) > 2 and w in t)

            return (must_hits >= 1) or (pos_hits >= 1) or (basic_hits >= 1)

        kept = [p for p in products if keep(p)]

        def fb_key(x: Dict):
            rating = float(x.get('rating') or x.get('evaluate_rate') or 0)
            orders = int(x.get('review_count') or x.get('volume') or 0)
            discount = float(x.get('discount') or 0)
            price = float(x.get('price') or 9_999)
            return (-rating, -orders, -discount, price)

        return sorted(kept, key=fb_key)
    
    def _is_valid_product(self, product: Dict) -> bool:
        """Strict quality gate for products. Uses CategorySpec when available."""
        try:
            # Mandatory fields
            for f in ['product_id', 'product_title', 'product_main_image_url', 'target_sale_price']:
                if not product.get(f):
                    return False

            price = float(product.get('target_sale_price', 0))
            original = float(product.get('target_original_price', 0))

            # Rating gate
            rate_raw = product.get('evaluate_rate', '0')
            rate_5 = self._parse_evaluate_rate(rate_raw)
            current_cat = getattr(self, 'current_search_category', '')
            spec: CategorySpec | None = CATEGORY_SPECS.get(current_cat)
            min_rating = spec.min_rating if spec else 4.2
            if rate_5 < min_rating:
                return False

            # Recent orders threshold
            orders = int(product.get('lastest_volume', 0) or 0)
            min_orders = spec.min_orders if spec else 15
            if orders < min_orders:
                return False

            # Reasonable discount
            if original > 0:
                discount = ((original - price) / original) * 100
                min_discount = 20
                if discount < min_discount:
                    return False

            # Category-specific price bands (ILS)
            if spec and spec.price_range:
                low, high = spec.price_range
                if price < low or price > high:
                    return False
            else:
                max_by_cat = {
                    'gaming': 350, 'fitness': 300, 'tactical': 500,
                    'phone_accessories': 180, 'tools': 500, 'pets': 300,
                }
                min_by_cat = {
                    'gaming': 40, 'fitness': 30, 'tactical': 30,
                    'phone_accessories': 20, 'tools': 30, 'pets': 20,
                }
                if price < min_by_cat.get(current_cat, 20) or price > max_by_cat.get(current_cat, 600):
                    return False

            # Block mis-categorized API categories for gaming
            api_cat = (product.get('first_level_category_name') or '').lower()
            if current_cat == 'gaming' and any(x in api_cat for x in ['office', 'school', 'stationery', 'education']):
                return False

            return True
        except Exception as e:
            logger.error(f"Error validating product: {e}")
            return False
    
    def _parse_evaluate_rate(self, evaluate_rate_raw):
        """Parse evaluate_rate handling both percentage and numeric formats"""
        try:
            if not evaluate_rate_raw or evaluate_rate_raw == '0':
                return 0
            
            evaluate_rate_clean = str(evaluate_rate_raw).replace('%', '')
            evaluate_rate = float(evaluate_rate_clean)
            
            # If it's a percentage (>5), convert to 5-point scale
            if evaluate_rate > 5:
                evaluate_rate = evaluate_rate / 20  # Convert 100% scale to 5-point scale
            
            return round(evaluate_rate, 1)
        except (ValueError, TypeError):
            return 0
    
    def _format_product(self, product: Dict) -> Optional[Dict]:
        """Format product data for our use"""
        try:
            # Use new field names from API response
            original_price = float(product.get('target_original_price', 0))
            current_price = float(product.get('target_sale_price', 0))
            
            discount_percent = 0
            if original_price > 0:
                discount_percent = ((original_price - current_price) / original_price) * 100
            
            # Use promotion_link if available, otherwise generate affiliate link
            product_url = product.get('product_detail_url', f"https://www.aliexpress.com/item/{product['product_id']}.html")
            affiliate_link = product.get('promotion_link')
            if not affiliate_link:
                affiliate_link = self.generate_affiliate_link(product_url)
            
            # Extract additional product details for AI content generation
            product_description = product.get('product_detail_url', '')
            product_small_images = product.get('product_small_image_urls', [])
            product_video_url = product.get('product_video_url', '')
            
            # Parse product title for features/specifications based on category
            title_lower = product['product_title'].lower()
            title_parts = product['product_title'].split()
            potential_specs = []
            potential_features = []
            
            # Category-specific specifications and features
            category_specs = {
                'electronics': ['4k', '1080p', 'hd', 'bluetooth', 'wifi', 'usb', 'led', 'lcd', 'oled', 'hdmi'],
                'smarthome': ['wifi', 'smart', 'app', 'remote', 'voice', 'alexa', 'google', 'tuya', 'zigbee'],
                'gaming': ['rgb', 'mechanical', '7.1', 'wireless', 'dpi', 'gaming', 'fps', 'hz', 'response'],
                'fitness': ['waterproof', 'heart rate', 'gps', 'bluetooth', 'rechargeable', 'steps', 'calories'],
                'phone_accessories': ['fast', 'charging', 'wireless', 'magsafe', 'usb-c', 'lightning', 'tempered'],
                'fishing_gear': ['spinning', 'telescopic', 'carbon', 'saltwater', 'freshwater', 'lure', 'bait']
            }
            
            category_features = {
                'electronics': ['smart', 'wireless', 'portable', 'rechargeable', 'waterproof', 'compact'],
                'smarthome': ['automatic', 'remote', 'smart', 'voice control', 'app control', 'energy saving'],
                'gaming': ['rgb', 'mechanical', 'wireless', 'ergonomic', 'professional', 'gaming'],
                'fitness': ['waterproof', 'lightweight', 'durable', 'comfortable', 'adjustable', 'portable'],
                'phone_accessories': ['protective', 'durable', 'transparent', 'shockproof', 'scratch resistant'],
                'fishing_gear': ['durable', 'lightweight', 'corrosion resistant', 'portable', 'professional']
            }
            
            # Get category from the search (you'll need to pass this)
            search_category = getattr(self, 'current_search_category', 'electronics')
            
            # Extract specs and features
            specs_to_find = category_specs.get(search_category, category_specs['electronics'])
            features_to_find = category_features.get(search_category, category_features['electronics'])
            
            for spec in specs_to_find:
                if spec in title_lower:
                    # Find the actual word in the title that contains this spec
                    for part in title_parts:
                        if spec in part.lower():
                            potential_specs.append(part)
                            break
            
            for feature in features_to_find:
                if feature in title_lower:
                    # Find the actual word in the title that contains this feature
                    for part in title_parts:
                        if feature in part.lower():
                            potential_features.append(part)
                            break
            
            return {
                'ali_id': str(product['product_id']),
                'title': product['product_title'],
                'price': current_price,
                'original_price': original_price,
                'discount': round(discount_percent, 1),
                'image_url': product['product_main_image_url'],
                'aff_link': affiliate_link,
                'commission_rate': product.get('commission_rate', 0),
                'evaluate_rate': self._parse_evaluate_rate(product.get('evaluate_rate', 0)),
                'volume': product.get('lastest_volume', 0),
                'category': product.get('first_level_category_name', ''),
                'shop_url': product.get('shop_url', ''),
                'store_id': product.get('shop_id', ''),
                'brand': product.get('brand_name', ''),
                'detail_url': product_url,
                'currency': product.get('target_sale_price_currency', 'ILS'),
                # Additional details for AI content generation
                'description': product.get('product_title', ''),  # Use title as description for now
                'specifications': potential_specs[:5],  # Top 5 specs found
                'features': potential_features[:5],      # Top 5 features found
                'rating': self._parse_evaluate_rate(product.get('evaluate_rate', 0)),
                'review_count': product.get('lastest_volume', 0),
                'shop_name': product.get('shop_id', ''),
                'product_images': product_small_images[:3],  # Additional images
                'video_url': product_video_url
            }
        except Exception as e:
            logger.error(f"Error formatting product: {str(e)}")
            return None
    
    def get_hot_deals(self, category: str, max_results: int = 50) -> List[Dict]:
        """Get hot deals for a specific category (no random fallbacks)."""
        try:
            if category not in CATEGORY_SPECS:
                logger.error(f"Unknown category slug '{category}' – add to CATEGORY_SPECS")
                return []
            all_products = []
            
            # Strategy 1: Targeted anchor+secondary phrases per category
            logger.info(f"Starting targeted search for {category}...")
            targeted_queries = self._build_targeted_queries_for_category(category, max_queries=12)
            for phrase in targeted_queries:
                for page in range(1, 4):  # 3 pages per targeted phrase
                    products = self.search_products(category, keywords=phrase, max_results=30, page=page)
                    if products:
                        all_products.extend(products)
                        logger.info(f"Phrase '{phrase}' page {page}: Found {len(products)} products")
                    if len(all_products) >= max_results * 2:
                        break
                if len(all_products) >= max_results * 2:
                    break
            
            # Strategy 2: Multiple keyword searches
            trending_keywords = [
                self._get_category_keywords(category),
                self._get_generic_category_terms(category),
                'discount sale',
                'hot deal',
                'clearance',
                'flash sale',
                'limited time'
            ]
            
            for keyword in trending_keywords:
                if keyword and len(all_products) < max_results * 2:  # Allow even more products
                    logger.info(f"Trying keyword '{keyword}' for {category}")
                    for page in range(1, 6):  # 5 pages per keyword for more diversity
                        products = self.search_products(category, keyword, 30, page=page)
                        if products:
                            all_products.extend(products)
                            logger.info(f"Keyword '{keyword}' page {page}: Found {len(products)} products")
                        if len(all_products) >= max_results:
                            break
                    if len(all_products) >= max_results:
                        break
            
            # Strategy 3: Broad search removed for strict relevance; keep within category keywords
            
            # Remove duplicates by ali_id
            seen_ids = set()
            unique_products = []
            for product in all_products:
                if product.get('ali_id') not in seen_ids:
                    seen_ids.add(product.get('ali_id'))
                    unique_products.append(product)
            
            logger.info(f"Total unique products found for {category}: {len(unique_products)}")
            
            if unique_products:
                # Filter by category relevance but keep some even if not perfectly relevant
                relevant_products = self._filter_by_category_relevance(unique_products, category)
                
                # If we have relevant products, great!
                if relevant_products:
                    logger.info(f"Found {len(relevant_products)} relevant products for {category}")
                    return relevant_products[:max_results]
                
                # If no relevant products, use lenient category-constrained fallback
                logger.warning(f"No relevant products for {category}. Using lenient category fallback.")
                fallback = self._soft_category_filter(unique_products, category)
                if fallback:
                    return fallback[:max_results]
                # As a last resort, still enforce at least one basic keyword match
                basic_terms = (self._get_category_keywords(category) or '').lower().split()
                def basic_keep(p: Dict) -> bool:
                    t = (p.get('title') or p.get('product_title') or '').lower()
                    ok = any(w for w in basic_terms if len(w) > 2 and w in t)
                    if category == 'pets':
                        ok = ok and any(a in t for a in ['pet','dog','cat','puppy','kitten','canine','feline'])
                    return ok
                basic_only = [p for p in unique_products if basic_keep(p)]
                if basic_only:
                    return self._soft_category_filter(basic_only, category)[:max_results]
                return []
            
            # This should never happen with our aggressive search
            logger.error(f"CRITICAL: No products found at all for {category} - this should not happen!")
            return []
            
        except Exception as e:
            logger.error(f"Error getting hot deals for {category}: {str(e)}")
            return []
    
    def test_connection(self) -> bool:
        """Test API connection"""
        try:
            # Simple test request
            request = iop.IopRequest('aliexpress.affiliate.product.query', 'POST')
            request.set_simplify()
            request.add_api_param('keywords', 'test')
            request.add_api_param('page_size', 1)
            if self.tracking_id:
                request.add_api_param('tracking_id', self.tracking_id)
            
            response = self.client.execute(request, self.access_token)
            
            # Check if response has valid body and resp_result
            if (response.body and 
                'resp_result' in response.body and 
                response.body['resp_result'].get('resp_code') == 200):
                logger.info("AliExpress API connection test successful")
                return True
            else:
                logger.error(f"API connection test failed: {response.code} - {response.message}")
                logger.error(f"Response body: {response.body}")
                return False
                
        except Exception as e:
            logger.error(f"API connection test error: {str(e)}")
            return False