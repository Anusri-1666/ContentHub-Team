import re
import time
import streamlit as st

from core.config import APP_NAME, get_settings
from core.file_processor import extract_text
from core.integration import transform_content, create_report, build_downloads
from core.database import (
    init_db, register_user, authenticate_user, save_history, get_history,
    save_quiz_result, get_quiz_results, get_usage_stats, log_activity,
)
from ui.dashboard import render_dashboard


def parse_quiz(result):
    if not result:
        return []
    result = result.replace("**", "").replace("__", "").replace("\r", "")
    blocks = re.split(r"(?im)^\s*(?:\d+\s*[.)]\s*)?QUESTION\s*:\s*", result)
    questions = []
    for block in blocks[1:]:
        patterns = [
            r"(?ims)^\s*A\s*[.)]\s*(.*?)(?=^\s*B\s*[.)]|\Z)",
            r"(?ims)^\s*B\s*[.)]\s*(.*?)(?=^\s*C\s*[.)]|\Z)",
            r"(?ims)^\s*C\s*[.)]\s*(.*?)(?=^\s*D\s*[.)]|\Z)",
            r"(?ims)^\s*D\s*[.)]\s*(.*?)(?=^\s*CORRECT\s+ANSWER\s*:|\Z)",
        ]
        options = [re.search(pattern, block) for pattern in patterns]
        answer = re.search(r"(?im)^\s*CORRECT\s+ANSWER\s*:\s*([A-D])\b", block)
        explanation = re.search(r"(?ims)^\s*EXPLANATION\s*:\s*(.*)$", block)
        first_option = re.search(r"(?im)^\s*A\s*[.)]\s*", block)
        if not all(options) or not answer or not explanation or not first_option:
            continue
        question = block[:first_option.start()].strip()
        choices = [item.group(1).strip() for item in options]
        if question and all(choices):
            questions.append({"question": question, "options": choices,
                              "answer": answer.group(1).upper(),
                              "explanation": explanation.group(1).strip()})
    return questions


def login_screen():
    st.markdown("<h1 style='text-align:center;color:#7654d6'>✨ ContentHub</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center'>Your personal AI learning workspace</p>", unsafe_allow_html=True)
    left, center, right = st.columns([1, 1.4, 1])
    with center:
        mode = st.radio("Choose", ["Login", "Create Account"], horizontal=True, label_visibility="collapsed")
        if mode == "Login":
            with st.form("login_form"):
                email = st.text_input("Email address")
                password = st.text_input("Password", type="password")
                submit = st.form_submit_button("Login", type="primary", use_container_width=True)
            if submit:
                user = authenticate_user(email, password)
                if user:
                    st.session_state.user = user
                    st.session_state.login_started = time.time()
                    st.rerun()
                else:
                    st.error("Email or password is incorrect.")
        else:
            with st.form("register_form"):
                name = st.text_input("Full name")
                email = st.text_input("Email address")
                password = st.text_input("Password (at least 8 characters)", type="password")
                confirm = st.text_input("Confirm password", type="password")
                submit = st.form_submit_button("Create Account", type="primary", use_container_width=True)
            if submit:
                if password != confirm:
                    st.error("Passwords do not match.")
                else:
                    ok, message = register_user(name, email, password)
                    if ok:
                        user = authenticate_user(email, password)
                        if user:
                            st.session_state.user = user
                            st.session_state.login_started = time.time()
                            st.success("Account created successfully!")
                            st.rerun()
                        else:
                             st.success(message)
                             st.info("Please log in with your new account.")
                    else:
                        st.error(message)


st.set_page_config(page_title="ContentHub", page_icon="✨", layout="wide")
init_db()
settings = get_settings()

st.markdown("""
<style>
.stApp{background:#f7f7fc}
[data-testid="stSidebar"]{background:#17172b}
[data-testid="stSidebar"] *{color:white}
.main-title{font-size:36px;font-weight:800;color:#6c4ce8}
div.stButton>button[kind="primary"]{background:linear-gradient(90deg,#7055e8,#a05bea);color:white;border:0;border-radius:10px}
/* Mobile responsive adjustments */
@media screen and (max-width: 768px) {
    .main .block-container {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    .main-title {
        font-size: 26px !important;
    }

    [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
    }
}
</style> st
""", unsafe_allow_html=True)

if "user" not in.session_state:
    st.session_state.user = None
if "last_output" not in st.session_state:
    st.session_state.last_output = None
if "quiz_id" not in st.session_state:
    st.session_state.quiz_id = 0
if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False
if "quiz_started" not in st.session_state:
    st.session_state.quiz_started = None

if not st.session_state.user:
    login_screen()
    st.stop()

