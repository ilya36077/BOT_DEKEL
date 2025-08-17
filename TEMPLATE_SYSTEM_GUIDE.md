# 🎨 מדריך מערכת התבניות - Template System Guide

## תיאור כללי
מערכת תבניות מתקדמת שמפרידה בין עיצוב ההודעה לתוכן הדינמי. שלד קבוע + שדות שמתחלפים בכל מוצר.

## מבנה המערכת

### 📁 קבצים עיקריים
- `templates/base_hebrew.j2` - תבנית עברית
- `templates/base_english.j2` - תבנית אנגלית  
- `template_renderer.py` - מנוע העיבוד
- `copy_ai.py` - יצירת תוכן AI

### 🏗️ מבנה התבנית

```jinja2
{{headline_emoji}} <b>{{headline}}</b> {{headline_emoji}}  

{{tagline}}  

<b>מאפיינים עיקריים:</b>  
✔ {{bullet1}}  
✔ {{bullet2}}  
✔ {{bullet3}}  
✔ {{bullet4}}  
✔ {{bullet5}}  

💰 <b>מחיר מיוחד: ${{price}} (≈ ₪{{price_ils}})</b> {{shipping}}  
{% if coupon_line %}{{coupon_line}}  
{% endif %}{% if coins_line %}{{coins_line}}  
{% endif %}
👉 {{short_link}}

https://t.me/addlist/akbGrDza0ckwMjE0
הצטרפו לתיקיית הערוצים שלנו ⏬⏬
```

## שדות דינמיים

| שדה | מקור | דוגמה |
|-----|------|--------|
| `{{headline_emoji}}` | קטגוריה | 🎬 |
| `{{headline}}` | AI + מוצר | "מקרן 4K חכם TD80W" |
| `{{tagline}}` | AI | "הפכו כל חלל לקולנוע ביתי!" |
| `{{bullet1-5}}` | AI | "רזולוציית 4K מדהימה" |
| `{{price}}` | API | 54.99 |
| `{{price_ils}}` | המרה | 204 |
| `{{shipping}}` | לוגיקה | "עם משלוח חינם ✈️" |
| `{{coupon_line}}` | API | "קוד: SAVE20" |
| `{{coins_line}}` | קבוע | "מטבעות AliExpress" |
| `{{short_link}}` | API | קישור מקוצר |

## איך זה עובד?

### 1. קריאה למערכת
```python
from copy_ai import CopyGenerator

copy_generator = CopyGenerator()
message = copy_generator.generate_template_message(product, category)
```

### 2. תהליך יצירת ההודעה
1. **AI Content**: יצירת headline, tagline, bullets
2. **Template Context**: בניית כל השדות
3. **Short Link**: יצירת קישור מקוצר
4. **Template Render**: עיבוד התבנית הסופית

### 3. בחירת תבנית
- `deals_en` → `base_english.j2`
- כל השאר → `base_hebrew.j2`

## יתרונות המערכת

✅ **עקביות** - כל ההודעות באותו פורמט  
✅ **גמישות** - קל לשנות עיצוב בקובץ אחד  
✅ **AI Content** - תוכן מותאם לכל מוצר  
✅ **רב-לשוני** - תמיכה בעברית ואנגלית  
✅ **קישורים מקוצרים** - אוטומטי מ-AliExpress  

## התאמה אישית

### שינוי עיצוב ההודעה
ערוך את `templates/base_hebrew.j2`:
```jinja2
🔥 <b>{{headline}}</b> 🔥  
{{tagline}}  
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  
💎 {{bullet1}}  
💎 {{bullet2}}  
💎 {{bullet3}}  
```

### הוספת שדות חדשים
1. הוסף לתבנית: `{{new_field}}`
2. עדכן ב-`template_renderer.py`:
```python
context = {
    'new_field': 'value',
    # ... existing fields
}
```

### שינוי אמוג'י לקטגוריה
עדכן ב-`template_renderer.py`:
```python
emojis = {
    'electronics': '⚡',
    'new_category': '🆕',
    # ...
}
```

## דוגמאות שימוש

### דוגמה 1: הודעה עברית
```
⚡ **מקרן 4K חכם TD80W** ⚡  

הפכו כל חלל לקולנוע ביתי מדהים!  

**מאפיינים עיקריים:**  
✔ רזולוציית 4K Full HD מדהימה  
✔ מערכת אנדרואיד חכמה מובנית  
✔ נייד וקל משקל לכל מקום  
✔ אפשרויות חיבור מרובות  
✔ איכות תמונה מקצועית  

💰 **מחיר מיוחד: $54.99 (≈ ₪204)** עם משלוח חינם ✈️  
השתמשו בקוד: SAVE20 לקבלת הנחה נוספת  

👉 https://s.click.aliexpress.com/e/_abc123

https://t.me/addlist/akbGrDza0ckwMjE0
הצטרפו לתיקיית הערוצים שלנו ⏬⏬
```

### דוגמה 2: הודעה אנגלית
```
⚡ **4K Smart Projector TD80W** ⚡  

Transform any space into amazing home theater!  

**Key Features:**  
✔ 4K Full HD resolution  
✔ Smart Android system built-in  
✔ Portable and lightweight design  
✔ Multiple connectivity options  
✔ Professional image quality  

💰 **Special Price: $54.99 (≈ ₪204)** with free shipping ✈️  
Use code: SAVE20 for extra discount  

👉 https://s.click.aliexpress.com/e/_abc123

https://t.me/addlist/akbGrDza0ckwMjE0
Join our channels directory ⏬⏬
```

## פתרון בעיות

### הודעה לא נוצרת
1. בדוק שקיים `templates/` directory
2. ודא שקיימים קבצי `.j2`
3. בדוק logs לשגיאות AI

### שדות חסרים
- המערכת תשתמש בערכי fallback
- בדוק שה-AI מחזיר JSON תקין

### קישור לא מקוצר
- המערכת תשתמש בקישור המקורי
- בדוק הגדרות AliExpress API

## בדיקה

```bash
# הרץ בדיקת מערכת
python test_templates.py

# בדוק תבנית ספציפית
python -c "from template_renderer import template_renderer; print(template_renderer.get_category_emoji('electronics'))"
```

---

**💡 טיפ**: לשינוי מהיר של כל ההודעות, פשוט ערוך את קובץ התבנית המתאים!