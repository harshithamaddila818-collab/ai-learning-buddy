import random
import streamlit as st
import sqlite3
import json
import datetime

from utils import (
    generate_response,
    get_learning_tips,
    get_download_filename,
    APP_INFO,
)
from prompts import (
    explain_prompt,
    example_prompt,
    coding_prompt,
    notes_prompt,
    quiz_prompt,
    interview_prompt,
    revision_prompt,
    practice_prompt,
    evaluate_prompt,
)

# --- Database Setup ---
DB_NAME = "learning_history.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learning_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT UNIQUE,
            difficulty TEXT,
            messages TEXT,
            progress INTEGER,
            updated_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_session(topic, difficulty, messages, progress):
    if not topic:
        return
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    messages_str = json.dumps(messages)
    updated_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO learning_history (topic, difficulty, messages, progress, updated_at)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(topic) DO UPDATE SET
            difficulty=excluded.difficulty,
            messages=excluded.messages,
            progress=excluded.progress,
            updated_at=excluded.updated_at
    """, (topic, difficulty, messages_str, progress, updated_at))
    conn.commit()
    conn.close()

def load_session(topic):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT difficulty, messages, progress FROM learning_history WHERE topic = ?", (topic,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return row[0], json.loads(row[1]), row[2]
    return None

def load_topics():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT topic FROM learning_history ORDER BY updated_at DESC")
    topics = [row[0] for row in cursor.fetchall()]
    conn.close()
    return topics

# --- Initialize Application ---
init_db()

st.set_page_config(
    page_title="🚀 LearnMate AI",
    page_icon="🤖",
    layout="wide"
)

# Load custom CSS if available
try:
    with open("style.css", "r") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
except FileNotFoundError:
    pass

# Initialize Session State
if "topic" not in st.session_state:
    st.session_state.topic = ""
if "difficulty" not in st.session_state:
    st.session_state.difficulty = "Beginner"
if "messages" not in st.session_state:
    st.session_state.messages = []
if "progress" not in st.session_state:
    st.session_state.progress = 0
if "quiz_score" not in st.session_state:
    st.session_state.quiz_score = 0
if "awaiting_quiz_answer" not in st.session_state:
    st.session_state.quiz_questions = ""
    st.session_state.awaiting_quiz_answer = False

# --- Sidebar Configuration ---
with st.sidebar:
    st.title("🚀 LearnMate AI")
    # APP_INFO in utils.py is a plain markdown string (not a dict),
    # so we just hardcode the version label here instead of the
    # previous dict-lookup that could never actually succeed.
    st.caption("Version: V6")

    st.markdown("### 🌟 Features")
    st.markdown("""
    - Beginner Friendly & Adaptive
    - ChatGPT Style Interactive Conversation
    - Python Code Examples & Execution Logic
    - Instant Structured Notes & Summaries
    - Smart Quizzes with Detailed Evaluation
    - Handpicked Interview & Practice Questions
    - Downloadable Complete Revision Notes
    """)

    st.markdown("---")

    # Difficulty Selector
    selected_difficulty = st.selectbox(
        "Select Difficulty Level",
        ["Beginner", "Intermediate", "Advanced"],
        index=["Beginner", "Intermediate", "Advanced"].index(st.session_state.difficulty)
    )
    if selected_difficulty != st.session_state.difficulty:
        st.session_state.difficulty = selected_difficulty
        if st.session_state.topic:
            save_session(st.session_state.topic, st.session_state.difficulty, st.session_state.messages, st.session_state.progress)
            st.rerun()

    # Progress Tracking Bar
    st.markdown("### 📊 Your Progress")
    st.progress(min(st.session_state.progress / 100, 1.0))
    st.write(f"Current Progress: **{st.session_state.progress}%**")

    st.markdown("---")

    # Dynamic Learning History Section
    st.markdown("### ⏳ Learning History")
    history_topics = load_topics()
    if history_topics:
        for history_topic in history_topics:
            if st.button(f"📚 {history_topic}", key=f"hist_{history_topic}"):
                session_data = load_session(history_topic)
                if session_data:
                    st.session_state.topic = history_topic
                    st.session_state.difficulty = session_data[0]
                    st.session_state.messages = session_data[1]
                    st.session_state.progress = session_data[2]
                    st.session_state.awaiting_quiz_answer = False
                    st.rerun()
    else:
        st.write("No dynamic history found. Start a topic!")

    st.markdown("---")

    # Context-based Download Notes Tool
    if st.session_state.messages:
        st.markdown("### 💾 Export Learning Session")
        chat_text = ""
        for msg in st.session_state.messages:
            role_label = "Buddy" if msg["role"] == "assistant" else "You"
            chat_text += f"[{role_label}]: {msg['content']}\n\n"

        # get_download_filename(topic, activity) -> "topic_activity.txt"
        filename = get_download_filename(st.session_state.topic, "notes")

        st.download_button(
            label="Download Complete Notes",
            data=chat_text,
            file_name=filename,
            mime="text/plain"
        )

    st.markdown("---")

    # Quick Learning Tips Box
    st.markdown("### 💡 Quick Learning Tip")
    st.info(random.choice(get_learning_tips()))

    st.markdown("---")
    st.markdown("**Developer:** Harshitha")

# --- Main Page Layout ---
st.title("🚀 LearnMate AI")
st.subheader("Learn Step-by-Step with Gemini AI")
st.write("Welcome to your ultimate interactive companion! Enter any topic below to embark on an adaptive learning experience customized just for you.")

# Dashboard metric cards
if st.session_state.topic:
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Current Target Topic", st.session_state.topic)
    with col2:
        st.metric("Total Message Count", len(st.session_state.messages))
    with col3:
        st.metric("Completion Tracker", f"{st.session_state.progress}%")
    st.markdown("---")

# Topic Configuration & Initialization Controls
if not st.session_state.topic:
    st.markdown("### 🔍 What do you want to learn today?")
    topic_input = st.text_input("Enter Topic Name (e.g., Operating System, Compiler Design, DBMS, Machine Learning)")

    if st.button("Start Learning Process", type="primary"):
        if topic_input.strip():
            st.session_state.topic = topic_input.strip()
            # Attempt to load existing session from history or create a new entry
            existing_session = load_session(st.session_state.topic)
            if existing_session:
                st.session_state.difficulty = existing_session[0]
                st.session_state.messages = existing_session[1]
                st.session_state.progress = existing_session[2]
            else:
                st.session_state.messages = []
                st.session_state.progress = 10

                formatted_prompt = explain_prompt(st.session_state.topic, st.session_state.difficulty)
                initial_ai_response = generate_response(formatted_prompt)

                # NOTE: this "user" entry is shown in the chat, so it's
                # written the way a real learner would actually type it —
                # not as an internal instruction/command string.
                st.session_state.messages.append({"role": "user", "content": f"Can you explain {st.session_state.topic}?"})
                st.session_state.messages.append({"role": "assistant", "content": initial_ai_response})
                save_session(st.session_state.topic, st.session_state.difficulty, st.session_state.messages, st.session_state.progress)
            st.rerun()
        else:
            st.error("Please insert a valid non-empty topic name to proceed.")
else:
    # Topic controls toolbar header
    c_left, c_right = st.columns([8, 2])
    with c_left:
        st.markdown(f"### Current Workspace Topic: **{st.session_state.topic}** ({st.session_state.difficulty} Mode)")
    with c_right:
        if st.button("Change/New Topic", use_container_width=True):
            st.session_state.topic = ""
            st.session_state.messages = []
            st.session_state.progress = 0
            st.session_state.awaiting_quiz_answer = False
            st.rerun()

    # --- Render Chat Interface Streams ---
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # --- Structured Module Generation Section ---
    st.markdown("### 🛠️ Interactive Exploration Controls")
    btn_col1, btn_col2, btn_col3, btn_col4, btn_col5, btn_col6 = st.columns(6)

    triggered_action = None
    # Human-readable phrasing for each action, used both as the
    # "fake user turn" shown in chat and the spinner caption —
    # this replaces the old raw "Generate X dynamic module" text.
    action_display_names = {
        "example": "a real-life example",
        "code": "a Python code example",
        "notes": "quick notes",
        "quiz": "a quiz",
        "interview": "interview questions",
        "practice": "practice questions",
    }

    with btn_col1:
        if st.button("📖 Real-Life Example", use_container_width=True):
            # FIX: this used to call revision_prompt() by mistake, so
            # clicking "Real-Life Example" produced revision notes
            # instead of an actual example. Now uses example_prompt().
            triggered_action = ("example", example_prompt(st.session_state.topic, st.session_state.difficulty))
    with btn_col2:
        if st.button("🐍 Python Code", use_container_width=True):
            triggered_action = ("code", coding_prompt(st.session_state.topic, st.session_state.difficulty))
    with btn_col3:
        if st.button("📝 Quick Notes", use_container_width=True):
            triggered_action = ("notes", notes_prompt(st.session_state.topic, st.session_state.difficulty))
    with btn_col4:
        if st.button("🧠 Take Quiz", use_container_width=True):
            triggered_action = ("quiz", quiz_prompt(st.session_state.topic, st.session_state.difficulty))
    with btn_col5:
        if st.button("💼 Interview Prep", use_container_width=True):
            triggered_action = ("interview", interview_prompt(st.session_state.topic, st.session_state.difficulty))
    with btn_col6:
        if st.button("🏋️ Practice Task", use_container_width=True):
            triggered_action = ("practice", practice_prompt(st.session_state.topic, st.session_state.difficulty))

    if triggered_action:
        action_type, action_prompt = triggered_action
        readable_action = action_display_names.get(action_type, action_type)
        with st.spinner(f"Generating {readable_action}..."):
            response_output = generate_response(action_prompt)
            st.session_state.messages.append({"role": "user", "content": f"Can you give me {readable_action} for {st.session_state.topic}?"})
            st.session_state.messages.append({"role": "assistant", "content": response_output})
            st.session_state.progress = min(st.session_state.progress + 15, 100)

            if action_type == "quiz":
                st.session_state.awaiting_quiz_answer = True
                st.session_state.quiz_questions = response_output

            save_session(st.session_state.topic, st.session_state.difficulty, st.session_state.messages, st.session_state.progress)
            st.rerun()

    # --- Active Stream Evaluation Processing ---
    if st.session_state.awaiting_quiz_answer:
        st.markdown("#### 📝 Evaluate Your Quiz Response")
        with st.form(key="quiz_evaluation_form"):
            user_quiz_answer = st.text_area("Type your explanation or answer variant choices below:")
            submit_quiz = st.form_submit_button("Submit Answers Evaluation")

            if submit_quiz:
                if user_quiz_answer.strip():
                    with st.spinner("Analyzing answer sheet metrics..."):
                        evaluation_prompt_str = evaluate_prompt(st.session_state.topic,st.session_state.quiz_questions, user_quiz_answer)
                        eval_output = generate_response(evaluation_prompt_str)

                        st.session_state.messages.append({"role": "user", "content": f"My quiz answer: {user_quiz_answer}"})
                        st.session_state.messages.append({"role": "assistant", "content": eval_output})

                        st.session_state.progress = min(st.session_state.progress + 10, 100)
                        st.session_state.awaiting_quiz_answer = False
                        save_session(st.session_state.topic, st.session_state.difficulty, st.session_state.messages, st.session_state.progress)
                        st.rerun()
                else:
                    st.warning("Please type an answer to evaluate.")

    # --- Chatbot Natural Conversation Interface ---
    if user_chat_query := st.chat_input("Ask a follow-up question, clarify a concept, or continue naturally..."):
        st.session_state.messages.append({"role": "user", "content": user_chat_query})

        # Build conversational awareness structure
        conversation_context = (
            f"You are a friendly AI Learning Buddy tutoring a student on the topic: '{st.session_state.topic}' at a '{st.session_state.difficulty}' level.\n"
            f"Strict Structural Requirements:\n"
            f"- Answer naturally like a conversational peer (ChatGPT style).\n"
            f"- Explain precisely one structural concept at a time.\n"
            f"- Never replicate or duplicate prior explanations.\n"
            f"- Use short, readable paragraphs with illustrative emojis.\n"
            f"- Conclude explicitly with exactly ONE engaging follow-up question to test comprehension.\n\n"
            f"Full Chat Stream History Context:\n"
        )
        for msg in st.session_state.messages[-6:]:  # Scope to last 6 messages to keep processing lightweight
            conversation_context += f"{msg['role'].capitalize()}: {msg['content']}\n"

        conversation_context += "\nAssistant response:"

        with st.spinner("Formulating explanation steps..."):
            conversational_response = generate_response(conversation_context)
            st.session_state.messages.append({"role": "assistant", "content": conversational_response})
            st.session_state.progress = min(st.session_state.progress + 5, 100)
            save_session(st.session_state.topic, st.session_state.difficulty, st.session_state.messages, st.session_state.progress)
            st.rerun()

    # Workspace Clear Reset Operations
    st.markdown("---")
    if st.button("Clear Chat Session History", type="secondary"):
        st.session_state.messages = []
        st.session_state.progress = 5
        st.session_state.awaiting_quiz_answer = False
        save_session(st.session_state.topic, st.session_state.difficulty, st.session_state.messages, st.session_state.progress)
        st.success("Session chat window reset successfully!")
        st.rerun()

# --- Footer Structure Layout ---
st.markdown("---")
footer_html = """
<div style='text-align: center; color: #7f8c8d; font-size: 0.9em; padding: 10px;'>
    <p><b>🚀 LearnMate AI</b> | Made with 🐍 Python, ⚡ Streamlit, and ✨ Gemini AI</p>
    <p>Developer: 🧑‍💻 <b>Harshitha</b></p>
</div>
"""
st.markdown(footer_html, unsafe_allow_html=True)