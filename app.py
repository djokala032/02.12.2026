
import streamlit as st
import sqlite3
from transformers import pipeline

st.set_page_config(
    page_title="School AI Platform",
    page_icon="🎓",
    layout="wide"
)

# DATABASE
conn = sqlite3.connect("school.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    class_name TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS lessons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    subject TEXT,
    description TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS grades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    subject TEXT,
    grade REAL
)
""")

conn.commit()

# AI MODEL
@st.cache_resource
def load_model():
    return pipeline(
        "text-generation",
        model="Qwen/Qwen2.5-0.5B-Instruct"
    )

# SIDEBAR
st.sidebar.title("🎓 School Platform")

page = st.sidebar.radio(
    "Навигация",
    [
        "🏠 Начало",
        "🤖 AI Chatbot",
        "📚 Уроци",
        "👨‍🎓 Ученици",
        "📝 Оценки",
        "📊 Статистика"
    ]
)

# HOME
if page == "🏠 Начало":
    st.title("🎓 Училищна платформа")
    st.subheader("Добре дошли!")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Ученици",
        cursor.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    )

    c2.metric(
        "Уроци",
        cursor.execute("SELECT COUNT(*) FROM lessons").fetchone()[0]
    )

    c3.metric(
        "Оценки",
        cursor.execute("SELECT COUNT(*) FROM grades").fetchone()[0]
    )

    st.info("Използвай менюто вляво, за да управляваш платформата.")

# CHATBOT
elif page == "🤖 AI Chatbot":
    st.title("🤖 AI Chatbot")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if st.button("Изчисти чата"):
        st.session_state.messages = []
        st.rerun()

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    prompt = st.chat_input("Попитай нещо...")

    if prompt:
        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("AI мисли..."):
                try:
                    chatbot = load_model()

                    history = [
                        {
                            "role": "system",
                            "content": "Ти си образователен асистент. Отговаряй на български."
                        }
                    ]

                    history += st.session_state.messages[-10:]

                    result = chatbot(
                        history,
                        max_new_tokens=150,
                        do_sample=True,
                        temperature=0.7,
                        return_full_text=False
                    )

                    answer = result[0]["generated_text"]
                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as e:
                    st.error(str(e))

# LESSONS
elif page == "📚 Уроци":
    st.title("📚 Управление на уроци")

    with st.form("lesson_form"):
        title = st.text_input("Име на урока")
        subject = st.text_input("Предмет")
        description = st.text_area("Описание")

        if st.form_submit_button("Добави урок"):
            if title and subject:
                cursor.execute(
                    "INSERT INTO lessons (title, subject, description) VALUES (?, ?, ?)",
                    (title, subject, description)
                )
                conn.commit()
                st.success("Урокът е добавен!")
                st.rerun()
            else:
                st.warning("Попълни името и предмета.")

    st.divider()
    st.subheader("Всички уроци")

    lessons = cursor.execute("SELECT * FROM lessons").fetchall()

    for lesson in lessons:
        with st.expander(lesson[1]):
            st.write("Предмет:", lesson[2])
            st.write(lesson[3])

            if st.button("Изтрий урок", key=f"lesson_{lesson[0]}"):
                cursor.execute("DELETE FROM lessons WHERE id=?", (lesson[0],))
                conn.commit()
                st.rerun()

# STUDENTS
elif page == "👨‍🎓 Ученици":
    st.title("👨‍🎓 Управление на ученици")

    with st.form("student_form"):
        name = st.text_input("Име на ученик")
        class_name = st.text_input("Клас")

        if st.form_submit_button("Добави ученик"):
            if name and class_name:
                cursor.execute(
                    "INSERT INTO students (name, class_name) VALUES (?, ?)",
                    (name, class_name)
                )
                conn.commit()
                st.success("Ученикът е добавен!")
                st.rerun()
            else:
                st.warning("Попълни всички полета.")

    st.divider()
    st.subheader("Списък с ученици")

    students = cursor.execute("SELECT * FROM students").fetchall()

    for student in students:
        col1, col2 = st.columns([4, 1])

        col1.write(f"**{student[1]}** — {student[2]}")

        if col2.button("Изтрий", key=f"student_{student[0]}"):
            cursor.execute("DELETE FROM students WHERE id=?", (student[0],))
            cursor.execute("DELETE FROM grades WHERE student_id=?", (student[0],))
            conn.commit()
            st.rerun()

# GRADES
elif page == "📝 Оценки":
    st.title("📝 Управление на оценки")

    students = cursor.execute("SELECT id, name FROM students").fetchall()

    if students:
        student_options = {
            f"{s[1]} (ID: {s[0]})": s[0] for s in students
        }

        with st.form("grade_form"):
            selected = st.selectbox(
                "Избери ученик",
                list(student_options.keys())
            )

            subject = st.text_input("Предмет")
            grade = st.selectbox(
                "Оценка",
                [2, 3, 4, 5, 6]
            )

            if st.form_submit_button("Запиши оценка"):
                if subject:
                    cursor.execute(
                        "INSERT INTO grades (student_id, subject, grade) VALUES (?, ?, ?)",
                        (student_options[selected], subject, grade)
                    )
                    conn.commit()
                    st.success("Оценката е записана!")
                    st.rerun()
                else:
                    st.warning("Въведи предмет.")

        st.divider()
        st.subheader("Всички оценки")

        grades = cursor.execute("""
            SELECT grades.id, students.name, grades.subject, grades.grade
            FROM grades
            JOIN students ON grades.student_id = students.id
        """).fetchall()

        for g in grades:
            col1, col2 = st.columns([4, 1])

            col1.write(
                f"**{g[1]}** | {g[2]} | Оценка: {g[3]}"
            )

            if col2.button("Изтрий", key=f"grade_{g[0]}"):
                cursor.execute("DELETE FROM grades WHERE id=?", (g[0],))
                conn.commit()
                st.rerun()

    else:
        st.warning("Първо добави ученици.")

# STATISTICS
elif page == "📊 Статистика":
    st.title("📊 Статистика")

    total_students = cursor.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    total_grades = cursor.execute(
        "SELECT COUNT(*) FROM grades"
    ).fetchone()[0]

    average = cursor.execute(
        "SELECT AVG(grade) FROM grades"
    ).fetchone()[0]

    c1, c2, c3 = st.columns(3)

    c1.metric("Ученици", total_students)
    c2.metric("Брой оценки", total_grades)
    c3.metric(
        "Среден успех",
        f"{average:.2f}" if average is not None else "Няма оценки"
    )

    st.subheader("Среден успех по ученици")

    results = cursor.execute("""
        SELECT students.name, AVG(grades.grade)
        FROM students
        LEFT JOIN grades ON students.id = grades.student_id
        GROUP BY students.id
    """).fetchall()

    for name, avg in results:
        st.write(
            f"**{name}**: {f'{avg:.2f}' if avg is not None else 'Няма оценки'}"
        )

conn.close()

