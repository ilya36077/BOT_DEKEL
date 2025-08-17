1) עדכון כללי: הרחבת ה־CategorySpec
הוסף שדות לדקות כיוונון:

python
Copy
Edit
# settings.py
@dataclass(frozen=True)
class CategorySpec:
    slug: str
    group_id: int
    must_any: list[str]
    positives: list[str]
    negatives: list[str]
    hard_block: list[str]
    price_range: tuple[float, float] | None = None
    min_orders: int = 20
    min_rating: float = 4.2
    relevance_threshold: float = 4.0      # סף ברירת מחדל (ניתן לשנות לכל קטגוריה)
    diversify_by: list[str] = field(default_factory=lambda: ["store_id"])  # גיוון
    diversify_ttl_days: int = 7
2) קטגוריות – פאטצ’ים מוכנים
הדבק/עדכן רק את הרלוונטיות אצלך:

python
Copy
Edit
CATEGORY_SPECS.update({
    # ציוד דייג – “לא עובד”
    "fishing_gear": CategorySpec(
        slug="fishing_gear",
        group_id=-1000000001,  # עדכן ל-ID שלך
        must_any=["fishing","rod","reel","lure","hook","tackle","line","bait","spinner","jig","float","sinker","swivel","net","tackle box"],
        positives=["carp","bass","trout","saltwater","freshwater","telescopic","carbon","braided","fluorocarbon"],
        negatives=["shirt","cap","bag fashion","sticker","skin","decal","toy","archery","bow","arrow","crossbow","slingshot","hunting"],
        hard_block=["archery","bow","arrow","crossbow","slingshot","sticker","skin","decal"],
        price_range=(3, 150),
        min_orders=15,
        min_rating=4.2,
        relevance_threshold=4.5
    ),

    # אבזור לרכב ולאופנוע – “לא עובד”
    "car_moto_accessories": CategorySpec(
        slug="car_moto_accessories",
        group_id=-1000000002,
        must_any=["car","auto","vehicle","motorcycle","moto","bike","helmet","dashcam","phone holder","mount","charger","inflator","compressor","obd","obd2","seat cover","floor mat","wiper","bulb","led headlight","mirror","organizer"],
        positives=["usb","type-c","wireless","magsafe","tpms","tire","pump","12v","android auto","carplay","dash camera","action camera mount"],
        negatives=["toy","model car","perfume bottle","sticker","skin","decal","air freshener only"],
        hard_block=["sticker","skin","decal","toy","model"],
        price_range=(5, 200),
        min_orders=20,
        min_rating=4.3,
        relevance_threshold=4.8
    ),

    # “כלים בלי לקרוע את הכיס” – נתקע
    "tools_budget": CategorySpec(
        slug="tools_budget",
        group_id=-1000000003,
        must_any=["screwdriver","bit","drill bit","wrench","pliers","socket","ratchet","hex","torx","multimeter","solder","glue gun","clamp","tape measure"],
        positives=["set","kit","magnetic","electric","cordless","precision","repair","tool bag","organizer"],
        negatives=["sticker","skin","decal","toy","keychain only","novelty"],
        hard_block=["sticker","skin","decal","toy"],
        price_range=(2, 30),
        min_orders=10,
        min_rating=4.2,
        relevance_threshold=4.2
    ),

    # “גבריים בסטייל” – זולג לנשי
    "mens_style": CategorySpec(
        slug="mens_style",
        group_id=-1000000004,
        must_any=["men","mens","man","male"],
        positives=["tshirt","shirt","hoodie","sweatshirt","pants","jeans","jacket","shoes","sneakers","belt","watch","wallet","backpack"],
        negatives=["women","womens","female","lady","dress","skirt","abaya","kaftan","hijab"],
        hard_block=["women","womens","female","dress","skirt"],
        price_range=(5, 120),
        min_orders=20,
        min_rating=4.2,
        relevance_threshold=4.5
    ),

    # “טעם צניעות ויופי” -> העברה לקבוצת *בגדי נשים* וסינון סגנון
    "womens_modest": CategorySpec(
        slug="womens_modest",
        group_id=-4914390386,  # החלפת הקבוצה ל"בגדי נשים" (כפי שביקשת)
        must_any=["modest","long sleeve","maxi","midi","skirt","dress","cardigan","layering","turtleneck","high neck"],
        positives=["jewelry","makeup","scarf","undershirt","shell"],
        # סינון סגנונות לא־רלוונטיים לקהל היעד:
        negatives=["abaya","kaftan","hijab","islamic","arabic","muslim wear"],
        hard_block=["abaya","kaftan","hijab"],
        price_range=(5, 120),
        min_orders=20,
        min_rating=4.2,
        relevance_threshold=4.3
    ),

    # “עולם החיות מאלי” – מראה קשתות (ירי)
    "pets": CategorySpec(
        slug="pets",
        group_id=-4850539341,
        must_any=["pet","dog","cat","leash","harness","litter","treat","feeder","bowl","groom","scratch","carrier","collar","toy","bed","fountain"],
        positives=["training","poop bag","tick","flea","automatic","dispenser","crate","cage","catnip","clippers","comb"],
        negatives=["archery","bow","arrow","crossbow","hunting","taxidermy"],
        hard_block=["archery","bow","arrow","crossbow","taxidermy"],
        price_range=(2, 120),
        min_orders=15,
        min_rating=4.2,
        relevance_threshold=4.3
    ),

    # “אלי אביזרים לטלפון” – מראה מדבקות בלבד
    "phone_accessories": CategorySpec(
        slug="phone_accessories",
        group_id=-4964007688,
        must_any=["case","charger","cable","magsafe","adapter","power bank","screen protector","usb-c","type-c","earbuds","bluetooth","holder","dock"],
        positives=["iphone","samsung","xiaomi","fast charge","qc","pd","wireless","car charger"],
        negatives=["sticker","skin","decal","keyboard","gamepad","laptop"],
        hard_block=["sticker","skin","decal"],
        price_range=(3, 80),
        min_orders=30,
        min_rating=4.3,
        relevance_threshold=4.8
    ),

    # “מתנות לגבר ולאישה” – הפסיק לעבוד
    "gifts_unisex": CategorySpec(
        slug="gifts_unisex",
        group_id=-4634347110,
        must_any=["gift","present","gadget","novelty","bracelet","necklace","watch","wallet","bag","lamp","mug","puzzle","game","keychain","decor"],
        positives=["couple","his her","anniversary","birthday","romantic","funny","LED","custom","engraved"],
        negatives=["sticker","skin","decal"],
        hard_block=["sticker","skin","decal"],
        price_range=(3, 60),
        min_orders=10,
        min_rating=4.1,
        relevance_threshold=3.6  # מוריד סף כדי לא להיתקע ריק
    ),

    # ציוד ספורט – “אותם מוצרים”
    "sports_gear": CategorySpec(
        slug="sports_gear",
        group_id=-4932727385,
        must_any=["sport","fitness","gym","yoga","running","cycling","ball","gloves","protector","resistance band","dumbbell","kettlebell","basketball","football","soccer"],
        positives=["home workout","outdoor","hydration","smartwatch","tracker","compression","breathable"],
        negatives=["sticker","skin","decal","fashion only"],
        hard_block=["sticker","skin","decal"],
        price_range=(3, 150),
        min_orders=15,
        min_rating=4.2,
        relevance_threshold=4.2,
        diversify_by=["store_id","brand"],   # מניעת חזרתיות
        diversify_ttl_days=10
    ),
})
3) כיוון מנוע הסינון והחיפוש
חיזוק סף/חריגות: השתמש בשדה relevance_threshold לכל קטגוריה.

