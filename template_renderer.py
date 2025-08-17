#!/usr/bin/env python3
"""
Template renderer for product messages using Jinja2
"""

import os
import logging
from jinja2 import Environment, FileSystemLoader, Template
from typing import Dict, Any, Optional
import requests
from settings import settings

logger = logging.getLogger(__name__)

class TemplateRenderer:
    def __init__(self):
        """Initialize the template renderer with Jinja2 environment"""
        template_dir = os.path.join(os.path.dirname(__file__), 'templates')
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            trim_blocks=True,
            lstrip_blocks=True
        )
        
    def get_category_emoji(self, category: str) -> str:
        """Get emoji for category"""
        emojis = {
            'electronics': '⚡',
            'smarthome': '🏠',
            'gaming': '🎮',
            'phone_accessories': '📱',
            'fitness': '💪',
            'gifts': '🎁',
            'outdoor_gear': '🏕️',
            'study': '📚',
            'toys': '🧸',
            'modesty_beauty': '👗',
            'tools': '🔧',
            'makeup': '💄',
            'office_home': '🏢',
            'mens_clothing': '👔',
            'deals_heb': '🔥',
            'deals_en': '🔥',
            'secret_deals': '🤫',
            'fishing_gear': '🎣',
            'pets': '🐾'
        }
        return emojis.get(category, '🛍️')
    
    def _shorten_via_isgd(self, url_to_shorten: str) -> str:
        """Best-effort URL shortener using is.gd (no API key required)."""
        try:
            resp = requests.get(
                "https://is.gd/create.php",
                params={"format": "simple", "url": url_to_shorten},
                timeout=8,
            )
            if resp.status_code == 200 and resp.text.startswith("http"):
                return resp.text.strip()
        except Exception:
            pass
        return url_to_shorten

    def generate_short_link(self, raw_url: str) -> str:
        """Generate short link without using AliExpress portals API.
        If `aff_link` or raw URL exists, use it as-is, optionally shorten via is.gd."""
        if not raw_url:
            return ""
        # Keep the link as-is; optionally shorten via is.gd for UX
        try:
            return self._shorten_via_isgd(raw_url)
        except Exception:
            return raw_url
    
    def build_product_context(self, product: Dict[str, Any], category: str, 
                            bullets: list, headline: str, tagline: str) -> Dict[str, Any]:
        """Build template context from product data"""
        
        # Convert USD to ILS
        price_usd = float(product.get('price', 0))
        price_ils = int(price_usd * 3.7)  # Current exchange rate
        
        # Preferred link: aff_link if present; otherwise detail URL. No portals call.
        raw_link = product.get('aff_link') or product.get('detail_url') or product.get('affiliate_url') or product.get('product_detail_url') or ''
        short_link = self.generate_short_link(raw_link) if raw_link else ''
        
        # Determine shipping
        shipping = "עם משלוח חינם ✈️" if category != 'deals_en' else "with free shipping ✈️"
        
        # Handle coupon (if exists)
        coupon_line = ""
        if product.get('coupon_code'):
            if category == 'deals_en':
                coupon_line = f"Use code: {product['coupon_code']} for extra discount"
            else:
                coupon_line = f"השתמשו בקוד: {product['coupon_code']} לקבלת הנחה נוספת"
        
        # Coins line
        coins_line = ""
        if category == 'deals_en':
            coins_line = "Get additional discount with AliExpress coins"
        else:
            coins_line = "ניתן לקבל הנחה נוספת באמצעות מטבעות AliExpress"
        
        # Ensure we have 5 bullets
        while len(bullets) < 5:
            if category == 'deals_en':
                bullets.append("High quality and reliable")
            else:
                bullets.append("איכות גבוהה ואמינות מובטחת")
        
        return {
            'headline_emoji': self.get_category_emoji(category),
            'headline': headline,
            'tagline': tagline,
            'bullet1': bullets[0],
            'bullet2': bullets[1],
            'bullet3': bullets[2],
            'bullet4': bullets[3],
            'bullet5': bullets[4],
            'price': price_usd,
            'price_ils': price_ils,
            'shipping': shipping,
            'coupon_line': coupon_line if coupon_line else None,
            'coins_line': coins_line if coins_line else None,
            'short_link': short_link
        }
    
    def render_message(self, product: Dict[str, Any], category: str, 
                      bullets: list, headline: str, tagline: str) -> str:
        """Render complete message using template"""
        try:
            # Choose template based on category
            template_name = 'base_english.j2' if category == 'deals_en' else 'base_hebrew.j2'
            template = self.env.get_template(template_name)
            
            # Build context
            context = self.build_product_context(product, category, bullets, headline, tagline)
            
            # Render message
            message = template.render(**context)
            
            logger.info(f"Rendered message for {category}: {len(message)} characters")
            return message
            
        except Exception as e:
            logger.error(f"Error rendering template: {str(e)}")
            # Fallback to simple message
            return self._create_fallback_message(product, category)
    
    def _create_fallback_message(self, product: Dict[str, Any], category: str) -> str:
        """Create fallback message if template rendering fails"""
        emoji = self.get_category_emoji(category)
        title = product.get('title', 'מוצר מעולה')
        price = product.get('price', 0)
        price_ils = int(float(price) * 3.7)
        
        if category == 'deals_en':
            return f"""
{emoji} <b>Amazing Product Deal!</b> {emoji}

💰 <b>Special Price: ${price} (≈ ₪{price_ils})</b>

Check it out now! 👆

https://t.me/addlist/akbGrDza0ckwMjE0
Join our channels directory ⏬⏬
            """.strip()
        else:
            return f"""
{emoji} <b>מוצר מעולה במחיר מיוחד!</b> {emoji}

💰 <b>מחיר מיוחד: ${price} (≈ ₪{price_ils})</b>

בדקו עכשיו! 👆

https://t.me/addlist/akbGrDza0ckwMjE0
הצטרפו לתיקיית הערוצים שלנו ⏬⏬
            """.strip()

# Global instance
template_renderer = TemplateRenderer()