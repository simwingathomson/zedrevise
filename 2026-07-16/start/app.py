import hashlib
import json
from pathlib import Path

import streamlit as st


APP_NAME = "ZedRevise"
USER_STORE = Path(".streamlit_users.json")

SUBJECTS = {
    "Grade 7": {
        "Mathematics": ["Number patterns", "Fractions", "Geometry", "Data handling"],
        "English": ["Comprehension", "Grammar", "Creative writing", "Spelling"],
        "Science": ["Ecosystems", "Matter", "Energy", "Forces"],
        "Social Studies": ["Zambian history", "Maps", "Civics", "Culture"],
        "Special Paper": ["Paper 1 practice", "Paper 2 practice", "Reasoning", "Problem solving"],
    },
    "Grade 6": {
        "Mathematics": ["Whole numbers", "Measurement", "Shapes", "Graphs"],
        "English": ["Reading", "Parts of speech", "Composition", "Vocabulary"],
        "Science": ["Plants", "Animals", "Materials", "Simple machines"],
    },
    "Grade 8": {
        "Mathematics": ["Algebra basics", "Integers", "Angles", "Statistics"],
        "English": ["Literature", "Essay writing", "Summary", "Language structure"],
        "Integrated Science": ["Cells", "Heat", "Mixtures", "Electricity"],
    },
}

CATEGORIES = [
    ("Past Papers", "Practice with exam-style questions and timed revision sets."),
    ("Quizzes", "Short topic checks for quick daily revision."),
    ("Notes", "Simple summaries for each subject and topic."),
    ("Progress", "Track completed topics and next recommended work."),
]


