import colorsys
import math


def get_complementary_hex(hex_color: str):
    """
    מקבלת קוד HEX של צבע, ומחזירה את קוד ה-HEX של הצבע המשלים לו (180 מעלות בגלגל הצבעים).
    """
    try:
        # ניקוי הסולמית אם קיימת
        hex_color = hex_color.lstrip('#')

        # המרה מ-HEX ל-RGB (ערכים בין 0 ל-255)
        r, g, b = tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))

        # המרה לטווח של 0.0 עד 1.0 עבור ספריית colorsys
        r, g, b = r / 255.0, g / 255.0, b / 255.0

        # המרה למרחב HSV (Hue, Saturation, Value)
        h, s, v = colorsys.rgb_to_hsv(r, g, b)

        # מציאת הצבע המשלים (הזזה של 180 מעלות על גלגל הצבעים שווה להוספת חצי)
        complementary_h = (h + 0.5) % 1.0

        # המרה חזרה ל-RGB
        comp_r, comp_g, comp_b = colorsys.hsv_to_rgb(complementary_h, s, v)

        # המרה חזרה לפורמט HEX המוכר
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

        # נוסחת המרחק האוקלידי במרחב תלת ממדי
        distance = math.sqrt((r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2)
        return distance
    except Exception as e:
        print(f"שגיאה בחישוב המרחק: {e}")
        return float('inf')  # במקרה של שגיאה נחזיר מרחק אינסופי כדי שהפריט לא ייבחר


def find_best_color_match_in_closet(ideal_hex: str, user_closet_items: list):
    """
    עוברת על כל הפריטים בארון של המשתמש,
    ובוחרת את הפריט שהצבע שלו הכי קרוב לצבע האידיאלי שרצינו.
    """
    if not user_closet_items:
        return None

    best_match_item = None
    min_distance = float('inf')  # מתחילים ממרחק מקסימלי

    for item in user_closet_items:
        item_hex = item.get("hex_color")
        if not item_hex:
            continue

        # מודדים את המרחק בין הצבע שיש לפריט, לבין הצבע האידיאלי שחיפשנו
        current_distance = calculate_color_distance(ideal_hex, item_hex)

        # אם מצאנו פריט קרוב יותר ממה שהיה לנו עד עכשיו, נשמור אותו!
        if current_distance < min_distance:
            min_distance = current_distance
            best_match_item = item

    return best_match_item