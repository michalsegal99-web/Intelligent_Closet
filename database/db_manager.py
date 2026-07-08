import os
from supabase import create_client, Client
from dotenv import load_dotenv

# טעינת משתני הסביבה מקובץ ה-.env
load_dotenv()

# שליפת נתוני ההתחברות
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

# יצירת אובייקט החיבור למסד הנתונים
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


def insert_new_item_to_db(user_id: str, id_category: int, hex_color: str, image_url: str):
    """
    מקבלת את נתוני הפריט ושומרת אותם כרשומה חדשה בטבלת items תוך שיוך למשתמש ספציפי.
    """
    try:
        # --- מוודאים שהמשתמש קיים בטבלת users לפני הכל (עם שם ברירת מחדל כדי למנוע שגיאת NOT NULL) ---
        try:
            supabase.table("users").upsert({"id": user_id, "name": "User"}).execute()
        except Exception as e:
            print(f"User upsert note: {e}")
        # -----------------------------------------------------------------------------------------

        # יצירת המילון שיישלח לטבלה.
        new_item_data = {
            "id_user": user_id,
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


def get_user_closet_items(user_id: str):
    """
    שולפת את כל הפריטים שיש למשתמש בארון מתוך מסד הנתונים לפי מזהה המשתמש (id_user)
    """
    try:
        response = supabase.table("items").select("id_item, id_category, hex_color, image_url").eq("id_user", user_id).execute()
        return response.data
    except Exception as e:
        print(f"שגיאה בשליפת ארון המשתמש: {e}")
        return []


def save_look_to_db(user_id: str, item_ids_list: list):
    """
    שומרת לוק חדש בבסיס הנתונים ומחזירה תמיד (הצלחה, הודעה).
    """
    try:
        if not item_ids_list:
            return False, "לא נבחרו פריטים לשמירה."

        # --- מוודאים שהמשתמש קיים בטבלת users לפני הכל (עם שם ברירת מחדל כדי למנוע שגיאת NOT NULL) ---
        try:
            supabase.table("users").upsert({"id": user_id, "name": "User"}).execute()
        except Exception as e:
            print(f"User upsert note: {e}")
        # -----------------------------------------------------------------------------------------

        # 1. יצירת לוק חדש בטבלת 'looks'
        look_data = {"id_user": user_id}
        look_response = supabase.table("looks").insert(look_data).execute()

        if not look_response.data:
            return False, "לא התקבלו נתונים מ-Supabase."

        new_look_id = look_response.data[0]['id_look']

        # 2. קישור הפריטים ללוק בטבלת 'look_items'
        look_items_data = [
            {"id_look": new_look_id, "id_item": item_id}
            for item_id in item_ids_list
        ]

        supabase.table("look_items").insert(look_items_data).execute()

        # החזרה כפולה - זה מה שהאפליקציה מחפשת!
        return True, "הלוק נשמר בהצלחה!"

    except Exception as e:
        # החזרה כפולה גם במקרה של שגיאה
        return False, f"שגיאה בשמירה: {str(e)}"


def update_laundry_status(item_id: int, new_state: bool):
    """
    מעדכן את מצב הכביסה של פריט ספציפי במסד הנתונים.
    """
    try:
        response = supabase.table("items").update(
            {"laundry_state": new_state}
        ).eq("id_item", item_id).execute()

        return True
    except Exception as e:
        print(f"שגיאה בעדכון מצב כביסה: {e}")
        return False