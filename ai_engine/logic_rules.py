# ai_engine/logic_rules.py

def is_valid_combination(cat1_id: int, cat2_id: int) -> bool:
    """
    בודקת אם השילוב בין שתי הקטגוריות הגיוני למלתחה.
    מונעת שילובים אבסורדיים כמו רק נעליים וכובע, או שתי חולצות.
    """

    # --- הקפידי שהמספרים האלו תואמים ל-IDs של מודל ה-YOLO שלך ---
    TOPS = [0, 1]       # חולצות, סוודרים, עליוניות
    BOTTOMS = [2, 3]    # מכנסיים למיניהם
    SHOES = [4]         # כל סוגי הנעליים
    OUTERWEAR = [5]     # מעילים וז'קטים
    ONE_PIECE = [6]     # פריטי גוף-שלם (כמו סרבלים)
    HATS_ACC = [7, 8]   # כובעים, צעיפים ואביזרים

    # 1. מניעת שילוב של שני פריטים מאותה קבוצה בסיסית
    if (cat1_id in TOPS and cat2_id in TOPS) or \
       (cat1_id in BOTTOMS and cat2_id in BOTTOMS) or \
       (cat1_id in SHOES and cat2_id in SHOES) or \
       (cat1_id in HATS_ACC and cat2_id in HATS_ACC):
        return False

    # 2. מניעת שילוב של פריט "גוף שלם" עם פריט עליון או תחתון
    if (cat1_id in ONE_PIECE and (cat2_id in TOPS or cat2_id in BOTTOMS)) or \
       (cat2_id in ONE_PIECE and (cat1_id in TOPS or cat1_id in BOTTOMS)):
        return False

    # 3. חובת נוכחות של פריט בסיס (מונע לוק שייראה כמו "רק נעליים וכובע")
    BASE_ITEMS = TOPS + BOTTOMS + ONE_PIECE
    if cat1_id not in BASE_ITEMS and cat2_id not in BASE_ITEMS:
        return False

    # אם השילוב עבר את כל הבדיקות - הוא הגיוני!
    return True