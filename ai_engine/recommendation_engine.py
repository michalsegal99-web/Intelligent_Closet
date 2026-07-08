import random
import pandas as pd
from apyori import apriori
from database.db_manager import supabase
from ai_engine.logic_rules import is_valid_combination


def fetch_user_looks(user_id: str):
    """
    פונקציה ששולפת את כל הלוקים של המשתמש והפריטים שבהם לצורך למידת סטייל.
    """
    try:
        response = supabase.table("looks").select(
            "id_look, look_items(id_item, items(id_category, hex_color))"
        ).eq("id_user", user_id).execute()

        looks_data = response.data
        if not looks_data:
            return []

        transactions = []
        for look in looks_data:
            look_items = look.get("look_items", [])
            current_look_categories = []
            for item_relation in look_items:
                item_details = item_relation.get("items")
                if item_details and item_details.get("id_category") is not None:
                    current_look_categories.append(item_details["id_category"])

            if len(current_look_categories) > 1:
                transactions.append(current_look_categories)
        return transactions
    except Exception as e:
        print(f"שגיאה בשליפת הנתונים: {e}")
        return []


def fetch_all_user_items(user_id: str):
    """
    שולף את כל הפריטים של המשתמש מהארון כדי שנוכל להרכיב מהם לוקים.
    כולל את סטטוס הכביסה (laundry_state).
    """
    try:
        response = supabase.table("items").select(
            "id_item, id_category, image_url, laundry_state"
        ).eq("id_user", user_id).execute()

        return response.data or []
    except Exception as e:
        print(f"שגיאה בשליפת פריטי המשתמש: {e}")
        return []


def generate_style_rules(user_id: str):
    """
    הפונקציה הראשית של מנוע ההמלצות (חוקי apriori).
    """
    transactions = fetch_user_looks(user_id)
    if len(transactions) < 2:
        return []

    rules = apriori(transactions, min_support=0.2, min_confidence=0.5)
    recommendations = []

    for rule in rules:
        for ordered_stat in rule.ordered_statistics:
            base_item = list(ordered_stat.items_base)
            add_item = list(ordered_stat.items_add)

            if base_item and add_item:
                cat1 = base_item[0]
                cat2 = add_item[0]

                if is_valid_combination(cat1, cat2):
                    recommendations.append({
                        "cat1": cat1,
                        "cat2": cat2,
                        "confidence": round(ordered_stat.confidence * 100, 1)
                    })

    return sorted(recommendations, key=lambda x: x['confidence'], reverse=True)


def generate_proposed_looks(user_id: str, num_looks: int = 3):
    """
    הפונקציה המרכזית לתצוגה:
    מרכיבה לוקים מלאים (עם תמונות) למשתמש, תוך סינון פריטים שבכביסה ושמירה על חוקיות לוגית.
    """
    rules = generate_style_rules(user_id)
    if not rules:
        return {"error": "אין עדיין מספיק נתונים או חוקיות כדי להרכיב לוקים. כדאי להוסיף עוד לוקים לארון!"}

    all_items = fetch_all_user_items(user_id)
    if not all_items:
        return {"error": "לא נמצאו פריטים בארון כדי להרכיב לוק."}

    # סידור הפריטים לפי קטגוריות לגישה מהירה - וסינון פריטים בכביסה
    items_by_category = {}
    for item in all_items:
        # בדיקה האם הפריט בכביסה. אם כן - מדלגים עליו
        if item.get("laundry_state", False):
            continue

        cat_id = item["id_category"]
        if cat_id not in items_by_category:
            items_by_category[cat_id] = []
        items_by_category[cat_id].append(item)

    proposed_looks = []
    seen_combinations = set()

    for rule in rules:
        cat1 = rule["cat1"]
        cat2 = rule["cat2"]

        # מוודאים שיש לפחות פריט אחד זמין (שלא בכביסה) מכל קטגוריה בארון
        if cat1 in items_by_category and cat2 in items_by_category:
            # בחירת פריט אקראי מתוך הפריטים הזמינים
            item1 = random.choice(items_by_category[cat1])
            item2 = random.choice(items_by_category[cat2])

            combo_id = tuple(sorted([item1["id_item"], item2["id_item"]]))

            # מניעת כפילויות של אותו לוק בדיוק באותה שליפה
            if combo_id not in seen_combinations:
                seen_combinations.add(combo_id)

                proposed_looks.append({
                    "confidence": rule["confidence"],
                    "items": [item1, item2]
                })

        if len(proposed_looks) >= num_looks:
            break

    if not proposed_looks:
        return {"error": "מצאנו חוקיות, אבל כל הפריטים המתאימים נמצאים כרגע בכביסה (או שחסרים בארון)."}

    return proposed_looks