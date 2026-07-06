import os
import uuid
from PIL import Image
from ultralytics import YOLO

# --- ייבוא הפונקציות שיצרנו בקבצים השונים ---
from ai_engine.image_processing import remove_background, get_dominant_hex_color
from ai_engine.cloud_storage import upload_image_to_storage
from database.db_manager import insert_new_item_to_db, get_user_closet_items

# ייבוא מנוע ההמלצות
from ai_engine.recommendation_engine import generate_style_rules
# ייבוא תורת הצבעים
from ai_engine.color_theory import get_complementary_hex, find_best_color_match_in_closet


def process_new_clothing_item(user_id: str, image_path: str):
    """
    מקבלת מזהה משתמש ונתיב תמונה, מעבדת את הבגד ושומרת אותו לארון של אותו משתמש.
    """
    print(f"--- מתחיל עיבוד לתמונה: {image_path} ---")

    # 1. זיהוי באמצעות YOLO
    print("1. מפעיל זיהוי AI...")
    model = YOLO("models/best.pt")  # טעינת המודל שלך
    img = Image.open(image_path)
    results = model(img)

    # נוודא שהמודל אכן מצא משהו בתמונה
    if len(results[0].boxes) == 0:
        print("שגיאה: לא זוהה שום פריט לבוש בתמונה.")
        return None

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

    # הגדרת כמות הפיקסלים שנוסיף מסביב לבגד
    padding = 20

    # חישוב הקואורדינטות החדשות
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
        return None

    # 4. חילוץ צבע דומיננטי
    print("4. מחלץ צבע דומיננטי (HEX)...")
    hex_color = get_dominant_hex_color(temp_clean_path)

    if not hex_color:
        print("שגיאה בחילוץ הצבע.")
        return None

    # 5. העלאה לענן (Supabase Storage)
    print("5. מעלה תמונה לענן...")
    unique_filename = f"item_{uuid.uuid4().hex[:8]}.png"
    bucket_name = "clothes_images"

    public_url = upload_image_to_storage(temp_clean_path, bucket_name, unique_filename)

    if not public_url:
        print("שגיאה בהעלאת התמונה לענן.")
        return None

    # 6. שמירה במסד הנתונים - עכשיו מקושר למשתמש!
    print("6. שומר נתונים ב-SQL...")
    success = insert_new_item_to_db(user_id=user_id, id_category=yolo_class_id, hex_color=hex_color, image_url=public_url)

    if success:
        print("התהליך הושלם בהצלחה! הפריט נוסף לארון.")

    # 7. ניקיון - מחיקת הקבצים הזמניים
    if os.path.exists(temp_cropped_path):
        os.remove(temp_cropped_path)
    if os.path.exists(temp_clean_path):
        os.remove(temp_clean_path)

    # החזרת הצבע כדי שנוכל להשתמש בו במנוע ההמלצות
    return hex_color


# --- הרצת התוכנית ---
if __name__ == "__main__":

    # ==========================================
    # הגדרות משתמש ותמונה
    # ==========================================

    # ⚠️ חובה: להחליף ב-UUID חוקי ואמיתי מתוך טבלת users שלך ב-Supabase!
    # למשל: "550e8400-e29b-41d4-a716-446655440000"
    current_user_id = "הכניסי-כאן-UUID-חוקי"

    # שם התמונה לבדיקה
    test_image_path = "test_picture.jpg"

    print("\n==========================================")
    print("חלק 1: עיבוד פריט לבוש חדש לארון")
    print("==========================================\n")

    current_item_hex = None
    if os.path.exists(test_image_path):
        # העברנו את current_user_id לפונקציה כדי שהיא תדע למי שייך הבגד!
        current_item_hex = process_new_clothing_item(current_user_id, test_image_path)
    else:
        print(f"לא מצאתי את התמונה: {test_image_path}. אנא ודאי שהיא בתיקייה.")

    print("\n==========================================")
    print("חלק 2: מנוע המלצות וחוקי סטייל (כולל Fallback)")
    print("==========================================\n")

    if current_item_hex:
        # 1. מנסים קודם להפעיל את מנוע הבינה המלאכותית שלנו (Apriori)
        style_recommendations = generate_style_rules(current_user_id)

        # 2. בדיקה: האם אנחנו במצב של "התחלה קרה" (אין מספיק לוקים)?
        if isinstance(style_recommendations, dict) and "error" in style_recommendations:
            print("❄️ מזוהה מצב 'התחלה קרה' (אין מספיק לוקים). מפעיל מנוע גיבוי מבוסס תורת הצבעים...")

            # חישוב הצבע האידיאלי המשלים
            ideal_complementary_hex = get_complementary_hex(current_item_hex)

            if ideal_complementary_hex:
                print(f"🎨 צבע הפריט החדש: {current_item_hex} | הצבע המשלים האידיאלי: {ideal_complementary_hex}")
                print("🔍 סורק את הארון של המשתמש כדי למצוא את ההתאמה הקרובה ביותר...")

                # שולפים את כל הארון של המשתמש ממסד הנתונים
                closet_items = get_user_closet_items(current_user_id)

                # מעבירים הכל למנוע חישוב המרחקים שלנו
                best_match = find_best_color_match_in_closet(ideal_complementary_hex, closet_items)

                if best_match:
                    print("\n✨ מצאנו התאמה בארון שלך! ✨")
                    print(f"- קטגוריה: {best_match.get('id_category')}")
                    print(f"- צבע הפריט בארון: {best_match.get('hex_color')}")
                    print(f"- לינק לתמונה: {best_match.get('image_url')}")
                else:
                    print("לא מצאנו פריטים מתאימים בארון כרגע.")

        else:
            # אם יש מספיק לוקים, ה-AI עובד כרגיל
            print("✨ ההמלצות האישיות שהופקו עבורך מבוססות AI:")
            for rec in style_recommendations:
                print(f"אם נבחרה קטגוריה {rec['if_chosen_category']} -> כדאי להמליץ על קטגוריה {rec['recommended_category']}")