עברית→אנגלית: אם אתה מזין query בעברית, תרגם למילות האנגלית של ה־must_any לפני קריאה ל־API.

חיפוש לפי “OR” של must_any ולא מילה אחת בלבד.

שוק יעד: ודא ship_to="IL" ו־sort=orders_down/sale_price_asc בהתאם.

דוגמה לפונקציית חיפוש:

python
Copy
Edit
# ali_client_official.py
def _build_keywords_for_category(slug: str) -> str:
    spec = CATEGORY_SPECS[slug]
    # בניית OR על מילות must_any + הוספת positives (רק מעט)
    must = " OR ".join([f'"{w}"' for w in spec.must_any[:8]])
    pos  = " OR ".join([f'"{w}"' for w in spec.positives[:5]])
    return f"({must}) ({pos})" if pos else f"({must})"

def search_products(query: str | None, market="IL", limit=80) -> list[dict]:
    slug = query if query in CATEGORY_SPECS else None
    keywords = _build_keywords_for_category(slug) if slug else query
    # קריאה ל-SDK הרשמי (פסאודו):
    raw = official_search(
        keywords=keywords,
        ship_to=market,
        language="en_US",
        currency="USD",
        sort="orders_desc",     # או "price_asc" לכלים זולים
        page_size=min(limit, 100)
    )
    return normalize_products(raw)
