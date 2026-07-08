import colorsys
import math
from ai_engine.logic_rules import is_valid_combination


def get_complementary_hex(hex_color: str):
    """
    מקבלת קוד HEX של צבע, ומחזירה את קוד ה-HEX של הצבע המשלים לו (180 מעלות בגלגל הצבעים).
    """
    try:
        hex_color = hex_color.lstrip('#')
        r, g, b = tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
        r, g, b = r / 255.0, g / 255.0, b / 255.0
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        complementary_h = (h + 0.5) % 1.0
        comp_r, comp_g, comp_b = colorsys.hsv_to_rgb(complementary_h, s, v)

        comp_hex = "#{:02x}{:02x}{:02x}".format(
            int(comp_r * 255),
            int(comp_g * 255),
            int(comp_b * 255)
        )

        return comp_hex.upper()
    except Exception as e:
        print(f"שגיאה בחישוב הצבע המשלים: {e}")
        return None


def hex_to_rgb(hex_color: str):
    """פונקציית עזר להמרת קוד HEX לערכי מספריים (RGB)"""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))


def calculate_color_distance(hex1: str, hex2: str):
    """
    מחשבת את ה'מרחק' האמיתי בין שני צבעים.
    ככל שהמספר קטן יותר, כך הצבעים דומים יותר!
    """
    try:
        r1, g1, b1 = hex_to_rgb(hex1)
        r2, g2, b2 = hex_to_rgb(hex2)
        distance = math.sqrt((r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2)
        return distance
    except Exception as e:
        print(f"שגיאה בחישוב המרחק: {e}")
        return float('inf')


def find_best_color_match_in_closet(ideal_hex: str, user_closet_items: list, base_item_category: int,
                                    base_item_id: int):
    """
    עוברת על כל הפריטים בארון של המשתמש, ובוחרת את הפריט שהצבע שלו הכי קרוב לצבע האידיאלי שרצינו.
    מסננת מראש פריטים שלא הגיוני לשלב ביחד או שנמצאים בכביסה, ומונעת בחירה של הפריט עצמו.
    """
    if not user_closet_items:
        return None

    best_match_item = None
    min_distance = float('inf')

    for item in user_closet_items:
        # 1. דילוג על הפריט עצמו כדי לא להמליץ עליו פעמיים
        if item.get("id_item") == base_item_id:
            continue

        # 2. סינון פריטים שבכביסה
        if item.get("laundry_state", False):
            continue

        item_category = item.get("id_category")

        # 3. בדיקה לוגית - אם השילוב לא הגיוני, מדלגים לפריט הבא
        if not is_valid_combination(base_item_category, item_category):
            continue

        item_hex = item.get("hex_color")
        if not item_hex:
            continue

        current_distance = calculate_color_distance(ideal_hex, item_hex)

        if current_distance < min_distance:
            min_distance = current_distance
            best_match_item = item

    return best_match_item