def page_setup() -> None:
    st.set_page_config(
        page_title=APP_NAME,
        page_icon="ZR",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(
        """
        <style>
        :root {
            --zed-ink: #17212b;
            --zed-muted: #5f6f7e;
            --zed-line: #dbe4ec;
            --zed-green: #15803d;
            --zed-blue: #2563eb;
            --zed-amber: #b45309;
            --zed-panel: #f8fafc;
        }
        .stApp {
            background: #ffffff;
            color: var(--zed-ink);
        }
        [data-testid="stSidebar"] {
            background: #f5f7fa;
            border-right: 1px solid var(--zed-line);
        }
        h1, h2, h3 {
            letter-spacing: 0;
        }
        .zed-shell {
            border: 1px solid var(--zed-line);
            border-radius: 8px;
            padding: 1.1rem;
            background: var(--zed-panel);
        }
        .zed-metric {
            border-left: 4px solid var(--zed-blue);
            padding: .7rem .9rem;
            background: #f8fafc;
        }
        .zed-subject {
            border: 1px solid var(--zed-line);
            border-radius: 8px;
            padding: 1rem;
            min-height: 150px;
            background: #ffffff;
        }
        .zed-tag {
            display: inline-block;
            border: 1px solid #c7d2fe;
            color: #1e40af;
            padding: .18rem .48rem;
            margin: .12rem;
            border-radius: 999px;
            font-size: .82rem;
            background: #eef2ff;
        }
        .zed-small {
            color: var(--zed-muted);
            font-size: .92rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def load_users() -> dict:
    if USER_STORE.exists():
        return json.loads(USER_STORE.read_text(encoding="utf-8"))
    return {}


def save_users(users: dict) -> None:
    USER_STORE.write_text(json.dumps(users, indent=2), encoding="utf-8")


def authenticate(email: str, password: str) -> bool:
    users = load_users()
    return email in users and users[email]["password"] == hash_password(password)


def create_user(name: str, email: str, password: str, grade: str) -> tuple[bool, str]:
    users = load_users()
    if email in users:
        return False, "An account with this email already exists."
    users[email] = {
        "name": name,
        "email": email,
        "grade": grade,
        "password": hash_password(password),
        "completed": [],
    }
    save_users(users)
    return True, "Account created. You can log in now."


def current_user() -> dict | None:
    email = st.session_state.get("email")
    if not email:
        return None
    return load_users().get(email)


def auth_screen() -> None:
    left, right = st.columns([1.05, .95], vertical_alignment="center")
    with left:
        st.title(APP_NAME)
        st.subheader("A focused revision space for Zambian learners.")
        st.markdown(
            """
            <div class="zed-shell">
                <strong>What this redesign gives you</strong>
                <p class="zed-small">
                A Streamlit frontend, Python backend logic, login and signup flow,
                and a learner dashboard organised by grades, subjects, categories,
                topics, and revision materials.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        tab_login, tab_signup = st.tabs(["Login", "Sign up"])
        with tab_login:
            with st.form("login_form"):
                email = st.text_input("Email address")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Login", use_container_width=True)
            if submitted:
                if authenticate(email.strip().lower(), password):
                    st.session_state["email"] = email.strip().lower()
                    st.session_state["page"] = "dashboard"
                    st.rerun()
                st.error("Invalid email or password.")

        with tab_signup:
            with st.form("signup_form"):
                name = st.text_input("Full name")
                signup_email = st.text_input("Email")
                grade = st.selectbox("Grade", list(SUBJECTS.keys()))
                signup_password = st.text_input("Create password", type="password")
                confirm_password = st.text_input("Confirm password", type="password")
                submitted = st.form_submit_button("Create account", use_container_width=True)
            if submitted:
                if not name.strip() or not signup_email.strip() or not signup_password:
                    st.warning("Please complete all fields.")
                elif signup_password != confirm_password:
                    st.warning("Passwords do not match.")
                elif len(signup_password) < 6:
                    st.warning("Use at least 6 characters for the password.")
                else:
                    ok, message = create_user(
                        name.strip(),
                        signup_email.strip().lower(),
                        signup_password,
                        grade,
                    )
                    if ok:
                        st.success(message)
                    else:
                        st.error(message)


def sidebar(user: dict) -> str:
    with st.sidebar:
        st.title(APP_NAME)
        st.caption(f"Signed in as {user['name']}")
        selected_grade = st.selectbox(
            "Grade",
            list(SUBJECTS.keys()),
            index=list(SUBJECTS.keys()).index(user.get("grade", "Grade 7")),
        )
        st.divider()
        section = st.radio(
            "Dashboard",
            ["Overview", "Subjects", "Categories", "Past Papers", "Progress"],
        )
        st.divider()
        if st.button("Logout", use_container_width=True):
            st.session_state.clear()
            st.rerun()
    st.session_state["selected_grade"] = selected_grade
    return section


def overview(user: dict, grade: str) -> None:
    st.title(f"Welcome back, {user['name'].split()[0]}")
    st.caption("Choose a grade, open a subject, and continue revision from one place.")

    col1, col2, col3, col4 = st.columns(4)
    metrics = [
        ("Active grade", grade),
        ("Subjects", str(len(SUBJECTS[grade]))),
        ("Categories", str(len(CATEGORIES))),
        ("Completed", str(len(user.get("completed", [])))),
    ]
    for column, (label, value) in zip([col1, col2, col3, col4], metrics):
        with column:
            st.markdown(
                f'<div class="zed-metric"><span class="zed-small">{label}</span><h3>{value}</h3></div>',
                unsafe_allow_html=True,
            )

    st.subheader("Grade 7 focus")
    st.info("Grade 7 includes Mathematics, English, Science, Social Studies, and Special Paper revision areas.")
    render_subject_grid("Grade 7")


def render_subject_grid(grade: str) -> None:
    subjects = list(SUBJECTS[grade].items())
    rows = [subjects[index : index + 3] for index in range(0, len(subjects), 3)]
    for row in rows:
        columns = st.columns(3)
        for column, (subject, topics) in zip(columns, row):
            with column:
                tags = "".join(f'<span class="zed-tag">{topic}</span>' for topic in topics)
                st.markdown(
                    f"""
                    <div class="zed-subject">
                        <h3>{subject}</h3>
                        <p class="zed-small">{len(topics)} attached topics</p>
                        {tags}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


def subjects_view(grade: str) -> None:
    st.title(f"{grade} Subjects")
    st.caption("Subject cards group the attached topics learners can revise.")
    render_subject_grid(grade)


def categories_view() -> None:
    st.title("Revision Categories")
    st.caption("These categories can hold notes, quizzes, past papers, and learner progress.")
    columns = st.columns(2)
    for index, (name, description) in enumerate(CATEGORIES):
        with columns[index % 2]:
            st.markdown(
                f"""
                <div class="zed-shell">
                    <h3>{name}</h3>
                    <p class="zed-small">{description}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def past_papers_view(grade: str) -> None:
    st.title("Past Papers")
    st.caption("Upload or link examination papers by grade, subject, and year.")
    with st.form("paper_filter"):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.selectbox("Grade", list(SUBJECTS.keys()), index=list(SUBJECTS.keys()).index(grade))
        with col2:
            st.selectbox("Subject", list(SUBJECTS[grade].keys()))
        with col3:
            st.selectbox("Year", ["2024", "2023", "2022", "2021", "2020", "2019"])
        st.form_submit_button("Find papers", use_container_width=True)

    st.markdown(
        """
        <div class="zed-shell">
            <h3>Attached examples</h3>
            <p class="zed-small">Special Paper 1 G7 2024, Special Paper 2 2022 Grade 7, G7 Special Paper 2 2019</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def progress_view(user: dict, grade: str) -> None:
    st.title("Progress")
    st.caption("Demo progress tracker for topic completion.")
    all_topics = [f"{subject}: {topic}" for subject, topics in SUBJECTS[grade].items() for topic in topics]
    completed = st.multiselect("Completed topics", all_topics, default=user.get("completed", []))
    if st.button("Save progress", use_container_width=True):
        users = load_users()
        users[user["email"]]["completed"] = completed
        save_users(users)
        st.success("Progress saved.")
    st.progress(len(completed) / max(len(all_topics), 1))


def dashboard() -> None:
    user = current_user()
    if not user:
        auth_screen()
        return
    section = sidebar(user)
    grade = st.session_state.get("selected_grade", user.get("grade", "Grade 7"))

    if section == "Overview":
        overview(user, grade)
    elif section == "Subjects":
        subjects_view(grade)
    elif section == "Categories":
        categories_view()
    elif section == "Past Papers":
        past_papers_view(grade)
    else:
        progress_view(user, grade)


def main() -> None:
    page_setup()
    if st.session_state.get("page", "auth") == "dashboard":
        dashboard()
    else:
        auth_screen()


if __name__ == "__main__":
    main()
