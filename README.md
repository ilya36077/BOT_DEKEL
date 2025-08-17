# UNA - Telegram × AliExpress Affiliate Bot

> **UNA** - בוט טלגרם אוטומטי שמחפש דילים חמים באליאקספרס, יוצר קישורי שותפים, ומפרסם הודעות קידומיות בעברית ב-18 קבוצות טלגרם שונות עם בדיקות A/B לשיפור ביצועים.

## 🚀 תכונות עיקריות

- **🔍 חיפוש אוטומטי**: מחפש דילים חמים באליאקספרס כל 30 דקות
- **📝 הודעות בעברית**: יוצר הודעות קידומיות מותאמות אישית בעברית
- **🎯 בדיקות A/B**: בודק שתי גרסאות של כל הודעה לשיפור ביצועים
- **📊 מעקב ביצועים**: עוקב אחר קליקים וצפיות לכל פוסט
- **🔗 קישורי שותפים**: יוצר אוטומטית קישורי שותפים מקוצרים
- **📱 18 קטגוריות**: מפרסם ב-18 קבוצות טלגרם שונות (קטגוריה לכל קבוצה)
- **🤖 ממשק ניהול**: פקודות טלגרם לניהול וניטור הבוט

## 📋 דרישות מערכת

| רכיב | גרסה מומלצת | מטרה |
|------|---------------|------|
| **Python** | ≥ 3.11 | הרצת הקוד האסינכרוני |
| **Git** | latest | שכפול וניהול גרסאות |
| **AliExpress Affiliate** | appKey, appSecret, siteId, adzoneId | חיפוש מוצרים + יצירת קישורי שותפים |
| **BotFather token** | — | שליחת הודעות לטלגרם |
| **OpenAI API key** | — | יצירת הודעות חכמות |
| **Docker + Compose** | ≥ 20 (אופציונלי) | פריסה קלה על שרת |

## 🛠️ התקנה והגדרה

### 1. שכפול הפרויקט

```bash
# שכפול הפרויקט
git clone https://github.com/your-username/una-bot.git
cd una-bot

# יצירת סביבה וירטואלית
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# התקנת תלויות
pip install -r requirements.txt
```

### 2. הגדרת משתני סביבה

צור קובץ `.env` בתיקיית הפרויקט:

```bash
# העתק את הקובץ לדוגמה
cp env_example.txt .env
```

ערוך את הקובץ `.env` עם הפרטים שלך:

```env
# הגדרות בוט טלגרם
TELEGRAM_TOKEN=your_telegram_bot_token_here

# הגדרות שותפים אליאקספרס
ALI_APP_KEY=your_aliexpress_app_key
ALI_APP_SECRET=your_aliexpress_app_secret
SITE_ID=your_site_id
ADZONE_ID=your_adzone_id

# הגדרות OpenAI/OpenRouter
OPENAI_API_KEY=your_openai_api_key
OPENAI_BASE_URL=https://api.openai.com/v1

# הגדרות מסד נתונים
DATABASE_URL=sqlite:///una_bot.db

# מזההי קבוצות טלגרם (18 קטגוריות)
GROUP_ELECTRONICS=-1001234567890
GROUP_FASHION=-1001234567891
GROUP_HOME=-1001234567892
GROUP_BEAUTY=-1001234567893
GROUP_SPORTS=-1001234567894
GROUP_TOYS=-1001234567895
GROUP_AUTOMOTIVE=-1001234567896
GROUP_HEALTH=-1001234567897
GROUP_GARDEN=-1001234567898
GROUP_OFFICE=-1001234567899
GROUP_PET=-1001234567900
GROUP_BABY=-1001234567901
GROUP_JEWELRY=-1001234567902
GROUP_TOOLS=-1001234567903
GROUP_OUTDOOR=-1001234567904
GROUP_KITCHEN=-1001234567905
GROUP_BATHROOM=-1001234567906
GROUP_LIGHTING=-1001234567907
```

### 3. הגדרת בוט טלגרם