user = st.session_state.user
with st.sidebar:
    st.markdown("# ✨ ContentHub")
    st.caption(f"Welcome, {user['name']}")
    st.divider()
    page = st.radio("Navigate", ["🏠 Home", "✨ Create Content", "📚 My History",
                                  "🧠 Quiz Performance", "📊 Usage Analytics", "⚙️ Settings"])
    st.divider()
    st.caption(f"Signed in as {user['email']}")
    if st.button("Log out", use_container_width=True):
        if st.session_state.get("login_started"):
            elapsed = int(time.time() - st.session_state.login_started)
            log_activity(user["id"], "session", elapsed)
        st.session_state.user = None
        st.session_state.last_output = None
        st.rerun()

if page == "🏠 Home":
    render_dashboard()

elif page == "✨ Create Content":
    st.markdown('<div class="main-title">Create Content ✨</div>', unsafe_allow_html=True)
    st.caption("Upload a document or paste text to create learning materials.")
    left, right = st.columns(2, gap="large")
    with left:
        uploaded = st.file_uploader("Upload a TXT or PDF file", type=["txt", "pdf"])
        pasted = st.text_area("Or paste your text here", height=250)
        source_text, source_name = pasted.strip(), "Pasted text"
        if uploaded:
            try:
                extracted = extract_text(uploaded)
                if extracted.strip():
                    source_text, source_name = extracted, uploaded.name
                    st.success(f"Extracted text from {uploaded.name}")
                else:
                    st.warning("No readable text found.")
            except Exception as exc:
                st.error(f"File extraction failed: {exc}")
        st.caption(f"{len(source_text):,} characters")
    with right:
        labels = {"Summary":"summary", "Quiz":"quiz", "Question & Answer":"qa",
                  "Study Notes":"notes", "Simplify Content":"simplify",
                  "Key Points":"key_points", "Structured Report":"report"}
        label = st.selectbox("Transformation type", list(labels))
        task = labels[label]
        length = st.selectbox("Summary length", ["Short", "Medium", "Detailed"], disabled=task != "summary")
        difficulty = st.selectbox("Quiz difficulty", ["Easy", "Medium", "Hard"], disabled=task != "quiz")
        count = st.slider("Number of questions", 3, 10, 5, disabled=task not in ("quiz", "qa"))
        report_type = st.selectbox("Report template", ["General", "Study", "Educational"], disabled=task != "report")
        generate = st.button("✨ Generate Content", type="primary", use_container_width=True)
    if generate:
        if len(source_text) < 30:
            st.error("Please provide at least 30 characters of source content.")
        else:
            try:
                options = {"length":length, "difficulty":difficulty, "count":count, "report_type":report_type}
                with st.spinner("Creating your content..."):
                    result = transform_content(source_text, task, options)
                    if task == "report":
                        result = create_report(source_text, result, report_type)
                    downloads = build_downloads(result, label)
                save_history(user["id"], label, source_name, result)
                log_activity(user["id"], f"generated_{task}", 0)
                st.session_state.last_output = {"task":task, "label":label, "result":result, "downloads":downloads}
                st.session_state.quiz_id += 1
                st.session_state.quiz_submitted = False
                st.session_state.quiz_started = time.time() if task == "quiz" else None
                st.success("Content generated and saved to your account!")
            except Exception as exc:
                st.error(f"Processing failed: {exc}")
    output = st.session_state.last_output
    if output:
        st.divider()
        st.markdown("### Your Generated Content")
        if output["task"] == "quiz":
            questions = parse_quiz(output["result"])
            if not questions:
                st.warning("Quiz format could not be read. Showing the original response.")
                st.markdown(output["result"])
            else:
                with st.form(f"quiz_form_{st.session_state.quiz_id}"):
                    for index, question in enumerate(questions):
                        st.markdown(f"**Q{index+1}. {question['question']}**")
                        st.radio("Choose your answer:", ["A","B","C","D"],
                                 format_func=lambda choice, q=question: f"{choice}) {q['options'][ord(choice)-65]}",
                                 key=f"quiz_{st.session_state.quiz_id}_{index}", index=None)
                        st.divider()
                    submitted = st.form_submit_button("Submit Answers")
                if submitted and not st.session_state.quiz_submitted:
                    st.session_state.quiz_submitted = True
                    score_now = sum(st.session_state.get(f"quiz_{st.session_state.quiz_id}_{i}") == q["answer"] for i,q in enumerate(questions))
                    duration = int(time.time() - st.session_state.quiz_started) if st.session_state.quiz_started else 0
                    save_quiz_result(user["id"], output["label"], len(questions), score_now, duration)
                    log_activity(user["id"], "completed_quiz", duration)
                if st.session_state.quiz_submitted:
                    score = 0
                    st.markdown("### Your Results")
                    for index, question in enumerate(questions):
                        selected = st.session_state.get(f"quiz_{st.session_state.quiz_id}_{index}")
                        correct = question["answer"]
                        if selected == correct:
                            score += 1
                            st.success(f"Question {index+1}: Correct!")
                        else:
                            st.error(f"Question {index+1}: Incorrect")
                        st.write(f"Your answer: {selected or 'Not answered'}")
                        st.write(f"Correct answer: {correct}) {question['options'][ord(correct)-65]}")
                        st.write(f"Explanation: {question['explanation']}")
                    percentage = score / len(questions) * 100
                    st.metric("Your Score", f"{score} / {len(questions)}", f"{percentage:.1f}%")
                    if st.button("🔄 Retake Quiz"):
                        st.session_state.quiz_id += 1
                        st.session_state.quiz_submitted = False
                        st.session_state.quiz_started = time.time()
                        st.rerun()
        else:
            st.markdown(output["result"])
        if output["downloads"]:
            st.markdown("### Download")
            cols = st.columns(len(output["downloads"]))
            for col, (fmt, item) in zip(cols, output["downloads"].items()):
                col.download_button(f"Download {fmt}", item["data"], file_name=item["filename"], mime=item["mime"])

