import streamlit as st
import os
import subprocess
import sys

# מונע קריסות של ספריות ה-C++ בסביבת חלונות
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

# ייבוא החיבור למסד הנתונים
from database.db_manager import supabase


# פונקציית העדכון של הכביסה (Callback) שפועלת ברקע
def toggle_laundry_callback(item_id, widget_key):
    from database.db_manager import update_laundry_status
    new_status = st.session_state[widget_key]
    success = update_laundry_status(item_id, new_status)
    if success:
        st.toast("✅ מצב הכביסה עודכן בהצלחה!")
    else:
        st.toast("❌ שגיאה: לא הצלחנו לעדכן את מסד הנתונים.")


# הגדרות עמוד בסיסיות
st.set_page_config(page_title="הארון החכם", page_icon="🪄", layout="wide")

# אתחול הזיכרון של האתר (Session State)
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "user_email" not in st.session_state:
    st.session_state.user_email = None
if "show_recommendation" not in st.session_state:
    st.session_state.show_recommendation = False

st.title("ברוכים הבאים לארון החכם 🪄")

# תצוגת סטטוס החיבור בתפריט הצד
st.sidebar.title("ניווט ומערכת")
if st.session_state.user_id:
    st.sidebar.success(f"🔓 מחובר כ: {st.session_state.user_email}")
    if st.sidebar.button("התנתק מהמערכת"):
        st.session_state.user_id = None
        st.session_state.user_email = None
        st.session_state.show_recommendation = False
        st.rerun()
else:
    st.sidebar.warning("🔒 משתמש אורח - אנא התחבר/י")

# תפריט הניווט הראשי - עכשיו כולל את הסטייליסט לקניות!
menu = ["התחברות והרשמה", "הארון שלי", "הוספת פריט לארון", "קבלת המלצה ללוק", "הסטייליסט לקניות 🛒"]
choice = st.sidebar.radio("לאן תרצה/י לעבור?", menu)

# --- עמוד התחברות והרשמה ---
if choice == "התחברות והרשמה":
    st.subheader("ניהול משתמשים")
    tab1, tab2 = st.tabs(["התחברות למערכת", "יצירת משתמש חדש (הרשמה)"])

    with tab1:
        st.markdown("### התחברות")
        login_email = st.text_input("כתובת אימייל", key="login_email").strip()
        login_password = st.text_input("סיסמה", type="password", key="login_password")

        if st.button("התחבר", key="btn_login"):
            if login_email and login_password:
                try:
                    response = supabase.auth.sign_in_with_password({
                        "email": login_email,
                        "password": login_password
                    })
                    st.session_state.user_id = response.user.id
                    st.session_state.user_email = response.user.email
                    st.success("התחברת בהצלחה! ברוך הבא 🎉")
                    st.rerun()
                except Exception as e:
                    st.error(f"שגיאת התחברות: {e}")
            else:
                st.warning("אנא מלא/י את כל השדות")

    with tab2:
        st.markdown("### הרשמה")
        signup_email = st.text_input("כתובת אימייל חדשה", key="signup_email").strip()
        signup_password = st.text_input("סיסמה (מינימום 6 תווים)", type="password", key="signup_password")

        if st.button("צור חשבון והתחבר", key="btn_signup"):
            if signup_email and signup_password:
                try:
                    response = supabase.auth.sign_up({
                        "email": signup_email,
                        "password": signup_password
                    })
                    if response.user:
                        st.session_state.user_id = response.user.id
                        st.session_state.user_email = response.user.email
                        st.success("החשבון נוצר בהצלחה והתחברת אוטומטית! 🚀")
                        st.rerun()
                except Exception as e:
                    st.error(f"שגיאת הרשמה: {e}")
            else:
                st.warning("אנא מלא/י את כל השדות")

