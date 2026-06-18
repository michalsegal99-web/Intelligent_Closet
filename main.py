import os
import uuid
from PIL import Image
from ultralytics import YOLO

# ייבוא הפונקציות שיצרנו בקבצים השונים
# שימי לב לנתיבים - ודאי שהם תואמים למבנה התיקיות אצלך
from ai_engine.image_processing import remove_background, get_dominant_hex_color
from ai_engine.cloud_storage import upload_image_to_storage
from db_manager import insert_new_item_to_db


def process_new_clothing_item(image_path: str):
    print(f"--- מתחיל עיבוד לתמונה: {image_path} ---")

    # 1. זיהוי באמצעות YOLO
    print("1. מפעיל זיהוי AI...")
    model = YOLO("models/best.pt")  # טעינת המודל שלך
    results = model(image_path)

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

    # 2. חיתוך התמונה המקורית לפי הקואורדינטות
    print("2. חותך את הפריט מהתמונה...")
    original_image = Image.open(image_path)
    cropped_image = original_image.crop((x1, y1, x2, y2))

    # שמירת התמונה החתוכה זמנית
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
    # הערה: ייתכן שתצטרכי להמיר את yolo_class_id ל-ID האמיתי של הקטגוריה בטבלת categories שלך
    success = insert_new_item_to_db(category_id=yolo_class_id, hex_color=hex_color, image_url=public_url)

    if success:
        print("התהליך הושלם בהצלחה! הפריט נוסף לארון.")

    # 7. ניקיון - מחיקת הקבצים הזמניים שנוצרו על המחשב
    if os.path.exists(temp_cropped_path):
        os.remove(temp_cropped_path)
    if os.path.exists(temp_clean_path):
        os.remove(temp_clean_path)


# --- הרצת התוכנית ---
if __name__ == "__main__":
    # שימי תמונה כלשהי של בגד בתיקייה של הפרויקט ושני את השם שלה כאן
    test_image_path = "my_test_shirt.jpg"

    # נוודא שהתמונה אכן קיימת לפני שמריצים
    if os.path.exists(test_image_path):
        process_new_clothing_item(test_image_path)
    else:
        print(f"לא מצאתי את התמונה: {test_image_path}. אנא ודאי שהיא בתיקייה.")