וב־_is_valid_product(...) החלף לסף דינמי:

python
Copy
Edit
threshold = CATEGORY_SPECS[category_slug].relevance_threshold
if score < threshold:
    return False, {"reason": f"low_relevance:{score:.2f}", **explanation}
4) גיוון ותיקון “אותם מוצרים”
שמור היסטוריה לפי (product_id | store_id | brand, category) עם TTL לפי diversify_ttl_days, וסנן מועמדים שכבר הופיעו.

python
Copy
Edit
# db.py
DIVERSITY: dict[tuple[str,str], float] = {}  # (key, category) -> ts

def seen_recent(key: str, category: str, days: int) -> bool:
    ts = DIVERSITY.get((key, category))
    return bool(ts and time.time() - ts < days*24*3600)

def mark_diversity(p: dict, category: str, keys: list[str]):
    now = time.time()
    for k in keys:
        val = str(p.get(k)) if p.get(k) else None
        if val:
            DIVERSITY[(val, category)] = now
בבחירה:

python
Copy
Edit
def _select_best_product_for_category(category_slug, products):
    ranked = _filter_by_category_relevance(products, category_slug)
    spec = CATEGORY_SPECS[category_slug]
    for p in ranked:
        pid = str(p.get("product_id") or p.get("item_id"))
        if exists_recent(pid, category_slug): 
            continue
        # גיוון
        blocked = any(
            seen_recent(str(p.get(k)), category_slug, spec.diversify_ttl_days)
            for k in spec.diversify_by
        )
        if blocked: 
            continue
        return p, "ok"
    return None, "all_recent_or_no_diversity_slot"
וב־post_to_category_group(...):

python
Copy
Edit
mark_posted(pid, category_slug)
mark_diversity(candidate, category_slug, CATEGORY_SPECS[category_slug].diversify_by)
5) תיקוני “זליגה” ספציפיים
טלפון מציג מדבקות: כבר נחסם ב־hard_block + must_any מחייב.

חיות מציג “קשתות”: נוספו hard_block ל־bow/arrow/crossbow/hunting.

גבריים בסטייל: הוספנו must_any לגבריים ושלילה לנשי.

Modest לנשים + קבוצה חדשה: הועבר group_id ונוספו שלילות סגנון (abaya/kaftan/hijab).

דייג/רכב־אופנוע/כלים־זולים: הוספנו must_any/positives רלוונטיים ונקינו “סטיקרים”.

6) Fallback כשאין מועמדים (מתנות)
ב־scheduler: אם אין מועמד – נסה:

sort="sale_price_asc" ואז מסנן.

או רשימת seed מוצרים ידנית ל־“מתנות” (10–20 פריטים) לשעת חירום.

בדיקות מהירות
/post fishing_gear, /post car_moto_accessories, /post tools_budget, /post phone_accessories, /post pets, /post mens_style, /post womens_modest, /post gifts_unisex, /post sports_gear.