# --- עמוד הארון שלי (כל הפריטים) ---
elif choice == "הארון שלי":
    st.subheader("כל הבגדים שלי 👕👖")
    st.session_state.show_recommendation = False

    if not st.session_state.user_id:
        st.error("⚠️ גישה חסומה! עמוד זה מיועד למשתמשים רשומים בלבד. אנא התחבר/י.")
    else:
        with st.spinner("פותח את הארון... 🚪"):
            try:
                response = supabase.table("items").select("*").eq("id_user", st.session_state.user_id).execute()
                items = response.data

                if not items:
                    st.info("הארון ריק כרגע. אפשר לעבור לעמוד 'הוספת פריט לארון' כדי להתחיל!")
                else:
                    st.write(f"מצאנו **{len(items)}** פריטים בארון:")
                    st.divider()

                    cols_per_row = 4
                    for i in range(0, len(items), cols_per_row):
                        cols = st.columns(cols_per_row)
                        for j, col in enumerate(cols):
                            if i + j < len(items):
                                item = items[i + j]
                                with col:
                                    if item.get("image_url"):
                                        st.image(item["image_url"], use_container_width=True)
                                    else:
                                        st.write("אין תמונה לפריט זה")

                                    st.caption(f"קטגוריה: {item.get('id_category', 'לא ידוע')}")
                                    if item.get('hex_color'):
                                        st.caption(f"צבע עיקרי: {item.get('hex_color')}")

                                    current_laundry_status = item.get("laundry_state", False)
                                    widget_key = f"laundry_{item['id_item']}"

                                    st.toggle(
                                        "בכביסה 🧺",
                                        value=current_laundry_status,
                                        key=widget_key,
                                        on_change=toggle_laundry_callback,
                                        args=(item["id_item"], widget_key)
                                    )
                        st.write("")
            except Exception as e:
                st.error(f"אירעה שגיאה בשליפת הפריטים: {e}")

