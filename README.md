# Intelligent Closet

A smart wardrobe app. Upload a photo of a clothing item, and the app detects what it is, removes the background, extracts its main color and saves it to your personal closet. It then uses your closet to suggest outfits and the next item worth buying.

**Python · Streamlit · YOLOv8 · Supabase · scikit-learn**

> The user interface is in Hebrew.

## Features

- **Personal accounts:** sign-up and login with Supabase Auth
- **Automatic item analysis:** clothing detection, background removal and color extraction from a single photo
- **Digital closet:** a gallery of all your items, with a toggle for items that are in the laundry
- **Outfit recommendations:** learned from the looks you saved
- **Shopping advisor:** suggests the category and color that would match the most items you already own

## How it works

### Adding an item

```mermaid
flowchart LR
    A[Photo upload] --> B[YOLOv8<br/>detect and crop]
    B --> C[rembg<br/>remove background]
    C --> D[K-Means<br/>dominant color]
    D --> E[(Supabase<br/>image and data)]
```

The analysis runs in a separate process (`ai_worker.py`), so the AI models are isolated from the Streamlit app and their memory is released after each image.

### Recommending an outfit

1. **Association rules (Apriori):** finds clothing categories that often appear together in the user's saved looks, then builds outfits from available items.
2. **Color theory fallback:** when there are not enough saved looks to learn from, the app takes the last item added and looks for the closest match to its complementary color.
3. **Styling rules:** both methods filter out combinations that don't make sense, such as two pairs of shoes.

## Tech stack

| Area | Technology |
|------|------------|
| Interface | Streamlit |
| Object detection | YOLOv8 (Ultralytics), custom weights in `models/best.pt` |
| Background removal | rembg (`isnet-general-use`) |
| Color extraction | scikit-learn (K-Means), NumPy, Pillow |
| Recommendations | apyori (Apriori) |
| Auth, database, storage | Supabase |

## Getting started

### 1. Install

```bash
git clone https://github.com/michalsegal99-web/Intelligent_Closet.git
cd Intelligent_Closet
python -m venv .venv
```

Activate the environment with `.venv\Scripts\activate` on Windows, or `source .venv/bin/activate` on macOS and Linux. Then run:

```bash
pip install -r requirements.txt
```

### 2. Set up Supabase

Create a Supabase project with a public storage bucket named `clothes_images` and these tables:

| Table | Columns used by the app |
|-------|-------------------------|
| `users` | `id`, `name` |
| `items` | `id_item`, `id_user`, `id_category`, `hex_color`, `image_url`, `laundry_state` |
| `looks` | `id_look`, `id_user` |
| `look_items` | `id_look`, `id_item` |

`look_items` needs foreign keys to `looks` and `items`, because the app reads them in one joined query.

### 3. Configure

Create a `.env` file in the project root. Never commit it.

```env
SUPABASE_URL=your-project-url
SUPABASE_KEY=your-api-key
```

### 4. Run

```bash
streamlit run app.py
```

The background removal model is downloaded the first time an item is processed, so the first upload takes longer.

## Project structure

```text
├── app.py                        # Streamlit interface
├── ai_worker.py                  # Runs the analysis in a separate process
├── main.py                       # Item analysis pipeline
├── ai_engine/
│   ├── image_processing.py       # Background removal and color extraction
│   ├── recommendation_engine.py  # Apriori-based outfit recommendations
│   ├── color_theory.py           # Complementary colors and color distance
│   ├── logic_rules.py            # Which categories can be combined
│   ├── shopping_advisor.py       # Next purchase suggestion
│   └── cloud_storage.py          # Image upload to Supabase Storage
├── database/                     # Supabase client and queries
└── models/best.pt                # YOLOv8 weights
```

## Author

**Michal Segal** · [GitHub](https://github.com/michalsegal99-web) · [LinkedIn](https://www.linkedin.com/in/michal-segal-869a383aa/)
