# Intelligent Closet

Intelligent Closet is a smart wardrobe application that helps users organize their clothing, analyze uploaded outfit images with AI, and get personalized outfit and shopping recommendations.

The app combines:
- a Streamlit frontend for the user experience
- a YOLO-based clothing detection pipeline
- background removal and color extraction
- Supabase for authentication, storage, and database operations
- recommendation logic for styling and shopping guidance

## Features

- User sign-up and login with Supabase Auth
- Upload clothing images to the wardrobe
- Detect clothing item type from photos using YOLO
- Remove image backgrounds automatically
- Extract the dominant clothing color in HEX format
- Store items in the user’s personal closet
- Mark items as being in laundry
- Get outfit recommendations based on closet contents
- Receive shopping suggestions for missing item categories/colors

## Tech Stack

- Python
- Streamlit
- Supabase
- Pillow
- NumPy
- scikit-learn
- rembg
- ultralytics (YOLO)
- pandas
- apyori
- python-dotenv

## Repository Structure

```text
Intelligent_Closet/
├── app.py                  # Main Streamlit application
├── main.py                 # AI item-processing pipeline
├── ai_worker.py            # Worker wrapper used to run AI processing
├── .gitignore
├── requirements.txt        # Python dependencies
├── models/
│   └── best.pt            # Local YOLO model for clothing detection
├── ai_engine/
│   ├── cloud_storage.py   # Uploads processed images to Supabase Storage
│   ├── color_theory.py    # Color matching and complementary color logic
│   ├── image_processing.py  # Background removal and dominant color extraction
│   ├── logic_rules.py     # Styling logic helpers
│   ├── recommendation_engine.py
│   └── shopping_advisor.py
├── database/
│   ├── db_client.py
│   └── db_manager.py      # Supabase database operations
└── test files / temp images / sample assets
