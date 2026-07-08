# ai_engine/logic_rules.py

def is_valid_combination(cat1_id: int, cat2_id: int) -> bool:
    """
    בודקת אם השילוב בין שתי הקטגוריות חוקי ומונעת שילובים אבסורדיים.
    חשוב: שחקי עם המספרים ברשימות למטה כך שיתאימו ל-IDs ש-YOLO מוציא!
    """

    # --- עדכני את המספרים האלו לפי ה-IDs של מודל ה-YOLO שלך ---
    TOPS = [0, 1]  # מזהים של חולצות, סוודרים, עליוניות
    BOTTOMS = [2, 3]  # מזהים של מכנסיים למיניהם
    SHOES = [4]  # מזהים של כל סוגי הנעליים
    OUTERWEAR = [5]  # מזהים של מעילים וז'קטים
    ONE_PIECE = [6]  # מזהים של פריטי גוף-שלם (כמו סרבלים)

    # 1. מניעת שילוב של שני פריטים מאותה קבוצה בסיסית (למשל שתי חולצות או שני זוגות נעליים)
    if (cat1_id in TOPS and cat2_id in TOPS) or \
            (cat1_id in BOTTOMS and cat2_id in BOTTOMS) or \
            (cat1_id in SHOES and cat2_id in SHOES):
        return False

    # 2. מניעת שילוב של פריט "גוף שלם" עם פריט עליון או תחתון
    if cat1_id in ONE_PIECE and (cat2_id in TOPS or cat2_id in BOTTOMS):
        return False
    if cat2_id in ONE_PIECE and (cat1_id in TOPS or cat1_id in BOTTOMS):
        return False

    # אם השילוב עבר את כל הבדיקות - הוא הגיוני!
    return True