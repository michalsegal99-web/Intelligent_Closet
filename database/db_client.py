import os
from dotenv import load_dotenv
from supabase import create_client, Client

# טעינת משתני הסביבה מתוך קובץ ה-.env
load_dotenv()

URL: str = os.getenv("SUPABASE_URL")
KEY: str = os.getenv("SUPABASE_KEY")

if not URL or not KEY:
    raise ValueError("Missing Supabase URL or Key in .env file")

# יצירת מופע החיבור למסד הנתונים
supabase: Client = create_client(URL, KEY)