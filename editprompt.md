Below is a single-purpose README.md that explains how to make one universal template (templates/base.j2) drive every category, while still letting each product inject its own headline, benefits and style automatically.

markdown
Copy
Edit
# 🌍 One-Template-Fits-All  (`templates/base.j2`)

This project now uses **one** Jinja2 template to render *every* Telegram
deal – no per-category overrides required.  
All variation (text, emojis, bullets, price format) comes from the
**product dictionary** that `ali_client + copy_ai` build at runtime.

templates/
└─ base.j2 ← edit this single file and every post updates

yaml
Copy
Edit

---

## 1. Recommended universal layout (`base.j2`)

```jinja2
{# -------- HEADER -------- #}
{{ product.header_emoji }} **{{ product.short_name }} – עכשיו במבצע!** {{ product.header_emoji }}

{% if product.tagline %}
{{ product.tagline }}
{% else %}
מחפשים לשדרג את החוויה? קבלו את הפתרון המושלם!
{% endif %}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  
📦 **{{ product.full_name }}**  
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💰 **מחיר: ₪{{ product.price_ils }}
{% if product.orig_price_ils %} במקום ₪{{ product.orig_price_ils }}{% endif %}**
{% if product.discount_percent %}
 – חיסכון של {{ product.discount_percent }}%!
{% endif %}

🎯 **יתרונות בולטים:**
{% for bullet in product.bullets %}
- {{ bullet }}
{% endfor %}

🛒 **הזמינו עכשיו – מלאי מוגבל!**  
👉 {{ short_link }}

✨ {{ product.closing_line or 'תנו לעצמכם את הפינוק שמגיע לכם!' }}
Everything in bold or italic is filled dynamically; the template
itself never changes when you switch categories.

2. Fields your code must supply
Key (string)	Example (Towels)
header_emoji	🔥 or 🌀
short_name	מגבת גוף
full_name	מגבת קורל ורד עם קשת
price_ils	"32.5"
orig_price_ils (opt)	"101.57"
discount_percent (opt)	68
tagline (opt)	מגבת סופגת במיוחד לפינוק אחרי המקלחת
bullets (list[str])	["סופגת מים...", "מתייבשת מהר", ...]
closing_line (opt)	הבית ראוי לניקיון מושלם!

Tip: generate header_emoji, tagline, and bullets
on-the-fly with the LLM so each category still “feels” unique.

3. Minimal Python helper
python
Copy
Edit
# copy_ai.py  (excerpt)
async def build_product_dict(raw):
    """`raw` = dict straight from AliExpress API"""
    emoji = {
        'electronics': '⚡', 'fashion': '👗', 'toys': '🧸',
        # default:
    }.get(raw['category'], '🛒')

    bullets = await llm_to_bullets(raw)   # 3 lines from LLM
    return {
        'header_emoji': emoji,
        'short_name':   raw['title'][:28],
        'full_name':    raw['title'],
        'price_ils':    raw['price_ils'],
        'orig_price_ils': raw.get('orig_price_ils'),
        'discount_percent': raw.get('discount_percent'),
        'tagline':      raw.get('tagline'),
        'bullets':      bullets,
        'closing_line': None,   # optional
    }
4. Quick local preview
powershell
Copy
Edit
# venv active
python - <<'PY'
from jinja2 import Environment, FileSystemLoader
env = Environment(loader=FileSystemLoader('templates'))
tpl = env.get_template('base.j2')

mock = {
    'header_emoji':'🔥',
    'short_name':'מגבת גוף מפנקת',
    'full_name':'מגבת קורל ורד עם קשת',
    'price_ils':'32.5',
    'orig_price_ils':'101.57',
    'discount_percent':68,
    'bullets':[
        'סופגת מים בצורה מעולה',
        'מתייבשת במהירות',
        'אינה משאירה שערות',
        'עיצוב אופנתי ונעים'
    ],
    'tagline':'לצאת מהמקלחת ולהרגיש ספא בבית',
    'closing_line':'תנו לבית שלכם את הניקיון שמגיע לו!'
}
print(tpl.render(product=mock, short_link='https://s.click.aliexpress.com/e/_on4A7z1'))
PY
5. Gotchas & pro-tips
Markdown vs. HTML – The template uses Telegram-HTML syntax
(<b>, <i>) inside bold-stars; keep it consistent.

Line breaks – Telegram collapses single ↵; use an empty line or
two spaces at EOL to force a break.

Emojis – 🔥, ⚡, 🧸, 👗, 🛠️ are safe on all devices.

Now every category—from power drills to baby toys—will share the same
polished format, while product-specific content keeps each post fresh.
Edit one file → entire bot updates. Enjoy!

pgsql
Copy
Edit

Save it as **`README.md`** in your repo (or inside the `templates/`
folder) and hand it to anyone who needs to tweak the look in the future.

::contentReference[oaicite:0]{index=0}






Sources

Ask ChatGPT
