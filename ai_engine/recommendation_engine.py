import pandas as pd
from apyori import apriori
from database.db_manager import supabase


def fetch_user_looks(user_id: str):
    """
    פונקציה ששולפת את כל הלוקים של המשתמש והפריטים שבהם,
    מותאמת במדויק לסכמת ה-SQL ומסננת את המידע לפי מזהה המשתמש.
    """
    try:
        # שליפת הנתונים עם שמות העמודות המדויקים לפי ה-SQL
        # הסינון eq("id_user", user_id) מבטיח שנקבל רק לוקים של המשתמש הספציפי
        response = supabase.table("looks").select(
            "id_look, look_items(id_item, items(id_category, hex_color))"
        ).eq("id_user", user_id).execute()

        looks_data = response.data
        if not looks_data:
            print("לא נמצאו לוקים עבור המשתמש הזה.")
            return []

        # סידור הנתונים לפורמט של "טרנזקציות" (רשימה של רשימות)
        transactions = []
        for look in looks_data:
            look_items = look.get("look_items", [])

            # ניצור רשימה של הקטגוריות שנמצאות בלוק הזה
            current_look_categories = []
            for item_relation in look_items:
                item_details = item_relation.get("items")
                if item_details and item_details.get("id_category"):
                    current_look_categories.append(item_details["id_category"])

            # נוסיף את הלוק לרשימת הטרנזקציות רק אם יש בו יותר מפריט אחד
            # (אי אפשר לייצר חוקיות על סמך פריט בודד)
            if len(current_look_categories) > 1:
                transactions.append(current_look_categories)

        print(f"נשלפו {len(transactions)} לוקים שימושיים (עם יותר מפריט אחד).")
        return transactions

    except Exception as e:
        print(f"שגיאה בשליפת הנתונים: {e}")
        return []


def generate_style_rules(user_id: str):
    """
    הפונקציה הראשית של מנוע ההמלצות:
    מייצרת חוקי סטייל אישיים על סמך הלוקים של המשתמש בלבד.
    """
    print(f"מתחיל ניתוח העדפות עבור משתמש: {user_id}...")

    # שולחים את מזהה המשתמש לפונקציית השליפה
    transactions = fetch_user_looks(user_id)

    # בדיקה האם יש מספיק נתונים לאימון (לפחות 2 לוקים מלאים)
    if len(transactions) < 2:
        return {"error": "אין עדיין מספיק לוקים בארון כדי לייצר המלצות חכמות. נסי ליצור עוד לוקים!"}

    # הרצת אלגוריתם Apriori
    rules = apriori(transactions, min_support=0.2, min_confidence=0.5)
    recommendations = []

    # עיבוד התוצאות מהאלגוריתם
    for rule in rules:
        for ordered_stat in rule.ordered_statistics:
            base_item = list(ordered_stat.items_base)
            add_item = list(ordered_stat.items_add)

            if base_item and add_item:
                recommendations.append({
                    "if_chosen_category": base_item[0],
                    "recommended_category": add_item[0],
                    "match_confidence": round(ordered_stat.confidence * 100, 1)
                })

    # סידור ההמלצות מהחזקה ביותר (הסיכוי הגבוה ביותר) לחלשה ביותר
    recommendations = sorted(recommendations, key=lambda x: x['match_confidence'], reverse=True)

    print(f"נוצרו {len(recommendations)} חוקי סטייל אישיים!")
    return recommendations