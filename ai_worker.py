import sys
import os

# מונע קריסות של ספריות ה-C++
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

# נייבא את הפונקציה שלך מהקובץ הראשי
from main import process_and_save_item

if __name__ == "__main__":
    try:
        # שליפת הארגומנטים שנשלחו לתהליך החדש
        image_path = sys.argv[1]
        user_id = sys.argv[2]

        # הרצת העיבוד
        process_and_save_item(image_path, user_id)

        # סיום מוצלח
        print("SUCCESS")
        sys.exit(0)

    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)