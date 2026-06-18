from supabase import create_client, Client
from dotenv import load_dotenv
import os

# 1. טעינת הנתונים מקובץ ה-.env
load_dotenv()

# 2. שליפת הכתובת והמפתח מתוך הסביבה
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

# 3. יצירת החיבור לענן של Supabase
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


def upload_image_to_storage(local_path: str, bucket_name: str, dest_file_name: str) -> str:
    """
    מעלה קובץ מקומי ל-Supabase Storage ומחזיר קישור פומבי ישיר לתמונה.
    """
    try:
        # בדיקה שהקובץ המקומי אכן קיים
        if not os.path.exists(local_path):
            print(f"Error: File not found at {local_path}")
            return None

        # קריאת התמונה מהמחשב בפורמט בינארי
        with open(local_path, 'rb') as f:
            file_bytes = f.read()

        # העלאה ל-Bucket בענן
        supabase.storage.from_(bucket_name).upload(
            file=file_bytes,
            path=dest_file_name,
            file_options={"content-type": "image/png"}
        )

        # משיכת הקישור הפומבי מתוך השרת
        public_url = supabase.storage.from_(bucket_name).get_public_url(dest_file_name)

        print(f"Upload successful! Link: {public_url}")
        return public_url

    except Exception as e:
        print(f"Upload failed: {e}")
        return None


# --- בלוק לבדיקה מהירה של הפונקציה ---
if __name__ == "__main__":
    # נתיב לתמונת PNG שכבר קיימת אצלך במחשב לבדיקה
    test_image = "clean_shirt.png"

    # שם ה-Bucket שיצרנו מקודם ב-Supabase
    my_bucket = "clothes_images"

    # השם שבו נרצה לשמור את התמונה בענן
    cloud_name = "test_item_001.png"

    upload_image_to_storage(test_image, my_bucket, cloud_name)