elif page == "📚 My History":
    st.markdown('<div class="main-title">My History 📚</div>', unsafe_allow_html=True)
    history = get_history(user["id"])
    if not history:
        st.info("No transformations yet. Create your first content output!")
    else:
        st.metric("Total transformations", len(history))
        for index, item in enumerate(history):
            with st.expander(f"{item['task']} · {item['source']} · {item['created_at'][:10]}"):
                st.markdown(item["result"])
                for fmt, data in build_downloads(item["result"], item["task"]).items():
                    st.download_button(f"Download {fmt}", data["data"], file_name=data["filename"],
                                       mime=data["mime"], key=f"history_{item['id']}_{fmt}")

elif page == "🧠 Quiz Performance":
    st.markdown('<div class="main-title">Quiz Performance 🧠</div>', unsafe_allow_html=True)
    results = get_quiz_results(user["id"])
    if not results:
        st.info("Your quiz performance will appear after you complete your first quiz.")
    else:
        total = len(results)
        average = sum(item["percentage"] for item in results) / total
        highest = max(item["percentage"] for item in results)
        questions_total = sum(item["total_questions"] for item in results)
        correct_total = sum(item["correct_answers"] for item in results)
        a,b,c,d = st.columns(4)
        a.metric("Quizzes attempted", total)
        b.metric("Average score", f"{average:.1f}%")
        c.metric("Highest score", f"{highest:.1f}%")
        d.metric("Correct answers", f"{correct_total}/{questions_total}")
        st.markdown("### Score improvement")
        chart_data = [{"Attempt":i+1,"Score":item["percentage"]} for i,item in enumerate(reversed(results))]
        st.line_chart(chart_data, x="Attempt", y="Score")
        st.markdown("### Recent quiz attempts")
        st.dataframe([{"Quiz":r["quiz_name"], "Score":f"{r['correct_answers']}/{r['total_questions']}",
                       "Percentage":f"{r['percentage']:.1f}%", "Time (seconds)":r["time_taken_seconds"],
                       "Date":r["created_at"][:10]} for r in results], use_container_width=True, hide_index=True)

elif page == "📊 Usage Analytics":
    st.markdown('<div class="main-title">Usage Analytics 📊</div>', unsafe_allow_html=True)
    stats = get_usage_stats(user["id"])
    a,b,c,d = st.columns(4)
    a.metric("Transformations", stats["transformations"])
    b.metric("Quizzes", stats["quizzes"])
    c.metric("Tracked time", f"{stats['seconds_spent']//60} min")
    d.metric("Activity events", stats["activity_events"])
    st.caption("Time is currently recorded for completed quiz attempts and when you log out. More detailed page-level tracking can be added next.")

elif page == "⚙️ Settings":
    st.markdown('<div class="main-title">Settings ⚙️</div>', unsafe_allow_html=True)
    st.markdown("### Account")
    st.write("Name:", user["name"])
    st.write("Email:", user["email"])
    st.divider()
    st.markdown("### Application configuration")
    st.write("Application:", APP_NAME)
    st.write("Runtime mode:", "Demo Mode" if settings["demo_mode"] else "AI Mode")
    st.write("AI Provider:", settings["provider"])
    st.info("API keys are loaded from environment variables and are not displayed here.")
