import requests
import json
import random
from settings import settings
import logging
from template_renderer import template_renderer

logger = logging.getLogger(__name__)

def clean_and_parse_json(response_text):
    """Helper function to clean AI response and parse JSON, handling markdown code blocks"""
    if not response_text:
        return None
        
    try:
        # Clean response - remove markdown code blocks if present
        clean_response = response_text.strip()
        if clean_response.startswith('```json'):
            clean_response = clean_response[7:]  # Remove ```json
        if clean_response.startswith('```'):
            clean_response = clean_response[3:]  # Remove ```
        if clean_response.endswith('```'):
            clean_response = clean_response[:-3]  # Remove closing ```
        clean_response = clean_response.strip()
        
        # Parse JSON response
        return json.loads(clean_response)
    except json.JSONDecodeError:
        logger.warning(f"Failed to parse AI response as JSON: {response_text[:100]}...")
        return None

class CopyGenerator:
    def __init__(self):
        self.api_key = settings.OPENROUTER_API_KEY
        self.base_url = settings.OPENROUTER_BASE_URL
        
    def _call_openrouter_api(self, prompt):
        """Call OpenRouter API for text generation"""
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'model': settings.OPENROUTER_MODEL,
                'messages': [
                    {'role': 'user', 'content': prompt}
                ],
                'max_tokens': 500,
                'temperature': 0.7
            }
            
            response = requests.post(
                f'{self.base_url}/chat/completions',
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content'].strip()
            else:
                logger.error(f"OpenRouter API error: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error calling OpenRouter API: {str(e)}")
            return None
        
    def generate_template_message(self, product, category):
        """Generate message using template system with dynamic content"""
        try:
            logger.info(f"Generating template message for {category}")
            
            # Generate AI content for bullets, headline, and tagline
            ai_content = self._generate_ai_content_for_template(product, category)
            
            # Use template renderer to create final message
            message = template_renderer.render_message(
                product=product,
                category=category,
                bullets=ai_content['bullets'],
                headline=ai_content['headline'],
                tagline=ai_content['tagline']
            )
            
            return message
            
        except Exception as e:
            logger.error(f"Error generating template message: {str(e)}")
            return self._create_simple_fallback(product, category)
    
    def _create_simple_fallback(self, product, category):
        """Create simple fallback message"""
        title = product.get('title', 'מוצר מעולה')
        price = product.get('price', 0)
        
        if category == 'deals_en':
            return f"""🛍️ <b>Great Deal!</b>

{title}

💰 <b>Only ${price}!</b>

https://t.me/addlist/akbGrDza0ckwMjE0
Join our channels directory ⏬⏬"""
        else:
            return f"""🛍️ <b>מבצע מעולה!</b>

{title}

💰 <b>רק ${price}!</b>

https://t.me/addlist/akbGrDza0ckwMjE0
הצטרפו לתיקיית הערוצים שלנו ⏬⏬"""
    
    def _generate_ai_content_for_template(self, product, category):
        """Generate AI content for template fields"""
        try:
            # Get product details
            title = product.get('title', 'מוצר מעולה')
            price = product.get('price', 0)
            discount = product.get('discount', 0)
            
            # Get additional product details for better AI content
            product_description = product.get('description', '')
            product_specs = product.get('specifications', [])
            product_features = product.get('features', [])
            product_rating = product.get('rating', 0)
            product_reviews = product.get('review_count', 0)
            
            # Create detailed product info for AI
            product_info = f"""
Title: {title}
Price: ${price} (Discount: {discount}%)
Rating: {product_rating}/5 ({product_reviews} reviews)
Description: {product_description[:200]}...
"""
            
            # Add specifications if available
            if product_specs:
                specs_text = "\n".join([f"- {spec}" for spec in product_specs[:5]])
                product_info += f"\nSpecifications:\n{specs_text}"
            
            # Add features if available
            if product_features:
                features_text = "\n".join([f"- {feature}" for feature in product_features[:5]])
                product_info += f"\nFeatures:\n{features_text}"

            # Create AI prompt for template content
            if category == 'deals_en':
                prompt = f"""
Create marketing content for this REAL AliExpress product in ENGLISH:

{product_info}

Category: {category}

Generate JSON with SPECIFIC details about THIS product:
- headline: Short catchy product name based on actual title (max 60 chars)
- tagline: Opening sales sentence that highlights the main benefit (max 80 chars) 
- bullets: Array of 5 SPECIFIC benefits/features from the actual product details (each max 50 chars)

Focus on REAL product attributes, specifications, and benefits. Don't use generic phrases.

Example format:
{{"headline": "4K Smart Projector TD80W", "tagline": "Transform any space into amazing home theater!", "bullets": ["4K Full HD resolution", "Smart Android system", "Portable and lightweight", "Multiple connectivity options", "Professional image quality"]}}
"""
            else:
                prompt = f"""
צור תוכן שיווקי למוצר האמיתי הזה מאליאקספרס בעברית:

{product_info}

קטגוריה: {category}

צור JSON עם פרטים ספציפיים על המוצר הזה:
- headline: שם מוצר קצר וקליט מבוסס על הכותרת האמיתית (מקס 60 תווים)
- tagline: משפט פתיחה מכירתי שמדגיש את היתרון העיקרי (מקס 80 תווים)
- bullets: מערך של 5 יתרונות/מאפיינים ספציפיים מפרטי המוצר האמיתיים (כל אחד מקס 50 תווים)

התמקד במאפיינים אמיתיים של המוצר, מפרטים ויתרונות. אל תשתמש בביטויים גנריים.

דוגמת פורמט:
{{"headline": "מקרן 4K חכם TD80W", "tagline": "הפכו כל חלל לקולנוע ביתי מדהים!", "bullets": ["רזולוציית 4K Full HD", "מערכת אנדרואיד חכמה", "נייד וקל משקל", "אפשרויות חיבור מרובות", "איכות תמונה מקצועית"]}}
"""
            
            # Call OpenRouter API
            response = self._call_openrouter_api(prompt)
            
            if response:
                # Parse JSON response using helper function
                content = clean_and_parse_json(response)
                
                if content:
                    # Validate required fields
                    if all(key in content for key in ['headline', 'tagline', 'bullets']):
                        if isinstance(content['bullets'], list) and len(content['bullets']) >= 3:
                            return content
            
            # Fallback content
            return self._create_fallback_ai_content(product, category)
            
        except Exception as e:
            logger.error(f"Error generating AI content for template: {str(e)}")
            return self._create_fallback_ai_content(product, category)
    
    def _create_fallback_ai_content(self, product, category):
        """Create fallback AI content using actual product data if generation fails"""
        title = product.get('title', 'מוצר מעולה')[:50]
        specs = product.get('specifications', [])
        features = product.get('features', [])
        rating = product.get('rating', 0)
        discount = product.get('discount', 0)
        
        # Create bullets from actual product data
        bullets = []
        
        # Add specifications as bullets
        for spec in specs[:3]:
            if category == 'deals_en':
                bullets.append(f"{spec} technology")
            else:
                bullets.append(f"טכנולוגיית {spec}")
        
        # Add features as bullets
        for feature in features[:2]:
            if category == 'deals_en':
                bullets.append(f"{feature} design")
            else:
                bullets.append(f"עיצוב {feature}")
        
        # Add rating if good
        if rating >= 4.0:
            if category == 'deals_en':
                bullets.append(f"Highly rated ({rating}/5 stars)")
            else:
                bullets.append(f"דירוג גבוה ({rating}/5 כוכבים)")
        
        # Fill remaining bullets with generic content
        while len(bullets) < 5:
            if category == 'deals_en':
                generic_bullets = [
                    "High quality materials",
                    "Fast and reliable shipping", 
                    "Excellent customer reviews",
                    "Great value for money",
                    "Professional grade quality"
                ]
            else:
                generic_bullets = [
                    "חומרים איכותיים ועמידים",
                    "משלוח מהיר ואמין",
                    "ביקורות מעולות מלקוחות",
                    "יחס מחיר-איכות מעולה", 
                    "איכות ברמה מקצועית"
                ]
            
            for generic in generic_bullets:
                if generic not in bullets and len(bullets) < 5:
                    bullets.append(generic)
        
        if category == 'deals_en':
            return {
                'headline': f"Amazing {title}",
                'tagline': f"Don't miss this {discount}% discount deal!",
                'bullets': bullets[:5]
            }
        else:
            return {
                'headline': f"מוצר מעולה - {title}",
                'tagline': f"אל תפספסו הנחה של {discount}%!",
                'bullets': bullets[:5]
            }

    def generate_caption_variants(self, product, category):
        """Generate A/B variants of Hebrew promotional captions"""
        try:
            # Create product context for AI
            product_context = self._create_product_context(product, category)
            
            # Generate Hebrew content using AI, then apply structured formatting
            variant_a = self._generate_hebrew_content_with_structure(product_context, 'A')
            variant_b = self._generate_hebrew_content_with_structure(product_context, 'B')
            
            return {
                'A': variant_a,
                'B': variant_b
            }
            
        except Exception as e:
            logger.error(f"Error generating caption variants: {str(e)}")
            # Fallback to basic Hebrew caption
            return {
                'A': self._create_fallback_caption(product, 'A'),
                'B': self._create_fallback_caption(product, 'B')
            }
    
    def _create_product_context(self, product, category):
        """Create detailed product context for AI"""
        # Convert prices to ILS if needed
        price = product['price']
        original_price = product['original_price']
        
        # If currency is USD, convert to ILS (approximate rate: 1 USD = 3.7 ILS)
        if product.get('currency', 'USD') == 'USD':
            price_ils = round(price * 3.7, 2)
            original_price_ils = round(original_price * 3.7, 2) if original_price > 0 else 0
        else:
            price_ils = price
            original_price_ils = original_price
        
        savings_ils = round(original_price_ils - price_ils, 2) if original_price_ils > 0 else 0
        
        return {
            'title': product['title'],
            'price': price,
            'original_price': original_price,
            'price_ils': price_ils,
            'original_price_ils': original_price_ils,
            'savings_ils': savings_ils,
            'discount': product['discount'],
            'category': category,
            'category_hebrew': self._get_category_hebrew(category)
        }
    
    def _get_category_hebrew(self, category):
        """Get Hebrew category name"""
        hebrew_categories = {
            'smarthome': 'בית חכם',
            'phone_accessories': 'אביזרים לנייד',
            'tactical': 'ציוד טקטי',
            'pets': 'עולם חיות',
            'fitness': 'כושר ובריאות',
            'gifts': 'מתנות לגבר ולאישה',
            'outdoor_gear': 'ציוד לטיולים',
            'study': 'ציוד ללימודים',
            'toys': 'משחקים וצעצועים',
            'modesty_beauty': 'צניעות ויופי',
            'gaming': 'גיימינג ולמחשב',
            'tools': 'כלי עבודה ותחזוקה',
            'makeup': 'איפור לנשים',
            'office_home': 'משרד ובית-אביזרים',
            'mens_clothing': 'ביגוד גברים',
            'deals_heb': 'דילים שווים',
            'deals_en': 'Hot Deals',
            'secret_deals': 'דילים סודיים',
            'fishing_gear': 'ציוד דייג'
        }
        return hebrew_categories.get(category, category)
    
    def _get_category_specific_instructions(self, category):
        """Get specific instructions for each category"""
        instructions = {
            'smarthome': 'הדגש את הטכנולוגיה החכמה, קלות השימוש והחיסכון באנרגיה',
            'phone_accessories': 'הדגש את ההגנה על המכשיר, איכות החומרים והתאימות',
            'tactical': 'הדגש את החוזק, העמידות והשימושיות בתנאים קשים',
            'pets': 'הדגש את הבטיחות לחיות, איכות החומרים והנוחות',
            'fitness': 'הדגש את היעילות באימון, האיכות והתוצאות',
            'gifts': 'הדגש את הייחודיות, האיכות והמחשבה מאחורי המתנה',
            'outdoor_gear': 'הדגש את העמידות בטבע, הקלות והפונקציונליות',
            'study': 'הדגש את השיפור בלמידה, הנוחות והאיכות',
            'toys': 'הדגש את הבטיחות לילדים, הכיף והערך החינוכי',
            'modesty_beauty': 'הדגש את הצניעות היהודית, הכשרות בלבוש, שרוולים ארוכים וצוואר סגור. אל תזכיר חיג\'אב או אופנה מוסלמית',
            'gaming': 'הדגש את הביצועים, הדיוק והיתרון בגיימינג',
            'tools': 'הדגש את האיכות, העמידות והיעילות בעבודה',
            'makeup': 'הדגש את האיכות, הצבעים והתוצאה המושלמת',
            'office_home': 'הדגש את הארגון, הנוחות והשיפור בפרודוקטיביות',
            'mens_clothing': 'הדגש את הסטייל, האיכות והנוחות',
            'deals_heb': 'הדגש את המחיר המדהים והחיסכון הגדול',
            'deals_en': 'הדגש את המחיר המדהים והחיסכון הגדול',
            'secret_deals': 'הדגש את הבלעדיות, המחיר המיוחד והזמן המוגבל',
            'fishing_gear': 'הדגש את איכות הציוד, החוזק והעמידות למים'
        }
        return instructions.get(category, 'הדגש את איכות המוצר והערך הטוב')
    
    def _get_category_story(self, category):
        """Get personalized story elements for each category"""
        stories = {
            'smarthome': {
                'intro': '🏠 דמיינו בית שמבין אתכם, מקשיב לכם ועוזר לכם בכל יום...',
                'benefits': 'הבית שלכם יהפוך לחכם יותר, חסכוני יותר ונוח יותר. בלחיצת כפתור תשלטו בכל מה שאתם צריכים!',
                'features': 'טכנולוגיה מתקדמת שחוסכת לכם זמן, כסף ומאמץ. קלות שימוש מדהימה שגם הסבתא תצליח להפעיל!'
            },
            'gaming': {
                'intro': '🎮 לכל גיימר אמיתי מגיע הציוד הטוב ביותר!',
                'benefits': 'תרגישו את ההבדל מיד - ביצועים מדהימים, דיוק מושלם ויתרון על כל היריבים!',
                'features': 'טכנולוגיה מתקדמת שתעניק לכם את היתרון המכריע. איכות שמרגישים בכל משחק!'
            },
            'phone_accessories': {
                'intro': '📱 הטלפון שלכם מגיע לו הטוב ביותר!',
                'benefits': 'הגנה מושלמת, נוחות מקסימלית ומראה מדהים. המכשיר שלכם יהיה מוגן ויפה כמו ביום הראשון!',
                'features': 'חומרים איכותיים, התאמה מושלמת ועיצוב מדהים. בדיוק מה שהמכשיר שלכם צריך!'
            },
            'fitness': {
                'intro': '💪 הגוף שלכם מגיע לו הטוב ביותר!',
                'benefits': 'תרגישו חזקים יותר, בריאים יותר ומלאי אנרגיה. כל אימון יהפוך למהנה ויעיל!',
                'features': 'ציוד איכותי שיעזור לכם להגיע ליעדים שלכם מהר יותר ובבטחה.'
            },
            'tactical': {
                'intro': '🔥 לאנשים רציניים מגיע ציוד רציני!',
                'benefits': 'חוזק, עמידות ואמינות בכל תנאי. תרגישו בטוחים ומוכנים לכל אתגר!',
                'features': 'איכות צבאית, בדיקות קפדניות ועמידות קיצונית. בדיוק מה שאתם צריכים!'
            },
            'pets': {
                'intro': '🐕 החברים הכי טובים שלנו מגיעים להם הטוב ביותר!',
                'benefits': 'הכלב או החתול שלכם יהיו מאושרים, בריאים ומפונקים כמו שמגיע להם!',
                'features': 'מוצרים בטוחים, איכותיים ומתאימים לחיות המחמד הכי יקרות לכם.'
            },
            'toys': {
                'intro': '🧸 לילדים שלנו מגיע לשחק, ללמוד ולהתפתח!',
                'benefits': 'צעצועים שמפתחים דמיון, יצירתיות וכישורים חברתיים. שעות של כיף מובטח!',
                'features': 'בטיחות מלאה, חומרים איכותיים וערך חינוכי גבוה.'
            },
            'tools': {
                'intro': '🔧 לכל עבודה יש את הכלי הנכון!',
                'benefits': 'עבודה מהירה יותר, מדויקת יותר ובטוחה יותר. תחסכו זמן ומאמץ!',
                'features': 'כלים איכותיים שיחזיקו לכם שנים ויעשו את העבודה בצורה מושלמת.'
            },
            'office_home': {
                'intro': '🏢 בית מסודר = חיים מסודרים!',
                'benefits': 'פרודוקטיביות גבוהה יותר, נוחות מקסימלית וסביבת עבודה מושלמת!',
                'features': 'פתרונות חכמים לארגון, נוחות ויעילות בבית ובמשרד.'
            }
        }
        
        default_story = {
            'intro': '✨ מוצר מיוחד שיעשה לכם את החיים יותר טובים!',
            'benefits': 'איכות מעולה, מחיר מדהים ושירות ללא פשרות!',
            'features': 'מוצר איכותי שיענה על כל הצרכים שלכם ועוד קצת!'
        }
        
        return stories.get(category, default_story)
    
    def _generate_variant_a(self, context):
        """Generate variant A - Urgency/Scarcity focused"""
        prompt = f"""
        כתוב הודעה קידומית מותאמת אישית בעברית למוצר באליאקספרס. צור חוויה מעניינת ומשכנעת עם סיפור על המוצר.
        
        **חשוב מאוד: עקוב בדיוק אחר התבנית הזו:**
        
        🔥 **כותרת קצרה ומושכת**
        
        פתיחה קצרה (1-2 משפטים)
        
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        📦 **שם המוצר**
        
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        💰 **מחיר: ₪XX במקום ₪XX**
        💸 **חיסכון: ₪XX (XX% הנחה)**
        
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        🎯 **יתרונות המוצר:**
        • יתרון ראשון
        • יתרון שני  
        • יתרון שלישי
        
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        🛒 **לחצו על הכפתור למטה להזמנה!**
        
        פרטי המוצר:
        - שם: {context['title']}
        - מחיר נוכחי: ₪{context['price_ils']}
        - מחיר מקורי: ₪{context['original_price_ils']}
        - הנחה: {context['discount']}%
        - חיסכון: ₪{context['savings_ils']}
        - קטגוריה: {context['category_hebrew']}
        
        הנחיה מיוחדת לקטגוריה: {self._get_category_specific_instructions(context['category'])}
        
        דרישות:
        1. כתוב בעברית בלבד
        2. השתמש במילים כמו "מבצע מיוחד", "לזמן מוגבל", "מלאי מוגבל"
        3. הדגש את ההנחה והחיסכון בשקלים
        4. הוסף קריאה לפעולה חזקה
        5. כתוב הודעה מפורטת ומעניינת ללא הגבלת אורך
        6. אל תכלול מילים באנגלית
        7. אל תכלול קטגוריות מסומנות כ"לא זמין"
        8. השתמש בסמל ₪ למחירים
        9. הדגש את החיסכון בשקלים
        10. הוסף פרטים על המוצר ויתרונותיו
        11. צור תחושת דחיפות אבל בצורה טבעית
        12. השתמש באימוג'ים רלוונטיים
        13. כתוב בסגנון אישי וחם שמתחבר ללקוח
        14. הוסף פרטים טכניים רלוונטיים אם יש
        15. צור סיפור קצר על איך המוצר ישפר את החיים
        16. השתמש בשפה עשירה ומגוונת
        17. הוסף ביטויים ישראליים טבעיים
        18. ארגן את ההודעה בפסקאות קצרות וברורות
        19. השתמש ברווחים וקווים ליצירת מבנה ברור
        20. הפרד בין נושאים שונים בצורה נקייה
        21. אל תכתוב טקסט ארוך לפני קווי ההפרדה
        22. שמור על פתיחה קצרה של 1-2 משפטים בלבד
        23. השתמש ברשימות עם • במקום פסקאות ארוכות
        
        הודעה:
        """
        
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                "model": settings.OPENROUTER_MODEL,
                "messages": [
                    {"role": "system", "content": "אתה מומחה לכתיבת הודעות קידומיות בעברית. כתוב הודעות קצרות, משכנעות ומושכות."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 300,
                "temperature": 0.8
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                caption = data['choices'][0]['message']['content'].strip()
                return self._clean_caption(caption)
            else:
                logger.error(f"OpenRouter API error: {response.status_code} - {response.text}")
                return self._create_fallback_caption(context, 'A')
            
        except Exception as e:
            logger.error(f"Error generating variant A: {str(e)}")
            return self._create_fallback_caption(context, 'A')
    
    def _generate_variant_b(self, context):
        """Generate variant B - Value/Benefit focused"""
        prompt = f"""
        כתוב הודעה קידומית מותאמת אישית בעברית למוצר באליאקספרס. צור תוכן מעמיק ומעניין שמדבר ישירות ללב הלקוח.
        
        **חשוב מאוד: עקוב בדיוק אחר התבנית הזו:**
        
        ✨ **כותרת קצרה ומעניינת**
        
        הקדמה קצרה (1-2 משפטים)
        
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        📦 **שם המוצר**
        
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        💰 **מחיר: ₪XX במקום ₪XX**
        💸 **חיסכון: ₪XX (XX% הנחה)**
        
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        🎯 **מה מיוחד במוצר:**
        • תכונה ראשונה
        • תכונה שנייה
        • תכונה שלישית
        
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        🛒 **הזמינו עכשיו!**
        
        פרטי המוצר:
        - שם: {context['title']}
        - מחיר נוכחי: ₪{context['price_ils']}
        - מחיר מקורי: ₪{context['original_price_ils']}
        - הנחה: {context['discount']}%
        - חיסכון: ₪{context['savings_ils']}
        - קטגוריה: {context['category_hebrew']}
        
        הנחיה מיוחדת לקטגוריה: {self._get_category_specific_instructions(context['category'])}
        
        דרישות:
        1. כתוב בעברית בלבד
        2. התמקד באיכות, ערך וטבות
        3. השתמש במילים כמו "איכות מעולה", "ערך מושלם", "חיסכון משמעותי"
        4. הסבר למה המוצר שווה את הכסף
        5. כתוב הודעה מפורטת ומעמיקה ללא הגבלת אורך
        6. אל תכלול מילים באנגלית
        7. אל תכלול קטגוריות מסומנות כ"לא זמין"
        8. כתוב בסגנון אישי וחם שמתחבר ללקוח
        9. הוסף פרטים טכניים רלוונטיים אם יש
        10. צור סיפור על איך המוצר ישפר את החיים
        11. השתמש בשפה עשירה ומגוונת
        12. הוסף ביטויים ישראליים טבעיים
        13. השתמש באימוג'ים רלוונטיים
        14. ארגן את ההודעה בפסקאות קצרות וברורות
        15. השתמש ברווחים וקווים ליצירת מבנה ברור
        16. הפרד בין נושאים שונים בצורה נקייה
        17. אל תכתוב טקסט ארוך לפני קווי ההפרדה
        18. שמור על פתיחה קצרה של 1-2 משפטים בלבד
        19. השתמש ברשימות עם • במקום פסקאות ארוכות
        
        הודעה:
        """
        
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                "model": settings.OPENROUTER_MODEL,
                "messages": [
                    {"role": "system", "content": "אתה מומחה לכתיבת הודעות קידומיות בעברית. כתוב הודעות קצרות, משכנעות ומושכות."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 300,
                "temperature": 0.8
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                caption = data['choices'][0]['message']['content'].strip()
                return self._clean_caption(caption)
            else:
                logger.error(f"OpenRouter API error: {response.status_code} - {response.text}")
                return self._create_fallback_caption(context, 'A')
            
        except Exception as e:
            logger.error(f"Error generating variant B: {str(e)}")
            return self._create_fallback_caption(context, 'B')
    
    def _clean_caption(self, caption):
        """Clean and format caption while preserving structure"""
        if not caption:
            return ""
        
        # Remove quotes if present
        if caption.startswith('"') and caption.endswith('"'):
            caption = caption[1:-1]
        
        # Fix formatting issues while preserving structure
        caption = self._fix_formatting_issues(caption)
        
        # Allow longer captions (Telegram supports up to 1024 characters)
        # Only truncate if absolutely necessary for Telegram limits
        telegram_limit = 1020  # Leave small buffer
        if len(caption) > telegram_limit:
            caption = caption[:telegram_limit-3] + "..."
        
        # Ensure it ends with proper punctuation
        if not caption.endswith(('.', '!', '?')):
            caption += '!'
        
        return caption
    
    def _fix_formatting_issues(self, caption):
        """Fix common formatting issues in AI-generated captions"""
        import re
        
        # Clean up excessive whitespace within lines (but preserve line breaks)
        lines = caption.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # Clean whitespace within each line
            line = ' '.join(line.split())
            cleaned_lines.append(line)
        
        caption = '\n'.join(cleaned_lines)
        
        # Ensure proper spacing around separators
        caption = re.sub(r'([^\n])(━━━)', r'\1\n\n\2', caption)
        caption = re.sub(r'(━━━)([^\n\s])', r'\1\n\n\2', caption)
        
        # Ensure proper spacing around headers
        caption = re.sub(r'([^\n])(\*\*[^*]+\*\*)', r'\1\n\n\2', caption)
        caption = re.sub(r'(\*\*[^*]+\*\*)([^\n\s])', r'\1\n\n\2', caption)
        
        # Ensure bullet points are properly formatted
        caption = re.sub(r'([^\n])(• )', r'\1\n\2', caption)
        
        # Remove excessive line breaks (more than 2)
        caption = re.sub(r'\n{3,}', '\n\n', caption)
        
        # Clean up the beginning and end
        caption = caption.strip()
        
        return caption
    
    def _create_fallback_caption(self, context, variant):
        """Create fallback caption if AI generation fails"""
        return self._create_structured_message(context, variant)
    
    def _create_structured_message(self, context, variant):
        """Create a properly structured message using templates"""
        category_stories = self._get_category_story(context['category'])
        
        # Get category emoji
        category_emoji = self._get_category_emoji(context['category'])
        
        if variant == 'A':
            template = f"""{category_emoji} <b>מבצע מיוחד – {context['title'][:40]}{'...' if len(context['title']) > 40 else ''}</b>

{category_stories['intro']}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📦 <b>{context['title']}</b>

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💰 <b>מחיר: ₪{context['price_ils']} במקום ₪{context['original_price_ils']}</b>  
💸 <b>חיסכון: ₪{context['savings_ils']} ({context['discount']}% הנחה!)</b>

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 <b>יתרונות המוצר:</b>  
• {category_stories['benefits']}  
• איכות מעולה במחיר מדהים  
• משלוח מהיר וביטוח מלא  

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🛒 <b>הזמינו עכשיו – מלאי מוגבל!</b>"""
        else:
            template = f"""{category_emoji} <b>{context['title'][:40]}{'...' if len(context['title']) > 40 else ''} – עכשיו במבצע!</b>

{category_stories['intro']}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📦 <b>{context['title']}</b>

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💰 <b>מחיר: ₪{context['price_ils']} במקום ₪{context['original_price_ils']}</b>  
💸 <b>חיסכון של {context['discount']}%</b>

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 <b>מה מיוחד במוצר:</b>  
• {category_stories['features']}  
• בטיחות ואמינות מלאה  
• שירות לקוחות בעברית  

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🛒 <b>לחצו להזמנה מיידית!</b>"""
        
        return template
    
    def _generate_hebrew_content_with_structure(self, context, variant):
        """Generate Hebrew content using AI and apply structured formatting"""
        try:
            # Check if this is English category
            if context['category'] == 'deals_en':
                return self._generate_english_content_with_structure(context, variant)
            
            # Generate Hebrew content using AI
            hebrew_intro = self._generate_hebrew_intro(context, variant)
            hebrew_benefits = self._generate_hebrew_benefits(context, variant)
            
            # Get category info and intro
            category_emoji = self._get_category_emoji(context['category'])
            category_intro = self._get_category_intro(context['category'])
            
            # Apply structured template with AI-generated Hebrew content
            if variant == 'A':
                template = f"""{category_emoji} <b>{category_intro}</b>  
{hebrew_intro['description']}  
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  
📦 <b>{hebrew_intro['title']}</b>  
{hebrew_intro.get('subtitle', 'מוצר איכותי במחיר מעולה!')}  
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  
💰 <b>מחיר מיוחד: ₪{context['price_ils']}!</b> (מחיר מקורי: ₪{context['original_price_ils']})  
✨ <b>חיסכון של ₪{context['savings_ils']}!</b>  
🌟 <b>הנחה של {context['discount']}%!</b> (המהירות היא המפתח – מלאי מוגבל!)  
🎯 <b>יתרונות המוצר:</b>  
- {hebrew_benefits['benefit1']}.  
- {hebrew_benefits['benefit2']}.  
- {hebrew_benefits['benefit3']}.  
- {hebrew_benefits.get('benefit4', 'איכות מובטחת ושירות מעולה')}.  

https://t.me/addlist/akbGrDza0ckwMjE0
הצטרפו לתיקיית הערוצים שלנו ⏬⏬"""
            else:
                template = f"""{category_emoji} <b>{category_intro}</b>  
{hebrew_intro['description']}  
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  
📦 <b>{hebrew_intro['title']}</b>  
{hebrew_intro.get('subtitle', 'הבחירה החכמה לכל בית!')}  
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  
💰 <b>מחיר מיוחד: ₪{context['price_ils']}!</b> (מחיר מקורי: ₪{context['original_price_ils']})  
✨ <b>חיסכון של ₪{context['savings_ils']}!</b>  
🌟 <b>הנחה של {context['discount']}%!</b> (המהירות היא המפתח – מלאי מוגבל!)  
🎯 <b>מה מיוחד במוצר:</b>  
- {hebrew_benefits['feature1']}.  
- {hebrew_benefits['feature2']}.  
- {hebrew_benefits['feature3']}.  
- {hebrew_benefits.get('feature4', 'עיצוב מודרני ופונקציונלי')}.  

https://t.me/addlist/akbGrDza0ckwMjE0
הצטרפו לתיקיית הערוצים שלנו ⏬⏬"""
            
            return template
            
        except Exception as e:
            logger.error(f"Error generating Hebrew content with structure: {str(e)}")
            # Fallback to basic structured template
            return self._create_structured_message(context, variant)
    
    def _generate_english_content_with_structure(self, context, variant):
        """Generate English content using AI and apply structured formatting"""
        try:
            # Generate English content using AI
            english_intro = self._generate_english_intro(context, variant)
            english_benefits = self._generate_english_benefits(context, variant)
            
            # Get category info
            category_emoji = self._get_category_emoji(context['category'])
            
            # Apply structured template with AI-generated English content
            if variant == 'A':
                template = f"""{category_emoji} <b>Hot Deal Alert – {english_intro['title']}</b>  
{english_intro['description']}  
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  
📦 <b>{english_intro['title']}</b>  
{english_intro.get('subtitle', 'Premium quality at an amazing price!')}  
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  
💰 <b>Special Price: ₪{context['price_ils']}!</b> (Original: ₪{context['original_price_ils']})  
✨ <b>You Save: ₪{context['savings_ils']}!</b>  
🌟 <b>{context['discount']}% OFF!</b> (Limited time – Act fast!)  
🎯 <b>Product Benefits:</b>  
- {english_benefits['benefit1']}.  
- {english_benefits['benefit2']}.  
- {english_benefits['benefit3']}.  
- {english_benefits.get('benefit4', 'Premium quality and excellent service')}.  

https://t.me/addlist/akbGrDza0ckwMjE0
Join our channels directory ⏬⏬"""
            else:
                template = f"""{category_emoji} <b>{english_intro['title']} – Now on Sale!</b>  
{english_intro['description']}  
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  
📦 <b>{english_intro['title']}</b>  
{english_intro.get('subtitle', 'The smart choice for every home!')}  
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  
💰 <b>Special Price: ₪{context['price_ils']}!</b> (Original: ₪{context['original_price_ils']})  
✨ <b>Save ₪{context['savings_ils']}!</b>  
🌟 <b>{context['discount']}% Discount!</b> (Limited stock available!)  
🎯 <b>What Makes This Special:</b>  
- {english_benefits['feature1']}.  
- {english_benefits['feature2']}.  
- {english_benefits['feature3']}.  
- {english_benefits.get('feature4', 'Modern design and functionality')}.  

https://t.me/addlist/akbGrDza0ckwMjE0
Join our channels directory ⏬⏬"""
            
            return template
            
        except Exception as e:
            logger.error(f"Error generating English content with structure: {str(e)}")
            # Fallback to basic English template
            return self._create_english_fallback_message(context, variant)
    
    def _generate_english_intro(self, context, variant):
        """Generate English introduction using AI"""
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            prompt = f"""
            Create an engaging English product description for this item:
            
            Product Name: {context['title']}
            Category: {context.get('category', 'general')}
            
            Create:
            1. A short English product title (concise and accurate)
            2. An engaging English description (2-3 sentences) explaining what the product is and why it's useful
            3. A short subtitle emphasizing the product's value
            
            Return in JSON format:
            {{
                "title": "English product title",
                "description": "Engaging English description that creates desire to buy",
                "subtitle": "Short subtitle emphasizing value"
            }}
            
            Example:
            If the product is "Smart WiFi LED Light Bulb" then:
            {{
                "title": "Smart WiFi LED Light Bulb",
                "description": "Transform your home with this intelligent light bulb that you can control from anywhere in the world! Change colors, dim lights, and even schedule lighting - all from your smartphone!",
                "subtitle": "Smart lighting that will change your life - perfect for any modern home!"
            }}
            """
            
            payload = {
                "model": settings.OPENROUTER_MODEL,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 150,
                "temperature": 0.7
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data['choices'][0]['message']['content'].strip()
                
                # Try to parse JSON response
                result = clean_and_parse_json(content)
                if result:
                    return result
                else:
                    # Fallback if not valid JSON
                    return {
                        "title": context['title'][:40],
                        "description": f"Great product in {context.get('category', 'this')} category that will upgrade your life!",
                        "subtitle": "Premium quality at an excellent price!"
                    }
            else:
                logger.error(f"OpenRouter API error: {response.status_code}")
                return {
                    "title": context['title'][:40],
                    "description": f"Quality product in {context.get('category', 'this')} category worth checking out!",
                    "subtitle": "The smart choice for every home!"
                }
                
        except Exception as e:
            logger.error(f"Error generating English intro: {str(e)}")
            return {
                "title": context['title'][:40],
                "description": f"Special product in {context.get('category', 'this')} category that will make you happy!",
                "subtitle": "Quality product at a fair price!"
            }
    
    def _generate_english_benefits(self, context, variant):
        """Generate English benefits using AI"""
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            if variant == 'A':
                prompt = f"""
                Create 3 English benefits for this product:
                
                Product Name: {context['title']}
                Category: {context.get('category', 'general')}
                
                Create 3 short benefits (one sentence each) that highlight:
                1. Why the product is useful
                2. Quality or performance
                3. Convenience or savings
                
                Return in JSON format:
                {{
                    "benefit1": "First benefit",
                    "benefit2": "Second benefit", 
                    "benefit3": "Third benefit"
                }}
                """
            else:
                prompt = f"""
                Create 3 English features for this product:
                
                Product Name: {context['title']}
                Category: {context.get('category', 'general')}
                
                Create 3 special features (one sentence each) that highlight:
                1. What makes the product special
                2. Material quality or technology
                3. Why it's worth the money
                
                Return in JSON format:
                {{
                    "feature1": "First feature",
                    "feature2": "Second feature",
                    "feature3": "Third feature"
                }}
                """
            
            payload = {
                "model": settings.OPENROUTER_MODEL,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 200,
                "temperature": 0.8
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data['choices'][0]['message']['content'].strip()
                
                # Try to parse JSON response
                result = clean_and_parse_json(content)
                if result:
                    return result
                else:
                    # Fallback if not valid JSON
                    if variant == 'A':
                        return {
                            "benefit1": "Excellent quality at an amazing price",
                            "benefit2": "Fast shipping and full insurance",
                            "benefit3": "Professional customer service"
                        }
                    else:
                        return {
                            "feature1": "Made from high-quality materials",
                            "feature2": "Modern and functional design", 
                            "feature3": "Easy to use and maintain"
                        }
            else:
                logger.error(f"OpenRouter API error: {response.status_code}")
                # Fallback benefits
                if variant == 'A':
                    return {
                        "benefit1": "Excellent quality at an amazing price",
                        "benefit2": "Fast shipping and full insurance", 
                        "benefit3": "Professional customer service"
                    }
                else:
                    return {
                        "feature1": "Made from high-quality materials",
                        "feature2": "Modern and functional design",
                        "feature3": "Easy to use and maintain"
                    }
                
        except Exception as e:
            logger.error(f"Error generating English benefits: {str(e)}")
            # Fallback benefits
            if variant == 'A':
                return {
                    "benefit1": "Excellent quality at an amazing price",
                    "benefit2": "Fast shipping and full insurance",
                    "benefit3": "Professional customer service"
                }
            else:
                return {
                    "feature1": "Made from high-quality materials", 
                    "feature2": "Modern and functional design",
                    "feature3": "Easy to use and maintain"
                }
    
    def _create_english_fallback_message(self, context, variant):
        """Create fallback English message when AI fails"""
        category_emoji = self._get_category_emoji(context['category'])
        
        if variant == 'A':
            template = f"""{category_emoji} <b>Hot Deal Alert!</b>  
Amazing product at an incredible price!  
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  
📦 <b>{context['title'][:50]}</b>  
Premium quality product at an excellent price!  
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  
💰 <b>Special Price: ₪{context['price_ils']}!</b> (Original: ₪{context['original_price_ils']})  
✨ <b>You Save: ₪{context['savings_ils']}!</b>  
🌟 <b>{context['discount']}% OFF!</b> (Limited time offer!)  
🎯 <b>Product Benefits:</b>  
- Excellent quality at an amazing price.  
- Fast shipping and full insurance.  
- Professional customer service.  
- Premium materials and construction.  

https://t.me/addlist/akbGrDza0ckwMjE0
Join our channels directory ⏬⏬"""
        else:
            template = f"""{category_emoji} <b>Special Offer!</b>  
Don't miss this incredible deal!  
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  
📦 <b>{context['title'][:50]}</b>  
The smart choice for every home!  
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  
💰 <b>Special Price: ₪{context['price_ils']}!</b> (Original: ₪{context['original_price_ils']})  
✨ <b>Save ₪{context['savings_ils']}!</b>  
🌟 <b>{context['discount']}% Discount!</b> (Limited stock!)  
🎯 <b>What Makes This Special:</b>  
- Made from high-quality materials.  
- Modern and functional design.  
- Easy to use and maintain.  
- Great value for money.  

https://t.me/addlist/akbGrDza0ckwMjE0
Join our channels directory ⏬⏬"""
        
        return template
    
    def _generate_hebrew_intro(self, context, variant):
        """Generate Hebrew introduction using AI"""
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            prompt = f"""
            תרגם ותסביר במילים פשוטות בעברית את המוצר הזה:
            
            שם המוצר באנגלית: {context['title']}
            קטגוריה: {context['category_hebrew']}
            
            צור:
            1. שם מוצר בעברית (קצר ומדויק)
            2. תיאור מעניין בעברית (2-3 משפטים) שמסביר מה המוצר ולמה הוא מיוחד
            3. כותרת משנה קצרה שמדגישה את הערך של המוצר
            
            החזר בפורמט JSON:
            {{
                "title": "שם המוצר בעברית",
                "description": "תיאור מעניין ומפתה בעברית שמעורר רצון לקנות",
                "subtitle": "כותרת משנה קצרה שמדגישה את הערך"
            }}
            
            דוגמה:
            אם המוצר הוא "Smart WiFi LED Light Bulb" אז:
            {{
                "title": "נורת LED חכמה עם WiFi",
                "description": "תארו לעצמכם בית שבו תוכלו לשלוט באור מכל מקום בעולם! עם הנורה החכמה הזו תוכלו לשנות צבעים, לעמעם אור ואפילו לתזמן הדלקות - הכל מהטלפון שלכם!",
                "subtitle": "תאורה חכמה שתשנה לכם את החיים - מתאימה לכל בית מודרני!"
            }}
            """
            
            payload = {
                "model": settings.OPENROUTER_MODEL,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 150,
                "temperature": 0.7
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data['choices'][0]['message']['content'].strip()
                
                # Try to parse JSON response
                result = clean_and_parse_json(content)
                if result:
                    return result
                else:
                    # Fallback if not valid JSON
                    return {
                        "title": context['title'][:40],
                        "description": f"מוצר מעולה בקטגוריית {context['category_hebrew']} שישדרג לכם את החיים!",
                        "subtitle": "איכות מובטחת במחיר מעולה!"
                    }
            else:
                logger.error(f"OpenRouter API error: {response.status_code}")
                return {
                    "title": context['title'][:40],
                    "description": f"מוצר איכותי בקטגוריית {context['category_hebrew']} שכדאי להכיר!",
                    "subtitle": "הבחירה החכמה לכל בית!"
                }
                
        except Exception as e:
            logger.error(f"Error generating Hebrew intro: {str(e)}")
            return {
                "title": context['title'][:40],
                "description": f"מוצר מיוחד בקטגוריית {context['category_hebrew']} שישמח אתכם!",
                "subtitle": "מוצר איכותי במחיר הוגן!"
            }
    
    def _generate_hebrew_benefits(self, context, variant):
        """Generate Hebrew benefits using AI"""
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            category_instructions = self._get_category_specific_instructions(context['category'])
            
            if variant == 'A':
                prompt = f"""
                צור 3 יתרונות בעברית למוצר הזה:
                
                שם המוצר: {context['title']}
                קטגוריה: {context['category_hebrew']}
                הנחיות מיוחדות: {category_instructions}
                
                צור 3 יתרונות קצרים (כל יתרון במשפט אחד) שמדגישים:
                1. למה המוצר שימושי
                2. איכות או ביצועים
                3. נוחות או חיסכון
                
                החזר בפורמט JSON:
                {{
                    "benefit1": "יתרון ראשון",
                    "benefit2": "יתרון שני", 
                    "benefit3": "יתרון שלישי"
                }}
                """
            else:
                prompt = f"""
                צור 3 תכונות מיוחדות בעברית למוצר הזה:
                
                שם המוצר: {context['title']}
                קטגוריה: {context['category_hebrew']}
                הנחיות מיוחדות: {category_instructions}
                
                צור 3 תכונות מיוחדות (כל תכונה במשפט אחד) שמדגישות:
                1. מה מיוחד במוצר
                2. איכות החומרים או הטכנולוגיה
                3. למה זה שווה את הכסף
                
                החזר בפורמט JSON:
                {{
                    "feature1": "תכונה ראשונה",
                    "feature2": "תכונה שנייה",
                    "feature3": "תכונה שלישית"
                }}
                """
            
            payload = {
                "model": settings.OPENROUTER_MODEL,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 200,
                "temperature": 0.8
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data['choices'][0]['message']['content'].strip()
                
                # Try to parse JSON response
                result = clean_and_parse_json(content)
                if result:
                    return result
                else:
                    # Fallback if not valid JSON
                    if variant == 'A':
                        return {
                            "benefit1": "איכות מעולה במחיר מדהים",
                            "benefit2": "משלוח מהיר וביטוח מלא",
                            "benefit3": "שירות לקוחות בעברית"
                        }
                    else:
                        return {
                            "feature1": "עשוי מחומרים איכותיים",
                            "feature2": "עיצוב מודרני ופונקציונלי", 
                            "feature3": "קל לשימוש ולתחזוקה"
                        }
            else:
                logger.error(f"OpenRouter API error: {response.status_code}")
                # Fallback benefits
                if variant == 'A':
                    return {
                        "benefit1": "איכות מעולה במחיר מדהים",
                        "benefit2": "משלוח מהיר וביטוח מלא", 
                        "benefit3": "שירות לקוחות בעברית"
                    }
                else:
                    return {
                        "feature1": "עשוי מחומרים איכותיים",
                        "feature2": "עיצוב מודרני ופונקציונלי",
                        "feature3": "קל לשימוש ולתחזוקה"
                    }
                
        except Exception as e:
            logger.error(f"Error generating Hebrew benefits: {str(e)}")
            # Fallback benefits
            if variant == 'A':
                return {
                    "benefit1": "איכות מעולה במחיר מדהים",
                    "benefit2": "משלוח מהיר וביטוח מלא",
                    "benefit3": "שירות לקוחות בעברית"
                }
            else:
                return {
                    "feature1": "עשוי מחומרים איכותיים", 
                    "feature2": "עיצוב מודרני ופונקציונלי",
                    "feature3": "קל לשימוש ולתחזוקה"
                }
    
    def _get_category_emoji(self, category):
        """Get emoji for each category"""
        emojis = {
            'smarthome': '🏠',
            'phone_accessories': '📱',
            'tactical': '🔥',
            'pets': '🐕',
            'fitness': '💪',
            'gifts': '🎁',
            'outdoor_gear': '🏕️',
            'study': '📚',
            'toys': '🧸',
            'modesty_beauty': '✨',
            'gaming': '🎮',
            'tools': '🔧',
            'makeup': '💄',
            'office_home': '🏢',
            'mens_clothing': '👔',
            'deals_heb': '🔥',
            'deals_en': '🔥',
            'secret_deals': '💎',
            'fishing_gear': '🎣'
        }
        return emojis.get(category, '🛒')
    
    def _get_category_intro(self, category):
        """Get category-specific intro text"""
        intros = {
            'electronics': 'טכנולוגיה מתקדמת, חיים נוחים יותר!',
            'smarthome': 'בית חכם, חיים חכמים!',
            'gaming': 'גיימינג ברמה הבאה, חוויות בלתי נשכחות!',
            'phone_accessories': 'אביזרי סמארטפון שישדרגו לכם את החיים!',
            'fitness': 'כושר וספורט, הדרך לחיים בריאים!',
            'tactical': 'ציוד טקטי ומקצועי לכל משימה!',
            'pets': 'חיות מחמד שמחות, בעלים מרוצים!',
            'toys': 'צעצועים חכמים, חוויות מהנות!',
            'tools': 'כלי עבודה מקצועיים לכל פרויקט!',
            'office_home': 'משרד ובית מסודרים ויעילים!',
            'womens_clothing': 'אופנה נשית מעוצבת ומיוחדת!',
            'mens_clothing': 'אופנה גברית אלגנטית ונוחה!',
            'deals_heb': 'מבצעים חמים שלא תרצו לפספס!',
            'deals_en': 'Hot Deals You Can\'t Miss!',
            'secret_deals': 'מבצעים סודיים בלעדיים רק לכם!',
            'fishing_gear': 'ציוד דייג מקצועי לחוויות בלתי נשכחות!',
            'gifts': 'מתנות מיוחדות שיפתיעו ויענגו!',
            'outdoor_gear': 'ציוד חוצות לחוויות בלתי נשכחות!',
            'study': 'כלי לימוד חכמים להצלחה אקדמית!',
            'modesty_beauty': 'יופי וצניעות בהרמוניה מושלמת!',
            'makeup': 'איפור מקצועי לכל אישה יפה!'
        }
        return intros.get(category, 'מוצרים איכותיים במחירים מדהימים!')
    
    def shorten_aliexpress_link(self, link):
        """Create a short display version of AliExpress link"""
        try:
            # For affiliate links from s.click.aliexpress.com
            if 's.click.aliexpress.com' in link:
                return "🛒 קישור מקוצר לרכישה"
            
            # For regular item links
            elif '/item/' in link:
                try:
                    product_id = link.split('/item/')[1].split('.')[0].split('?')[0]
                    return f"🛒 AliExpress/item/{product_id[:8]}..."
                except:
                    return "🛒 קישור לרכישה"
            
            # For other AliExpress links
            elif 'aliexpress.com' in link:
                return "🛒 קישור AliExpress"
            
            # If not an AliExpress link
            return "🛒 קישור למוצר"
            
        except Exception as e:
            logger.error(f"Error shortening link: {str(e)}")
            return "🛒 קישור למוצר"
    
    def format_product_name_hebrew(self, title):
        """Format product name in Hebrew layout"""
        try:
            # Clean up the title and make it more readable
            clean_title = title.replace('_', ' ').replace('-', ' ')
            words = clean_title.split()
            
            # Take first 3-5 meaningful words
            meaningful_words = [word for word in words if len(word) > 2][:4]
            
            return ' '.join(meaningful_words)
        except:
            return title[:50]  # Fallback to first 50 characters 