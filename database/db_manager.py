import os
from supabase import create_client, Client
from dotenv import load_dotenv

# טעינת משתני הסביבה מקובץ ה-.env (היכן שנמצאים ה-URL וה-KEY)
load_dotenv()

# שליפת נתוני ההתחברות
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

# יצירת אובייקט החיבור למסד הנתונים
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


def insert_new_item_to_db(id_category: int, hex_color: str, image_url: str):
    """
    מקבלת את נתוני הפריט ושומרת אותם כרשומה חדשה בטבלת items.
    """
    try:
        # יצירת המילון שיישלח לטבלה.
        # (השמות כאן חייבים להיות זהים בדיוק לשמות העמודות שיצרת ב-Supabase)
        new_item_data = {
            "id_category": id_category,
            "hex_color": hex_color,
            "image_url": image_url
        }

        # ביצוע הפקודה (כמו INSERT ב-SQL)
        response = supabase.table("items").insert(new_item_data).execute()

        print("Success! Item officially added to the database.")
        return response.data

    except Exception as e:
        print(f"Database insert failed: {e}")
        return None