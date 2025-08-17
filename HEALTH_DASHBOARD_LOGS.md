# 📊 Health Dashboard - Logging Feature

הוספתי פונקציונליות לוגים מתקדמת ל-Health Monitor Dashboard שלך!

## ✨ מה חדש?

### 🔧 Backend (health_monitor.py)
- **Custom Log Handler**: אוסף אוטומטית לוגים מכל המערכות
- **Log Storage**: שומר 1000 לוגים אחרונים בזיכרון
- **REST API Endpoints**: 
  - `GET /logs` - קבלת לוגים עם פילטרים
  - `GET /logs/levels` - סטטיסטיקות רמות לוג
  - `DELETE /logs` - ניקוי לוגים
- **Enhanced Logging**: הוספתי לוגים מפורטים לכל בדיקות הבריאות

### 🎨 Frontend (LogsPanel.js)
- **Real-time Logs**: לוגים בזמן אמת עם רענון אוטומטי
- **Level Filtering**: פילטר לפי רמת לוג (INFO, WARNING, ERROR, etc.)
- **Auto-scroll**: גלילה אוטומטית ללוגים חדשים
- **Export/Clear**: הורדה וניקוי לוגים
- **Collapsible Panel**: ממשק מתקפל לחיסכון במקום
- **Hebrew Support**: תמיכה מלאה בעברית

## 🚀 איך להשתמש?

### 1. הפעלת Health Monitor
```bash
python health_monitor.py
```

### 2. פתיחת Dashboard
נווט ל: `http://localhost:8000`

### 3. צפייה בלוגים
- לחץ על החץ בפאנל "System Logs" להרחבה
- בחר רמת לוג לפילטר (אופציונלי)
- הפעל/כבה גלילה אוטומטית
- הורד או נקה לוגים לפי הצורך

### 4. יצירת לוגים לבדיקה
```bash
python test_health_logs.py
```

## 📋 תכונות מתקדמות

### פילטר רמות לוג
- **DEBUG**: מידע טכני מפורט
- **INFO**: מידע כללי על פעילות המערכת  
- **WARNING**: אזהרות שדורשות תשומת לב
- **ERROR**: שגיאות שמפריעות לפעילות
- **CRITICAL**: שגיאות קריטיות שדורשות התערבות מיידית

### צבעים ואייקונים
- 🔵 INFO - כחול
- 🟡 WARNING - צהוב  
- 🔴 ERROR - אדום
- ⚫ CRITICAL - אדום כהה

### ייצוא לוגים
הלוגים נשמרים בפורמט:
```
[2024-12-19 14:30:25] INFO health_monitor: Health check completed: 4/4 services healthy
[2024-12-19 14:30:26] WARNING bot: Group migration detected for group_tools
```

## 🔧 התאמה אישית

### הוספת לוגרים חדשים
ב-`health_monitor.py`, הוסף לרשימה:
```python
loggers_to_monitor = [
    'health_monitor',
    'bot', 
    'scheduler',
    'YOUR_NEW_LOGGER_NAME'  # הוסף כאן
]
```

### שינוי כמות לוגים
```python
log_storage = deque(maxlen=2000)  # שמור 2000 במקום 1000
```

### התאמת רענון
ב-`LogsPanel.js`:
```javascript
const interval = setInterval(fetchLogs, 5000); // רענן כל 5 שניות
```

## 🐛 פתרון בעיות

### לוגים לא מופיעים
1. ודא ש-health_monitor.py רץ
2. בדוק שהלוגרים מוגדרים נכון
3. נסה לרענן את הדפדפן

### שגיאות CORS
הוודא שה-CORS middleware מוגדר ב-FastAPI

### ביצועים איטיים
- הקטן את כמות הלוגים המוצגים
- הגבל את תדירות הרענון

## 📈 סטטיסטיקות

הפאנל מציג:
- **סה"כ לוגים**: כמות כוללת של לוגים במערכת
- **לוגים מסוננים**: כמות לוגים לאחר פילטר
- **פילוג לפי רמות**: כמה לוגים מכל רמה

## 🎯 השימושים המומלצים

1. **מוניטורינג**: עקוב אחר בריאות המערכות בזמן אמת
2. **דיבאג**: זהה בעיות ושגיאות במהירות
3. **ביצועים**: עקוב אחר זמני תגובה ועומסים
4. **אבטחה**: זהה פעילות חשודה או כשלים

---

🎉 **מזל טוב!** עכשיו יש לך מערכת לוגים מתקדמת ב-Health Dashboard שלך!
