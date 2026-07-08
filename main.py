import os
import uuid
import gc
from PIL import Image
from ultralytics import YOLO

# מונע קריסות של ספריות ה-C++
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

# --- ייבוא הפונקציות מהקבצים השונים ---
from ai_engine.image_processing import remove_background, get_dominant_hex_color
from ai_engine.cloud_storage import upload_image_to_storage
from database.db_manager import insert_new_item_to_db


def process_and_save_item(image_path: str, user_id: str):
    print(f"--- מתחיל עיבוד לתמונה: {image_path} עבור משתמש: {user_id} ---")

    # 1. זיהוי באמצעות YOLO (טעינה מקומית ומחיקה מידית)
    print("1. מפעיל זיהוי AI...")
    model = YOLO("models/best.pt")

    # פתיחה בטוחה של התמונה
    with Image.open(image_path) as img:
        results = model(img)

    if len(results[0].boxes) == 0:
        del model
        gc.collect()
        raise Exception("לא זוהה שום פריט לבוש בתמונה. נסה/י תמונה ברורה יותר.")

    box = results[0].boxes[0]
    yolo_class_id = int(box.cls[0].item())
    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())

    # השמדת המודל כדי לשחרר את ה-Thread
    del model
    gc.collect()

    # 2. חיתוך התמונה המקורית
    print("2. חותך את הפריט מהתמונה...")
    with Image.open(image_path) as original_image:
        img_width, img_height = original_image.size
        padding = 20
        x1_padded = max(0, x1 - padding)
        y1_padded = max(0, y1 - padding)
        x2_padded = min(img_width, x2 + padding)
        y2_padded = min(img_height, y2 + padding)

        # חיתוך התמונה
        cropped_image = original_image.crop((x1_padded, y1_padded, x2_padded, y2_padded))

        # --- התיקון לשגיאת ה-RGBA ---
        # אם התמונה מכילה שקיפות (או צבעי רשת), נמיר אותה לפורמט שנתמך על ידי JPEG
        if cropped_image.mode in ("RGBA", "P"):
            cropped_image = cropped_image.convert("RGB")
        # -----------------------------

        temp_cropped_path = f"temp_cropped_{uuid.uuid4().hex[:8]}.jpg"
        cropped_image.save(temp_cropped_path)

    # 3. ניקוי רקע
    print("3. מסיר רקע...")
    temp_clean_path = f"temp_clean_{uuid.uuid4().hex[:8]}.png"
    removed_bg_path = remove_background(temp_cropped_path, temp_clean_path)

    if not removed_bg_path:
        if os.path.exists(temp_cropped_path): os.remove(temp_cropped_path)
        raise Exception("שגיאה בניקוי הרקע מהתמונה.")

    # 4. חילוץ צבע דומיננטי
    print("4. מחלץ צבע דומיננטי (HEX)...")
    hex_color = get_dominant_hex_color(temp_clean_path)

    if not hex_color:
        if os.path.exists(temp_cropped_path): os.remove(temp_cropped_path)
        if os.path.exists(temp_clean_path): os.remove(temp_clean_path)
        raise Exception("שגיאה בחילוץ צבע הבגד.")

    # 5. העלאה לענן (Supabase Storage)
    print("5. מעלה תמונה לענן...")
    unique_filename = f"item_{uuid.uuid4().hex[:8]}.png"
    bucket_name = "clothes_images"
    public_url = upload_image_to_storage(temp_clean_path, bucket_name, unique_filename)

    if not public_url:
        if os.path.exists(temp_cropped_path): os.remove(temp_cropped_path)
        if os.path.exists(temp_clean_path): os.remove(temp_clean_path)
        raise Exception("שגיאה בהעלאת התמונה לשרת.")

    # 6. שמירה במסד הנתונים
    print("6. שומר נתונים ב-SQL...")
    success = insert_new_item_to_db(user_id=user_id, id_category=yolo_class_id, hex_color=hex_color,
                                    image_url=public_url)

    if success:
        print("התהליך הושלם בהצלחה! הפריט נוסף לארון.")
    else:
        raise Exception("שגיאה בשמירת הפריט במסד הנתונים.")

    # 7. ניקיון סופי
    if os.path.exists(temp_cropped_path): os.remove(temp_cropped_path)
    if os.path.exists(temp_clean_path): os.remove(temp_clean_path)

    return hex_color


if __name__ == "__main__":
    import sys

    try:
        # שליפת הארגומנטים שנשלחו לתהליך החדש (כאשר מריצים דרך Subprocess)
        if len(sys.argv) > 2:
            image_path_arg = sys.argv[1]
            user_id_arg = sys.argv[2]
            process_and_save_item(image_path_arg, user_id_arg)
            print("SUCCESS")
            sys.exit(0)
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)