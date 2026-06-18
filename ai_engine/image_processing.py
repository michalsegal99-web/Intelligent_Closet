from rembg import remove
from PIL import Image
import os
import cv2
import numpy as np
from sklearn.cluster import KMeans


def remove_background(input_image_path: str, output_image_path: str):
    """
    הפונקציה מקבלת נתיב לתמונה מקורית, מסירה את הרקע,
    ושומרת את התוצאה עם רקע שקוף.
    """
    try:
        # בדיקה שהקובץ המקורי אכן קיים
        if not os.path.exists(input_image_path):
            raise FileNotFoundError(f"Image not found at {input_image_path}")

        # פתיחת התמונה בעזרת ספריית PIL
        input_image = Image.open(input_image_path)

        # הפעלת הקסם: הסרת הרקע
        output_image = remove(input_image)

        # שמירת התמונה החדשה
        # חובה לשמור כ-PNG כדי לאפשר רקע שקוף (ב-JPG הרקע יהפוך לשחור)
        output_image.save(output_image_path, format="PNG")

        print(f"Success! Background removed and saved to: {output_image_path}")
        return output_image_path

    except Exception as e:
        print(f"Error removing background: {e}")
        return None


def get_dominant_hex_color(image_path: str, k=3):
    """
    הפונקציה קוראת תמונה, מסננת את הרקע השקוף,
    ומוצאת את הצבע הדומיננטי ביותר בפורמט HEX.
    """
    try:
        # 1. קריאת התמונה (כולל ערוץ השקיפות - Alpha)
        image = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
        if image is None:
            print("Error: Could not read the image.")
            return None

        # 2. המרת הצבעים לפורמט הסטנדרטי של RGB
        image = cv2.cvtColor(image, cv2.COLOR_BGRA2RGBA)

        # 3. שיטוח התמונה משריג (Grid) לרשימה ארוכה של פיקסלים
        pixels = image.reshape(-1, 4)

        # 4. סינון פיקסלים שקופים: ניקח רק פיקסלים שהם אטומים (Alpha > 200)
        opaque_pixels = pixels[pixels[:, 3] > 200]

        if len(opaque_pixels) == 0:
            return "#000000"  # צבע גיבוי שחור במקרה שהכל שקוף

        # ניתוק ערוץ השקיפות עכשיו כשאנחנו בטוחים שיש לנו רק פיקסלים של הבגד
        rgb_pixels = opaque_pixels[:, :3]

        # 5. שימוש באלגוריתם K-Means כדי למצוא את K הצבעים המובילים
        kmeans = KMeans(n_clusters=k, n_init=10, random_state=42)
        kmeans.fit(rgb_pixels)

        # 6. מציאת הצבע שהופיע הכי הרבה פעמים בתמונה
        labels = kmeans.labels_
        counts = np.bincount(labels)
        dominant_cluster_index = np.argmax(counts)
        dominant_color = kmeans.cluster_centers_[dominant_cluster_index]

        # 7. המרת צבע ה-RGB (מספרים מ-0 עד 255) למחרוזת HEX
        r, g, b = int(dominant_color[0]), int(dominant_color[1]), int(dominant_color[2])
        hex_color = f"#{r:02x}{g:02x}{b:02x}"

        print(f"Dominant color found: {hex_color}")
        return hex_color

    except Exception as e:
        print(f"Error extracting color: {e}")
        return None

# --- בלוק לבדיקה מהירה של הפונקציה ---
if __name__ == "__main__":
    # נתיב לתמונה של בגד ששמרת במחשב כדי לבדוק (למשל חולצה עם רקע)
    test_input = "test_shirt.jpg"

    # שם הקובץ שיווצר לאחר הניקוי (חובה סיומת png)
    test_output = "clean_shirt.png"

    remove_background(test_input, test_output)