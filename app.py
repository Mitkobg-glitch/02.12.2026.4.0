import os
import pandas as pd
import streamlit as st
from google import genai

# ---------------------------------------------------------
# 🔑 ТВОЯТ GEMINI API КЛЮЧ
# Можеш да го поставиш директно в кавичките долу:
# ---------------------------------------------------------
MY_GEMINI_API_KEY = "СЛОЖИ_ТВОЯ_API_КЛЮЧ_ТУК"

st.set_page_config(page_title="Помощник на учители", layout="wide")
st.title("Помощник на учители")

# Инициализация на състоянието (State)
if "lessons" not in st.session_state:
    st.session_state.lessons = []

if "grades" not in st.session_state:
    st.session_state.grades = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {
            "role": "assistant",
            "content": "Здравейте! Аз съм вашият умен помощник. Задайте ми какъвто и да е въпрос — история, факти, задачи, планове за уроци, тестове или анализ на въведените ученици и оценки!",
        }
    ]

tab1, tab2, tab3 = st.tabs(["📚 Уроци", "🎓 Ученици и оценки", "🤖 Чатбот"])

# --- РАЗДЕЛ 1: УРОЦИ ---
with tab1:
    st.header("Въвеждане на уроци")

    with st.form("lesson_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            subject = st.text_input("Предмет", placeholder="Напр. Математика, История, Български език")
            grade_level = st.text_input("Клас", placeholder="Напр. 9.а")
        with col2:
            topic = st.text_input("Тема на урока", placeholder="Напр. Линейни функции / Възраждане")
            lesson_date = st.date_input("Дата")

        notes = st.text_area("Бележки / цели на урока", placeholder="Кратък план, домашна или важни акценти...")
        submitted_lesson = st.form_submit_button("Запази урока")

        if submitted_lesson:
            if subject.strip() and topic.strip():
                st.session_state.lessons.append(
                    {
                        "Дата": str(lesson_date),
                        "Клас": grade_level.strip(),
                        "Предмет": subject.strip(),
                        "Тема": topic.strip(),
                        "Бележки": notes.strip(),
                    }
                )
                st.success("Урокът е добавен успешно!")
            else:
                st.warning("Моля, въведете поне предмет и тема на урока.")

    st.subheader("Списък с въведени уроци")
    if st.session_state.lessons:
        st.dataframe(pd.DataFrame(st.session_state.lessons), use_container_width=True)
    else:
        st.info("Все още няма въведени уроци.")

# --- РАЗДЕЛ 2: УЧЕНИЦИ И ОЦЕНКИ ---
with tab2:
    st.header("Въвеждане на ученици и оценки")

    lesson_options = [
        f"{item['Клас']} | {item['Предмет']} – {item['Тема']}"
        for item in st.session_state.lessons
    ]

    with st.form("grade_form", clear_on_submit=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            student_name = st.text_input("Име на ученика", placeholder="Напр. Иван Петров")
        with col2:
            score = st.number_input("Оценка (2.00 – 6.00)", min_value=2.0, max_value=6.0, value=5.50, step=0.25)
        with col3:
            if lesson_options:
                selected_lesson = st.selectbox("Свързан урок", lesson_options)
            else:
                selected_lesson = st.text_input("Тема / изпитване", placeholder="Напр. Контролна работа №1")

        comment = st.text_input("Коментар към оценката", placeholder="По избор...")
        submitted_grade = st.form_submit_button("Добави оценка")

        if submitted_grade:
            if student_name.strip():
                st.session_state.grades.append(
                    {
                        "Ученик": student_name.strip(),
                        "Урок / Изпитване": selected_lesson,
                        "Оценка": float(score),
                        "Коментар": comment.strip(),
                    }
                )
                st.success("Оценката е записана!")
            else:
                st.warning("Моля, въведете име на ученика.")

    st.subheader("Дневник с оценки")
    if st.session_state.grades:
        grades_df = pd.DataFrame(st.session_state.grades)
        st.dataframe(grades_df, use_container_width=True)

        avg_by_student = (
            grades_df.groupby("Ученик", as_index=False)["Оценка"]
            .mean()
            .round(2)
            .rename(columns={"Оценка": "Среден успех"})
        )
        st.subheader("Среден успех по ученик")
        st.dataframe(avg_by_student, use_container_width=True)
    else:
        st.info("Все още няма въведени оценки.")

# --- РАЗДЕЛ 3: МУЛТИФУНКЦИОНАЛЕН AI ЧАТБОТ ---
with tab3:
    st.header("🤖 Мултифункционален AI Чатбот")

    col_btn, _ = st.columns([1, 4])
    with col_btn:
        if st.button("🗑️ Изчисти чата"):
            st.session_state.chat_history = [
                {"role": "assistant", "content": "Чатьт е изчистен. С какво мога да ви помогна?"}
            ]
            st.rerun()

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    user_prompt = st.chat_input("Попитайте за факти, задачи, тестове, или информация за учениците...")

    if user_prompt:
        st.session_state.chat_history.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.write(user_prompt)

        # 1. Проверява за ключ от Streamlit Secrets, 2. Иначе ползва променливата отгоре
        api_key = os.getenv("GEMINI_API_KEY", MY_GEMINI_API_KEY)

        if not api_key or api_key == "СЛОЖИ_ТВОЯ_API_КЛЮЧ_ТУК":
            reply = (
                "⚠️ **Няма намерен валиден Gemini API ключ!**\n\n"
                "За да работи ботът перфектно и да знае всичко:\n"
                "Заменете `СЛОЖИ_ТВОЯ_API_КЛЮЧ_ТУК` в `app.py` с вашия ключ от Google AI Studio."
            )
        else:
            try:
                # Извличане на текущите въведени уроци и оценки
                lessons_info = st.session_state.lessons if st.session_state.lessons else "Няма въведени уроци."
                grades_info = st.session_state.grades if st.session_state.grades else "Няма въведени оценки."

                system_instruction = (
                    "Ти си мултифункционален, изключително умен AI помощник за учители на български език. "
                    "Знаеш цялата световна история, наука, геометрия, математика, литературни анализи и общи знания. "
                    "Отговаряй абсолютно вярно, точно и с пълна подробност.\n\n"
                    "Освен това имаш достъп до данните от учителското приложение:\n"
                    f"- Въведени уроци: {lessons_info}\n"
                    f"- Въведени оценки: {grades_info}\n"
                    "Ако учителят попита за ученик, среден успех или урок от системата, използвай тези данни."
                )

                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=f"{system_instruction}\n\nВъпрос: {user_prompt}",
                )
                reply = response.text or "Не успях да генерирам отговор."
            except Exception as e:
                reply = f"Грешка при връзката с AI: {e}"

        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.write(reply)
