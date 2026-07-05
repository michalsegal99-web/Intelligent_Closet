import os
import uuid
from PIL import Image
from ultralytics import YOLO

# --- ייבוא הפונקציות שיצרנו בקבצים השונים ---
# (שימי לב לוודא שהנתיבים תואמים לשמות התיקיות אצלך בפרויקט)
from ai_engine.image_processing import remove_background, get_dominant_hex_color
from ai_engine.cloud_storage import upload_image_to_storage
from database.db_manager import insert_new_item_to_db

# ייבוא מנוע ההמלצות
from ai_engine.recommendation_engine import generate_style_rules
# ייבוא תורת הצבעים מהקובץ החדש שיצרת! (אם שמת אותו בתיקייה אחרת, עדכני את הנתיב)
from ai_engine.color_theory import get_complementary_hex


def process_new_clothing_item(image_path: str):
    print(f"--- מתחיל עיבוד לתמונה: {image_path} ---")

    # 1. זיהוי באמצעות YOLO
    print("1. מפעיל זיהוי AI...")
    model = YOLO("models/best.pt")  # טעינת המודל שלך
    img = Image.open(image_path)
    results = model(img)

    # נוודא שהמודל אכן מצא משהו בתמונה
    if len(results[0].boxes) == 0:
        print("שגיאה: לא זוהה שום פריט לבוש בתמונה.")
        return

    # ניקח את הזיהוי הראשון והכי בטוח שהמודל מצא
    box = results[0].boxes[0]

    # חילוץ ה-ID של הקטגוריה (לפי המספר ש-YOLO נתן לה באימון)
    yolo_class_id = int(box.cls[0].item())

    # חילוץ הקואורדינטות של הריבוע החוסם (Bounding Box)
    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())

    # 2. חיתוך התמונה המקורית לפי הקואורדינטות (עם הוספת שוליים - Padding)
    print("2. חותך את הפריט מהתמונה (כולל שוליים)...")
    original_image = Image.open(image_path)

    # שליפת גודל התמונה המקורית כדי שלא נחרוג מהגבולות
    img_width, img_height = original_image.size

    # הגדרת כמות הפיקסלים שנוסיף מסביב לבגד (אפשר לשחק עם המספר הזה)
    padding = 20

    # חישוב הקואורדינטות החדשות תוך שימוש ב-max ו-min כדי לא לחרוג מגבולות התמונה
    x1_padded = max(0, x1 - padding)
    y1_padded = max(0, y1 - padding)
    x2_padded = min(img_width, x2 + padding)
    y2_padded = min(img_height, y2 + padding)

    # חיתוך ושמירה של התמונה המרווחת
    cropped_image = original_image.crop((x1_padded, y1_padded, x2_padded, y2_padded))
    temp_cropped_path = "temp_cropped.jpg"
    cropped_image.save(temp_cropped_path)

    # 3. ניקוי רקע
    print("3. מסיר רקע...")
    temp_clean_path = "temp_clean.png"
    removed_bg_path = remove_background(temp_cropped_path, temp_clean_path)

    if not removed_bg_path:
        print("שגיאה בניקוי הרקע.")
        return

    # 4. חילוץ צבע דומיננטי
    print("4. מחלץ צבע דומיננטי (HEX)...")
    hex_color = get_dominant_hex_color(temp_clean_path)

    if not hex_color:
        print("שגיאה בחילוץ הצבע.")
        return

    # 5. העלאה לענן (Supabase Storage)
    print("5. מעלה תמונה לענן...")
    # יצירת שם קובץ ייחודי ורנדומלי כדי שתמונות לא ידרסו אחת את השנייה בענן
    unique_filename = f"item_{uuid.uuid4().hex[:8]}.png"
    bucket_name = "clothes_images"

    public_url = upload_image_to_storage(temp_clean_path, bucket_name, unique_filename)

    if not public_url:
        print("שגיאה בהעלאת התמונה לענן.")
        return

    # 6. שמירה במסד הנתונים
    print("6. שומר נתונים ב-SQL...")
    success = insert_new_item_to_db(id_category=yolo_class_id, hex_color=hex_color, image_url=public_url)

    if success:
        print("התהליך הושלם בהצלחה! הפריט נוסף לארון.")

    # 7. ניקיון - מחיקת הקבצים הזמניים שנוצרו על המחשב
    if os.path.exists(temp_cropped_path):
        os.remove(temp_cropped_path)
    if os.path.exists(temp_clean_path):
        os.remove(temp_clean_path)


# --- הרצת התוכנית ---
if __name__ == "__main__":

    # ==========================================
    # חלק 1: עיבוד פריט לבוש חדש לארון
    # ==========================================
    # שימי פה תמונה ברורה של בגד שהמודל יודע לזהות (רצוי על רקע נקי)
    test_image_path = "test_picture.jpg"

    if os.path.exists(test_image_path):
        process_new_clothing_item(test_image_path)
    else:
        print(f"לא מצאתי את התמונה: {test_image_path}. אנא ודאי שהיא בתיקייה.")

    print("\n-----------------------------------\n")

    # ==========================================
    # חלק 2: מנוע המלצות וחוקי סטייל (כולל Fallback)
    # ==========================================

    # ⚠️ חובה: להחליף ב-UUID חוקי ואמיתי מתוך טבלת users שלך ב-Supabase!
    current_user_id = "הכניסי-כאן-UUID-חוקי"

    # נניח שזה הצבע של הפריט האחרון שהמשתמש העלה (כדי שיהיה לתורת הצבעים על מה לעבוד)
    current_item_hex = "#1A365D"

    # מנסים קודם להפעיל את מנוע הבינה המלאכותית שלנו (Apriori)
    style_recommendations = generate_style_rules(current_user_id)

    # בדיקה: האם אנחנו במצב של "התחלה קרה" (אין מספיק לוקים)?
    if isinstance(style_recommendations, dict) and "error" in style_recommendations:
        print("❄️ מזוהה מצב 'התחלה קרה' (אין מספיק לוקים). מפעיל מנוע גיבוי מבוסס תורת הצבעים...")

        # הפעלת מנוע הגיבוי מהקובץ החדש
        recommended_hex = get_complementary_hex(current_item_hex)

        if recommended_hex:
            print(f"🎨 הפריט הנוכחי הוא בצבע {current_item_hex}")
            print(f"✨ ההמלצה שלנו: חפשי בארון פריט בצבע המשלים {recommended_hex} כדי ליצור הרמוניה מושלמת!")

    else:
        # אם יש מספיק לוקים, ה-AI עובד כרגיל
        print("✨ ההמלצות האישיות שהופקו עבורך מבוססות AI:")
        for rec in style_recommendations:
            print(
                f"אם נבחרה קטגוריה {rec['if_chosen_category']} -> כדאי להמליץ על קטגוריה {rec['recommended_category']} (רמת ביטחון: {rec['match_confidence']}%)")