# --- עמוד הוספת פריט (מוגן) ---
elif choice == "הוספת פריט לארון":
    st.subheader("הוספת פריט חדש לארון")
    st.session_state.show_recommendation = False

    if not st.session_state.user_id:
        st.error("⚠️ גישה חסומה! עמוד זה מיועד למשתמשים רשומים בלבד. אנא התחבר/י.")
    else:
        st.write(f"היי {st.session_state.user_email}, המערכת מוכנה להעלות פריט לארון האישי.")

        uploaded_file = st.file_uploader("העלאת תמונה של הפריט", type=['jpg', 'png', 'jpeg'])
        if uploaded_file is not None:
            st.image(uploaded_file, width=300, caption="התמונה שהועלתה")
            if st.button("עיבוד התמונה ושמירה בארון"):
                with st.spinner('הבינה המלאכותית מנתחת את הפריט, מנקה רקע ומחלצת צבעים... 🪄'):
                    temp_image_path = f"temp_{uploaded_file.name}"
                    with open(temp_image_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    try:
                        process_result = subprocess.run(
                            [sys.executable, "ai_worker.py", temp_image_path, st.session_state.user_id],
                            capture_output=True, text=True, encoding="utf-8"
                        )
                        if process_result.returncode == 0:
                            st.success("הפריט נותח ונשמר בארון בהצלחה! 👕✨")
                        else:
                            st.error(f"אופס, משהו השתבש בעיבוד:\n{process_result.stderr or process_result.stdout}")
                    except Exception as e:
                        st.error(f"שגיאה בהרצת העיבוד: {e}")
                    finally:
                        if os.path.exists(temp_image_path):
                            os.remove(temp_image_path)

# --- עמוד המלצות ללוק ---
elif choice == "קבלת המלצה ללוק":
    st.subheader("המלצות ללוקים אישיות 👕💡")

    if not st.session_state.user_id:
        st.error("⚠️ יש להתחבר כדי לקבל המלצות.")
    else:
        st.write("מנוע הבינה המלאכותית שלנו סורק את היסטוריית הלוקים כדי ללמוד את הטעם האישי ולהציע שילובים מנצחים!")

        if st.button("ייצור המלצות סטייל", type="primary"):
            st.session_state.show_recommendation = True

        if st.session_state.get("show_recommendation", False):
            from ai_engine.recommendation_engine import generate_proposed_looks
            from ai_engine.color_theory import get_complementary_hex, find_best_color_match_in_closet
            from database.db_manager import get_user_closet_items, save_look_to_db

            with st.spinner("האלגוריתם מנתח את הארון ומייצר לוקים... 🧠"):
                looks_results = generate_proposed_looks(st.session_state.user_id)

                if isinstance(looks_results, dict) and "error" in looks_results:
                    st.warning("❄️ ה-AI עדיין לומד את הסטייל. בינתיים, מופעל מנוע גיבוי מבוסס תורת הצבעים...")
                    closet_items = get_user_closet_items(st.session_state.user_id)

                    if not closet_items:
                        st.info("הארון ריק לגמרי! קודם יש להוסיף כמה פריטים בעמוד 'הוספת פריט'.")
                    elif len(closet_items) < 2:
                        st.info("יש רק פריט אחד בארון. כדאי להוסיף עוד משהו כדי שנוכל לייצר התאמה!")
                    else:
                        latest_item = closet_items[-1]
                        item_color = latest_item.get('hex_color')
                        item_category = latest_item.get('id_category')
                        item_id = latest_item.get('id_item')

                        st.write("🎨 מנסים למצוא התאמה לפריט האחרון שהוסף לארון...")
                        ideal_hex = get_complementary_hex(item_color)
                        best_match = find_best_color_match_in_closet(ideal_hex, closet_items, item_category, item_id)

                        if best_match:
                            st.success("✨ נמצאה התאמה בארון לפי גלגל הצבעים וההיגיון!")
                            col1, col2 = st.columns(2)
                            with col1:
                                st.markdown("### הפריט האחרון שהועלה:")
                                if latest_item.get('image_url'):
                                    st.image(latest_item.get('image_url'), width=150)
                            with col2:
                                st.markdown("### 🎯 הפריט המשלים המומלץ:")
                                if best_match.get('image_url'):
                                    st.image(best_match.get('image_url'), width=150)

                            if st.button("שמירת הלוק בארון!"):
                                success, message = save_look_to_db(st.session_state.user_id,
                                                                   [item_id, best_match.get('id_item')])
                                if success:
                                    st.success(message)
                                    st.session_state.show_recommendation = False
                                else:
                                    st.error(f"הייתה בעיה בשמירת הלוק: {message}")
                        else:
                            st.info("לא מצאנו כרגע בארון פריט מתאים שמשלים אותו בדיוק. כדאי לגוון את הפריטים בארון!")

                elif isinstance(looks_results, list) and len(looks_results) > 0:
                    st.balloons()
                    st.success(f"✨ הורכבו במיוחד {len(looks_results)} לוקים מנצחים!")

                    for idx, look in enumerate(looks_results):
                        st.markdown(f"### לוק מוצע #{idx + 1}")
                        cols = st.columns(len(look["items"]))
                        for i, item in enumerate(look["items"]):
                            with cols[i]:
                                if item.get("image_url"):
                                    st.image(item["image_url"], use_container_width=True)
                                else:
                                    st.write(f"פריט מקטגוריה {item.get('id_category')}")

                        col1, col2 = st.columns([1, 4])
                        with col1:
                            if st.button("שמירת לוק", key=f"save_{idx}"):
                                item_ids = [item["id_item"] for item in look["items"]]
                                success, msg = save_look_to_db(st.session_state.user_id, item_ids)
                                if success:
                                    st.success("הלוק נשמר!")
                                else:
                                    st.error(msg)
                        st.divider()
                else:
                    st.info("אירעה שגיאה לא צפויה בשליפת הלוקים.")

# --- עמוד הסטייליסט לקניות (הפיצ'ר החדש!) ---
elif choice == "הסטייליסט לקניות 🛒":
    st.subheader("מה הפריט שהכי חסר לי בארון? 🛍️")

    if not st.session_state.user_id:
        st.error("⚠️ יש להתחבר כדי לקבל המלצות קנייה.")
    else:
        st.write(
            "מנוע הבינה המלאכותית יסרוק עכשיו את כל הבגדים שלך, ויחשב איזה פריט חדש יאפשר לך להרכיב הכי הרבה לוקים חדשים ומהממים!")

        if st.button("סרוק את הארון שלי 🔍", type="primary"):
            from ai_engine.shopping_advisor import recommend_next_purchase

            with st.spinner("מחשב אינסוף שילובים אפשריים... 🧠"):
                recommendation = recommend_next_purchase(st.session_state.user_id)

                if "error" in recommendation:
                    st.info(recommendation["error"])
                else:
                    st.balloons()
                    st.success("🎉 מצאנו את הפריט המושלם עבורך!")

                    st.markdown(f"### כדאי לך לקנות: **{recommendation['recommended_category_name']}**")

                    hex_color = recommendation['recommended_hex']
                    st.markdown(f"בצבע הזה: **{hex_color}**")
                    st.markdown(
                        f"""
                        <div style="background-color: {hex_color}; width: 100px; height: 100px; border-radius: 15px; border: 2px solid #ddd; box-shadow: 2px 2px 5px rgba(0,0,0,0.1);"></div>
                        <br>
                        """,
                        unsafe_allow_html=True
                    )

                    st.write(
                        f"💡 **למה?** כי הפריט הזה לבדו ישלים לך **{recommendation['matches_count']}** פריטים שכבר קיימים אצלך בארון!")

                    st.markdown("#### הפריטים שתוכל/י לשלב איתו מיד:")
                    matched_items = recommendation.get("matched_items", [])

                    if matched_items:
                        cols = st.columns(min(len(matched_items), 4))
                        for i, item in enumerate(matched_items[:4]):
                            with cols[i]:
                                if item.get("image_url"):
                                    st.image(item["image_url"], use_container_width=True)