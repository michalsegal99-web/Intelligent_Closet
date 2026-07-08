from rembg import remove, new_session
from PIL import Image
import numpy as np
from sklearn.cluster import KMeans
import gc

def remove_background(input_path: str, output_path: str):
    """
    מסירה את הרקע, משתמשת במודל באופן נקודתי ומשמידה אותו מיד לאחר מכן.
    """
    try:
        print("טוען מודל הסרת רקע (תהליכון מקומי)...")
        session = new_session('isnet-general-use')

        # פתיחה בטוחה עם with מוודאת שהקובץ נסגר בסיום
        with Image.open(input_path) as input_img:
            output_img = remove(input_img, session=session)
            output_img.save(output_path, "PNG")

        # מחיקת הסשן והפעלת איסוף זבל כדי למנוע קריסה בתמונה הבאה
        del session
        gc.collect()

        print(f"Success! Background removed and saved to: {output_path}")
        return output_path

    except Exception as e:
        print(f"Error removing background: {e}")
        return None


def get_dominant_hex_color(image_path: str, k: int = 3):
    try:
        with Image.open(image_path) as image:
            image_rgba = image.convert("RGBA")
            img_data = np.array(image_rgba)

        pixels = img_data[img_data[:, :, 3] > 0]
        pixels = pixels[:, :3]

        if len(pixels) == 0:
            return None

        kmeans = KMeans(n_clusters=k, n_init=10)
        kmeans.fit(pixels)

        counts = np.bincount(kmeans.labels_)
        dominant_color = kmeans.cluster_centers_[np.argmax(counts)]

        hex_color = "#{:02x}{:02x}{:02x}".format(int(dominant_color[0]), int(dominant_color[1]), int(dominant_color[2]))
        print(f"Dominant color found: {hex_color}")
        return hex_color

    except Exception as e:
        print(f"Error extracting color: {e}")
        return None