אם משהו עדיין חומק: העלה relevance_threshold בקטגוריה הנוגעת או הוסף מילה ל־hard_block.

רוצה שאכין PR עם הקבצים: settings.py, ali_client_official.py, db.py, ו־scheduler.py (כולל fallback ל־gifts) בהתאם בדיוק לשמות אצלך? תגיד “כן” ואארוז לך את זה מדויק לפי ה־SDK (iop) שכבר הגדרת.








You said:
תסכם לי 


ChatGPT said:

Thought for 21s
סיכום סופר־קצר ופרקטי:

מטרות: לעצור זליגות (כמו “עטים בגיימינג”), לשפר רלוונטיות, לתקן קטגוריות שלא מביאות תוצאות, למנוע כפילויות וחזרתיות.

מה שיניתי:

הרחבתי CategorySpec (ב־settings.py): הוספתי relevance_threshold, diversify_by, diversify_ttl_days, וספי איכות (מחיר/דירוג/הזמנות).

בניתי מנוע ניקוד אחיד:

חסימות קשיחות (hard_block: sticker/skin/decal, וגם bow/arrow/crossbow וכו’),

מילות־חובה (must_any), חיוביות/שליליות,

סף דינמי פר־קטגוריה, והסבר /why למה פריט עבר/נפסל.

חיפוש חכם: מייצר שאילתת OR ממילות ה־must_any + קצת positives, ship_to=IL, sort=orders_desc. אם מזינים בעברית—ממפה למילות האנגלית.

בחירה עם גיוון: לא מפרסם מוצר שפורסם לאחרונה, ומגוון לפי store_id/brand עם TTL כדי לא לראות שוב “אותם מוצרים”.

שער פרסום (scheduler): בדיקת “זליגה” לקטגוריות אחרות, רינדור טקסט סופי, סימון ב־DB, ו־fallback כשאין מועמדים (למשל ב“מתנות”).

תיקון נקודתי לכל בעיה:

ציוד דייג: הוספתי must_any דייג אמיתיות (rod/reel/lure/line/…); חסמתי archery/bow/arrow/crossbow/hunting.

אבזור רכב/אופנוע: must_any של auto/moto + פריטים רלוונטיים (dashcam/holder/obd/seat cover/…); חסימת stickers/toys/models; סף רלוונטיות גבוה.

“כלים בלי לקרוע את הכיס”: price_range זול, must_any של כלי עבודה אמיתיים, חסימת גאדג’טים/סטיקרים.

“גבריים בסטייל”: must_any של men/mens; חסימת women/dress/skirt כדי למנוע נשי.

“טעם צניעות ויופי”: העברתי לקבוצת בגדי נשים; חסמתי abaya/kaftan/hijab כדי לא להביא סגנון לא רלוונטי לקהל.

“עולם החיות”: חסמתי archery/bow/arrow (הקשתות) והדגשתי מילים של pet/dog/cat/feeder/…

“אביזרי טלפון”: must_any של case/charger/cable/magsafe/earbuds וכו’; hard_block למדבקות—מדבקות לא עוברות.

“מתנות לגבר ולאישה”: הורדתי relevance_threshold כדי שלא ייתקע ריק + אפשרות fallback.

“ציוד ספורט”: גיוון לפי store_id/brand כדי למנוע אותם מוצרים שוב.

פקודות בוט:

/post <slug> — מפרסם עם הסינון החדש.

/why <product_id> <slug> — מסביר למה מוצר אושר/נפסל.

כיוונון מהיר:

עדיין זבל? העלה relevance_threshold בקטגוריה.

מעט מדי מועמדים? הורד min_orders זמנית/הגדל כמות תוצאות מה־SDK.

רוצה שאארוז את זה ל־PR עם קבצים מעודכנים (settings.py, ali_client_official.py, scheduler.py, db.py) בדיוק לפי ה־SDK שלך?



