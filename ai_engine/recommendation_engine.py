import pandas as pd
from apyori import apriori
from database.db_manager import supabase
from ai_engine.logic_rules import is_valid_combination


def fetch_user_looks(user_id: str):
    """
    פונקציה ששולפת את כל הלוקים של המשתמש והפריטים שבהם.
    """
    try:
        response = supabase.table("looks").select(
            "id_look, look_items(id_item, items(id_category, hex_color))"
        ).eq("id_user", user_id).execute()

        looks_data = response.data
        if not looks_data:
            print("לא נמצאו לוקים עבור המשתמש הזה.")
            return []

        transactions = []
        for look in looks_data:
            look_items = look.get("look_items", [])
            current_look_categories = []

            for item_relation in look_items:
                item_details = item_relation.get("items")
                if item_details and item_details.get("id_category"):
                    current_look_categories.append(item_details["id_category"])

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
    מייצרת חוקי סטייל אישיים על סמך הלוקים של המשתמש בלבד, ומסננת התנגשויות לוגיות.
    """
    print(f"מתחיל ניתוח העדפות עבור משתמש: {user_id}...")
    transactions = fetch_user_looks(user_id)

    if len(transactions) < 2:
        return {"error": "אין עדיין מספיק לוקים בארון כדי לייצר המלצות חכמות. נסי ליצור עוד לוקים!"}

    rules = apriori(transactions, min_support=0.2, min_confidence=0.5)
    recommendations = []

    for rule in rules:
        for ordered_stat in rule.ordered_statistics:
            base_item = list(ordered_stat.items_base)
            add_item = list(ordered_stat.items_add)

            if base_item and add_item:
                cat1 = base_item[0]
                cat2 = add_item[0]

                # כאן מתבצעת הבדיקה הלוגית! רק אם השילוב חוקי, נוסיף אותו.
                if is_valid_combination(cat1, cat2):
                    recommendations.append({
                        "if_chosen_category": cat1,
                        "recommended_category": cat2,
                        "match_confidence": round(ordered_stat.confidence * 100, 1)
                    })

    # סידור ההמלצות מהחזקה ביותר (הסיכוי הגבוה ביותר) לחלשה ביותר
    recommendations = sorted(recommendations, key=lambda x: x['match_confidence'], reverse=True)

    print(f"נוצרו {len(recommendations)} חוקי סטייל אישיים (לאחר סינון לוגי)!")
    return recommendations