import streamlit as st
import os
import subprocess
import sys

# מונע קריסות של ספריות ה-C++ בסביבת חלונות
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

# ייבוא החיבור למסד הנתונים
from database.db_manager import supabase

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

# תפריט הניווט הראשי
menu = ["התחברות והרשמה", "הוספת פריט לארון", "קבלת המלצה ללוק"]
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

# --- עמוד הוספת פריט (מוגן) ---
elif choice == "הוספת פריט לארון":
    st.subheader("הוספת פריט חדש לארון")

    # איפוס מצב המלצות כשעוברים מסך, כדי שזה יהיה נקי בפעם הבאה
    st.session_state.show_recommendation = False

    if not st.session_state.user_id:
        st.error("⚠️ גישה חסומה! עמוד זה מיועד למשתמשים רשומים בלבד. אנא עבור/י ללשונית התחברות.")
    else:
        st.write(f"היי {st.session_state.user_email}, המערכת מוכנה להעלות פריט לארון האישי שלך.")

        uploaded_file = st.file_uploader("העלה/י תמונה של הפריט", type=['jpg', 'png', 'jpeg'])

        if uploaded_file is not None:
            st.image(uploaded_file, width=300, caption="התמונה שהועלתה")

            if st.button("עבד תמונה ושמור בארון שלי"):

                with st.spinner('הבינה המלאכותית מנתחת את הפריט, מנקה רקע ומחלצת צבעים... 🪄'):
                    temp_image_path = f"temp_{uploaded_file.name}"
                    with open(temp_image_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    try:
                        # הרצת ה-AI בתהליך (Process) מבודד לחלוטין למניעת קריסות שרת
                        process_result = subprocess.run(
                            [sys.executable, "ai_worker.py", temp_image_path, st.session_state.user_id],
                            capture_output=True,
                            text=True,
                            encoding="utf-8"
                        )

                        if process_result.returncode == 0:
                            st.success("הפריט נותח ונשמר בארון שלך בהצלחה! 👕✨")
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
        st.write(
            "מנוע הבינה המלאכותית שלנו סורק את היסטוריית הלוקים שלך כדי ללמוד את הטעם האישי שלך ולהציע שילובים מנצחים!")

        # 1. שומרים בזיכרון שלחצו על הכפתור כדי שלא ייעלם
        if st.button("ייצר לי המלצות סטייל", type="primary"):
            st.session_state.show_recommendation = True

        # 2. בודקים את הזיכרון במקום לחכות ללחיצה
        if st.session_state.get("show_recommendation", False):

            from ai_engine.recommendation_engine import generate_style_rules
            from ai_engine.color_theory import get_complementary_hex, find_best_color_match_in_closet
            from database.db_manager import get_user_closet_items, save_look_to_db

            with st.spinner("האלגוריתם מנתח את הארון שלך... 🧠"):
                recommendations = generate_style_rules(st.session_state.user_id)

                # מצב "התחלה קרה" - גיבוי לתורת הצבעים
                if isinstance(recommendations, dict) and "error" in recommendations:
                    st.warning("❄️ ה-AI עדיין לומד את הסטייל שלך. בינתיים, מפעיל מנוע גיבוי מבוסס תורת הצבעים...")

                    closet_items = get_user_closet_items(st.session_state.user_id)

                    if not closet_items:
                        st.info("הארון שלך ריק לגמרי! קודם תוסיף/י כמה פריטים בעמוד 'הוספת פריט'.")
                    elif len(closet_items) < 2:
                        st.info("יש לך רק פריט אחד בארון. תוסיף/י עוד משהו כדי שנוכל לייצר התאמה!")
                    else:
                        latest_item = closet_items[-1]
                        item_color = latest_item.get('hex_color')
                        item_category = latest_item.get('id_category')
                        item_id = latest_item.get('id_item')

                        st.write("🎨 מנסים למצוא התאמה לפריט האחרון שהוספת לארון...")

                        ideal_hex = get_complementary_hex(item_color)

                        # מעבירים גם קטגוריה וגם מזהה פריט כדי למנוע כפילויות לוגיות
                        best_match = find_best_color_match_in_closet(ideal_hex, closet_items, item_category, item_id)

                        if best_match:
                            st.success("✨ מצאנו התאמה בארון שלך לפי גלגל הצבעים וההיגיון!")

                            col1, col2 = st.columns(2)
                            with col1:
                                st.markdown("### הפריט האחרון שהעלית:")
                                st.markdown(f"**צבע דומיננטי:** `{item_color}`")
                                if latest_item.get('image_url'):
                                    st.image(latest_item.get('image_url'), width=150)

                            with col2:
                                st.markdown("### 🎯 הפריט המשלים המומלץ:")
                                st.markdown(f"**צבע דומיננטי:** `{best_match.get('hex_color')}`")
                                if best_match.get('image_url'):
                                    st.image(best_match.get('image_url'), width=150)

                            # כפתור השמירה שיעבוד בזכות מנגנון הזיכרון
                            if st.button("שמור את הלוק הזה בארון שלי!"):
                                success, message = save_look_to_db(
                                    st.session_state.user_id,
                                    [item_id, best_match.get('id_item')]
                                )
                                if success:
                                    st.success(message)
                                    # אנחנו מאפסים את הזיכרון כדי שהתהליך יסתיים והעמוד יחזור לקדמותו
                                    st.session_state.show_recommendation = False
                                else:
                                    st.error(f"הייתה בעיה בשמירת הלוק: {message}")
                        else:
                            st.info("לא מצאנו כרגע בארון פריט מתאים שמשלים אותו בדיוק. נסה/י לגוון את הפריטים בארון!")

                elif not recommendations:
                    st.info("עדיין אין מספיק חוקיות ברורה בלוקים שלך כדי לייצר המלצות בוודאות גבוהה.")

                else:
                    st.balloons()
                    st.success(f"✨ מצאנו {len(recommendations)} חוקי סטייל שמאפיינים אותך!")

                    for idx, rec in enumerate(recommendations):
                        st.markdown(f"### 🎯 המלצה #{idx + 1}")
                        st.markdown(
                            f"אם בחרת ללבוש פריט מקטגוריה **{rec['if_chosen_category']}**,<br>"
                            f"אנחנו ממליצים לשלב איתו פריט מקטגוריה **{rec['recommended_category']}**.",
                            unsafe_allow_html=True
                        )
                        st.caption(f"רמת דיוק וביטחון של האלגוריתם: {rec['match_confidence']}%")
                        st.divider()