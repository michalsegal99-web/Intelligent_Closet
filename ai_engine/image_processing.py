from rembg import remove, new_session
from PIL import Image
import numpy as np
from sklearn.cluster import KMeans

# החלפנו ל-'isnet-general' שמעולה בהסרת רקע לכל סוגי הפריטים (כולל נעליים ותיקים)
print("טוען מודל הסרת רקע כללי ומתקדם...")
cloth_session = new_session('isnet-general-use')

def remove_background(input_path: str, output_path: str):
    """
    מסירה את הרקע מהתמונה שומרת כ-PNG שקוף.
    """
    try:
        input_img = Image.open(input_path)

        # שימוש במודל isnet-general עם הגדרות מתקדמות לחיתוך רך יותר בקצוות
        output_img = remove(input_img, session=cloth_session)

        output_img.save(output_path, "PNG")
        print(f"Success! Background removed and saved to: {output_path}")

        return output_path

    except Exception as e:
        print(f"Error removing background: {e}")
        return None

def get_dominant_hex_color(image_path: str, k: int = 3):
    """
    מחלצת את הצבע הדומיננטי באמצעות PIL (כדי לעקוף את בעיית העברית של OpenCV)
    """
    try:
        # פתיחה בטוחה עם PIL
        image = Image.open(image_path).convert("RGBA")
        img_data = np.array(image)

        # סינון פיקסלים שקופים (ערוץ האלפא גדול מ-0)
        pixels = img_data[img_data[:, :, 3] > 0]

        # נשאיר רק את ה-RGB לצורך חישוב הצבע
        pixels = pixels[:, :3]

        if len(pixels) == 0:
            print("שגיאה: התמונה שקופה לגמרי לאחר הסרת הרקע, אין צבע לחלץ.")
            return None

        # הפעלת K-Means
        kmeans = KMeans(n_clusters=k, n_init=10)
        kmeans.fit(pixels)

        # מציאת הצבע הכי נפוץ
        counts = np.bincount(kmeans.labels_)
        dominant_color = kmeans.cluster_centers_[np.argmax(counts)]

        # המרה ל-HEX
        hex_color = "#{:02x}{:02x}{:02x}".format(int(dominant_color[0]), int(dominant_color[1]), int(dominant_color[2]))

        print(f"Dominant color found: {hex_color}")
        return hex_color

    except Exception as e:
        print(f"Error extracting color: {e}")
        return None