1. פנה ל-[@BotFather](https://t.me/botfather) בטלגרם
2. צור בוט חדש עם הפקודה `/newbot`
3. העתק את הטוקן שקיבלת לקובץ `.env`
4. הוסף את הבוט לכל 18 הקבוצות כמנהל
5. העתק את מזההי הקבוצות לקובץ `.env`

### 4. הגדרת שותפים אליאקספרס

1. הירשם לתוכנית השותפים של אליאקספרס
2. קבל את הפרטים הבאים:
   - `app_key`
   - `app_secret`
   - `site_id`
   - `adzone_id`
3. הכנס אותם לקובץ `.env`

### 5. הגדרת OpenAI/OpenRouter

1. הירשם ל-[OpenAI](https://openai.com) או [OpenRouter](https://openrouter.ai)
2. קבל מפתח API
3. הכנס אותו לקובץ `.env`

## 🚀 הפעלה

### הפעלה מקומית

```bash
# הפעלת הבוט (כולל סכדולר)
python bot.py

# או הפעלת הסכדולר בלבד
python scheduler.py
```

### הפעלה עם Docker

```yaml
# docker-compose.yml
version: "3.9"
services:
  una-bot:
    build: .
    env_file: .env
    restart: always
    volumes:
      - ./data:/app/data
  db:
    image: postgres:16
    environment:
      POSTGRES_DB: una_bot
      POSTGRES_USER: una
      POSTGRES_PASSWORD: password
    volumes:
      - db_data:/var/lib/postgresql/data
    restart: always

volumes:
  db_data:
```

```bash
# בנייה והפעלה
docker-compose up -d
```

## 📊 פקודות בוט

| פקודה | תיאור |
|-------|-------|
| `/start` | הודעת פתיחה ומידע על הבוט |
| `/help` | עזרה ופקודות זמינות |
| `/test` | בדיקת מוצר לדוגמה |
| `/stats` | סטטיסטיקות ביצועים |
| `/categories` | רשימת כל הקטגוריות |
| `/post` | פרסום ידני לקטגוריה ספציפית |

## 🏗️ מבנה הפרויקט

```
una-bot/
├── bot.py              # נקודת כניסה ראשית לבוט
├── ali_client.py       # לקוח API אליאקספרס
├── copy_ai.py          # יצירת הודעות עם AI
├── db.py               # מודלים ומסד נתונים
├── scheduler.py        # סכדולר אוטומטי
├── settings.py         # הגדרות וקונפיגורציה
├── requirements.txt    # תלויות Python
├── env_example.txt     # דוגמה למשתני סביבה
└── README.md           # קובץ זה
```

## 📈 מעקב ביצועים

הבוט עוקב אחר:

- **פוסטים**: מספר הפוסטים שפורסמו
- **קליקים**: מספר הקליקים על כל קישור
- **צפיות**: מספר הצפיות בכל פוסט
- **CTR**: יחס קליקים לצפיות
- **בדיקות A/B**: איזו גרסה עובדת טוב יותר

## 🔧 התאמה אישית

### שינוי תדירות פרסום

ערוך את `settings.py`:

```python
POSTING_INTERVAL_MINUTES = 30  # שנה ל-15, 60, וכו'
```

### הוספת קטגוריות חדשות

ערוך את `settings.py`:

```python
TELEGRAM_GROUPS = {
    'new_category': os.getenv('GROUP_NEW_CATEGORY'),
    # ... קטגוריות קיימות
}
```

### התאמת הודעות AI

ערוך את `copy_ai.py`:

```python
def _generate_variant_a(self, context):
    # שנה את הפרומפט ליצירת הודעות
    prompt = "הפרומפט החדש שלך..."
```

## 🐛 פתרון בעיות

### בעיות נפוצות

1. **"No products found"**
   - בדוק את פרטי השותפים של אליאקספרס
   - ודא שהקטגוריות מוגדרות נכון

2. **"Telegram error"**
   - ודא שהבוט הוא מנהל בכל הקבוצות
   - בדוק את הטוקן של הבוט

3. **"OpenAI error"**
   - בדוק את מפתח ה-API
   - ודא שיש לך קרדיטים מספיקים

### לוגים

הבוט מייצר לוגים מפורטים. בדוק את הלוגים למידע נוסף:

```bash
tail -f una_bot.log
```

## 📄 רישיון

MIT License - ראה קובץ `LICENSE` לפרטים.

## 🤝 תרומה

תרומות יתקבלו בברכה! אנא:

1. Fork את הפרויקט
2. צור branch חדש (`git checkout -b feature/amazing-feature`)
3. Commit את השינויים (`git commit -m 'Add amazing feature'`)
4. Push ל-branch (`git push origin feature/amazing-feature`)
5. פתח Pull Request

## 📞 תמיכה

- **Issues**: [GitHub Issues](https://github.com/your-username/una-bot/issues)
- **דוא"ל**: support@una-bot.com
- **טלגרם**: [@UNABotSupport](https://t.me/UNABotSupport)

---

**UNA Bot** - הפוך את השיווק השותפים לאוטומטי! 🚀 