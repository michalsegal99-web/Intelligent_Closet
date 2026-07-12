# ai_engine/shopping_advisor.py

# נייבא את הפונקציות שאנחנו צריכים מקבצים אחרים שכבר יצרת בעבר
try:
    from ai_engine.color_theory import get_complementary_hex, calculate_color_distance
except ImportError:
    # אם שמרת אותן בקובץ אחר, כדאי לתקן את הנתיב כאן
    pass

from ai_engine.logic_rules import is_valid_combination
from database.db_manager import get_user_closet_items

# מיפוי קטגוריות טקסטואלי למספרים של ה-YOLO
CATEGORY_NAMES = {
    0: "חולצה קצרה / טופ",
    1: "סוודר / עליונית",
    2: "מכנסיים",
    3: "מכנסיים קצרים / חצאית",
    4: "נעליים",
    5: "מעיל / ז'קט",
    6: "פריט גוף-שלם (שמלה/אוברול)",
    7: "כובע",
    8: "צעיף / אקססוריז"
}


def recommend_next_purchase(user_id: str):
    """
    סורקת את הארון וממליצה איזה פריט חדש כדאי לקנות
    כדי לייצר מקסימום לוקים חדשים עם מה שכבר קיים.
    """
    # 1. שולפים את כל הארון של המשתמש מהדאטה-בייס
    closet_items = get_user_closet_items(user_id)

    if not closet_items or len(closet_items) < 3:
        return {"error": "אין מספיק פריטים בארון כדי להפיק תובנות קנייה. המשיכי להעלות פריטים!"}

    candidates = []

    # 2. יצירת "פריטי חלומות": לכל פריט בארון נחשב איזה פריט משלים מושלם עבורו
    for item in closet_items:
        item_cat = item.get("id_category")
        item_color = item.get("hex_color")

        if item_cat is None or not item_color:
            continue

        # מציאת הצבע המשלים המושלם
        ideal_color = get_complementary_hex(item_color)

        # עוברים על כל סוגי הקטגוריות האפשריים (0 עד 8)
        for potential_cat in range(9):
            # מוודאים שהשילוב הגיוני (למשל לא להמליץ על חולצה לחולצה)
            if is_valid_combination(item_cat, potential_cat):
                candidates.append({
                    "category": potential_cat,
                    "ideal_color": ideal_color,
                    "source_item_id": item.get("id_item")
                })

    best_candidate = None
    max_matches = 0
    COLOR_DISTANCE_THRESHOLD = 150  # עד כמה הצבע צריך להיות קרוב כדי להיחשב התאמה

    # 3. דירוג המועמדים: איזה "פריט חלומות" יתאים להכי הרבה בגדים קיימים בארון?
    for candidate in candidates:
        already_owns = False

        # בדיקה - האם כבר יש למשתמש פריט כזה בארון?
        for ex_item in closet_items:
            if ex_item.get("id_category") == candidate["category"]:
                if ex_item.get("hex_color"):
                    dist = calculate_color_distance(candidate["ideal_color"], ex_item.get("hex_color"))
                    if dist < 80:  # אם יש פריט מאותה קטגוריה ובצבע כמעט זהה
                        already_owns = True
                        break

        if already_owns:
            continue  # מדלגים הלאה, אין טעם להמליץ לקנות משהו שכבר יש

        # ספירת כמות הלוקים החדשים שהפריט הזה ייצור
        matches_count = 0
        matched_items = []

        for existing_item in closet_items:
            ex_cat = existing_item.get("id_category")
            ex_color = existing_item.get("hex_color")

            if ex_cat is None or not ex_color:
                continue

            # האם המועמד יכול להשתלב יפה עם הפריט הקיים הזה?
            if is_valid_combination(candidate["category"], ex_cat):
                ex_ideal = get_complementary_hex(ex_color)
                dist = calculate_color_distance(candidate["ideal_color"], ex_ideal)

                # אם הצבע קרוב מספיק להתאמה טובה
                if dist < COLOR_DISTANCE_THRESHOLD:
                    matches_count += 1
                    matched_items.append(existing_item)

        # עדכון המועמד המוביל (זה שמתאים להכי הרבה פריטים)
        if matches_count > max_matches:
            max_matches = matches_count
            best_candidate = candidate
            best_candidate["matched_count"] = matches_count
            best_candidate["matched_items"] = matched_items

    # 4. החזרת התוצאה הסופית לממשק המשתמש
    if best_candidate and max_matches > 0:
        cat_name = CATEGORY_NAMES.get(best_candidate["category"], "פריט לבוש")
        return {
            "success": True,
            "recommended_category_id": best_candidate["category"],
            "recommended_category_name": cat_name,
            "recommended_hex": best_candidate["ideal_color"],
            "matches_count": max_matches,
            "matched_items": best_candidate["matched_items"]
        }
    else:
        return {"error": "נראה שהארון שלך מגוון ומאוזן מאוד! כרגע אין לנו המלצה דחופה לקנייה."}