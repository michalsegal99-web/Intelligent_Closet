import colorsys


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