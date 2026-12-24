import html
import os
import re
import uuid

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API_URL = os.getenv("FASTAPI_URL", "http://127.0.0.1:8000")
MODES = {"Explain simply": ":material/lightbulb: Explain", "Summarize": ":material/notes: Summarize",
         "Give examples": ":material/category: Examples", "Create quiz": ":material/quiz: Quiz"}

st.set_page_config(page_title="StudyMate AI", page_icon="✨", layout="wide")

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700&family=Sora:wght@500;600;700&display=swap');
html, body, p, label, input, textarea, button, li {font-family:'Manrope',sans-serif;}
h1,h2,h3 {font-family:'Sora',sans-serif!important; letter-spacing:-.02em;}
.stApp {background:radial-gradient(ellipse 70% 45% at 75% -5%,rgba(139,124,255,.25),transparent),
  radial-gradient(ellipse 45% 35% at 0% 100%,rgba(95,224,230,.10),transparent),#0C0B1D;}
[data-testid="stHeader"] {background:transparent;}
[data-testid="stSidebar"] {background:#100F25; border-right:1px solid #ffffff12;}
.block-container {max-width:920px; padding-top:3rem;}
.hero {display:flex; align-items:center; justify-content:space-between; gap:24px; margin-bottom:26px;}
.hero h1 {font-size:clamp(28px,4vw,44px); line-height:1.15; margin:0; padding:0;}
.hero p {color:#A5A1C9; margin:12px 0 0; font-size:16px;}
.orb {flex:0 0 112px; height:112px; border-radius:50%;
  background:radial-gradient(circle at 32% 28%,#fff,#5FE0E6 18%,#8B7CFF 52%,#2A1F6B 78%);
  box-shadow:0 0 60px #8B7CFF88; animation:breathe 5s ease-in-out infinite;}
@keyframes breathe {50% {box-shadow:0 0 90px #5FE0E699; transform:scale(1.04);}}
@media (max-width:640px) {.orb {display:none;}}
@media (prefers-reduced-motion:reduce) {.orb {animation:none;}}
.st-key-composer, .st-key-answer, [class*="st-key-card_"] {background:#17152Fcc;
  border:1px solid #8B7CFF38; border-radius:22px; padding:22px; box-shadow:0 20px 50px #0005;}
.st-key-composer:focus-within {border-color:#8B7CFFaa; box-shadow:0 0 36px #8B7CFF33;}
textarea {font-size:16px!important;}
.stButton>button, .stDownloadButton>button {border-radius:12px; min-height:44px; font-weight:700;}
.stButton>button[kind="primary"] {border:0; color:#0C0B1D; background:linear-gradient(100deg,#A99DFF,#5FE0E6);}
.stButton>button[kind="primary"]:hover {filter:brightness(1.1);}
.stButton>button[kind="primary"]:disabled {opacity:.35;}
[class*="st-key-card_"] [role="radiogroup"] {gap:10px; width:100%;}
[class*="st-key-card_"] [role="radiogroup"]>label {width:100%; padding:12px 14px; margin:0;
  border:1px solid #ffffff1c; border-radius:12px;}
[class*="st-key-card_"] [role="radiogroup"]>label:hover {border-color:#8B7CFF; background:#8B7CFF14;}
.opt {padding:12px 16px; border:1px solid #ffffff14; border-radius:12px; margin-bottom:10px; color:#A5A1C9;}
.opt.good {border-color:#4ADE9A; background:#4ADE9A1c; color:#DFFFEF;}
.opt.bad {border-color:#FF7A90; background:#FF7A901c; color:#FFE3E8;}
.why {border-left:3px solid #8B7CFF; padding:4px 14px; color:#C9C6E8;}
.score {text-align:center; font:700 56px 'Sora',sans-serif; color:#5FE0E6;}
</style>""", unsafe_allow_html=True)

# Motion and color layer
st.markdown("""<style>
.stApp::before {content:""; position:fixed; inset:-20%; pointer-events:none;
  background:radial-gradient(circle at 20% 30%,#8B7CFF33,transparent 25%),
    radial-gradient(circle at 80% 25%,#FF6FB52b,transparent 24%),
    radial-gradient(circle at 60% 80%,#5FE0E62b,transparent 26%);
  animation:aurora 14s ease-in-out infinite alternate;}
@keyframes aurora {to {transform:translate(7%,-5%) rotate(8deg) scale(1.1);}}
.hero h1 {background:linear-gradient(90deg,#fff,#A99DFF,#FF8FC7,#5FE0E6,#fff);
  background-size:250% auto; -webkit-background-clip:text; background-clip:text;
  -webkit-text-fill-color:transparent; animation:shine 7s linear infinite;}
@keyframes shine {to {background-position:250% center;}}
.orb {position:relative;}
.orb::before, .orb::after {content:""; position:absolute; inset:-14px; border-radius:50%;
  border:2px solid transparent; border-top-color:#5FE0E6; border-bottom-color:#FF6FB5;
  animation:spin 4s linear infinite;}
.orb::after {inset:-28px; border-top-color:#8B7CFF; border-bottom-color:transparent;
  animation:spin 7s linear infinite reverse;}
@keyframes spin {to {transform:rotate(360deg);}}
.hero {padding-right:30px;}
.st-key-composer, .st-key-answer, [class*="st-key-card_"] {backdrop-filter:blur(14px);
  transition:border-color .25s, box-shadow .25s, transform .25s;}
[class*="st-key-card_"]:hover {transform:translateY(-3px); border-color:#FF6FB580;
  box-shadow:0 22px 55px #8B7CFF33;}
.st-key-answer, [class*="st-key-card_"], .score {animation:rise .5s ease-out both;}
@keyframes rise {from {opacity:0; translate:0 18px;}}
.stButton>button {transition:transform .2s, box-shadow .2s;}
.stButton>button:not(:disabled):hover {transform:translateY(-2px); box-shadow:0 10px 30px #8B7CFF66;}
.stButton>button[kind="primary"] {background:linear-gradient(100deg,#A99DFF,#FF8FC7,#5FE0E6,#A99DFF);
  background-size:300% auto; animation:shine 6s linear infinite;}
[data-testid="stBaseButton-segmented_controlActive"] {background:#8B7CFF33!important;
  border-color:#A99DFF!important; box-shadow:0 0 18px #8B7CFF77;}
[class*="st-key-card_"] [role="radiogroup"]>label {transition:transform .2s, border-color .2s;}
[class*="st-key-card_"] [role="radiogroup"]>label:hover {transform:translateX(6px);}
.opt.good {animation:pop .45s ease-out;}
.opt.bad {animation:shake .4s ease-in-out;}
@keyframes pop {50% {transform:scale(1.03);}}
@keyframes shake {25% {transform:translateX(-7px);} 75% {transform:translateX(7px);}}
@media (prefers-reduced-motion:reduce) {*, *::before, *::after {animation:none!important; transition:none!important;}}
</style>""", unsafe_allow_html=True)

state = st.session_state
for name, default in {"answer": "", "quiz": None, "checked": {}, "history": []}.items():
    state.setdefault(name, default)


def hero(title, subtitle):
    st.markdown(f'<div class="hero"><div><h1>{title}</h1><p>{subtitle}</p></div>'
                '<div class="orb"></div></div>', unsafe_allow_html=True)


def call_api(path, payload):
    """POST to the backend. Returns JSON, or None after showing the error."""
    try:
        r = requests.post(f"{API_URL}{path}", json=payload, timeout=90)
        if r.ok:
            return r.json()
        try:
            detail = r.json().get("detail", r.text)
        except ValueError:
            detail = r.text
        st.error(f"API error ({r.status_code}): {detail}")
    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to FastAPI. Start it with: uvicorn main:app --reload")
    except requests.exceptions.Timeout:
        st.error("The request timed out. Please try again.")
    except requests.exceptions.RequestException as e:
        st.error(f"Request failed: {e}")


def check(i, key):
    state.checked[i] = state[key]


def retake():
    state.checked = {}
    state.quiz["id"] = uuid.uuid4().hex  # new widget keys clear old choices


def show_quiz():
    quiz, total = state.quiz, len(state.quiz["questions"])
    done = len(state.checked)
    score = sum(quiz["questions"][i]["correct_index"] == p for i, p in state.checked.items())
    st.subheader(quiz["title"])
    st.progress(done / total, text=f"{done} of {total} answered, {score} correct")

    for i, q in enumerate(quiz["questions"]):
        with st.container(key=f"card_{i}"):
            st.caption(f"Question {i + 1} of {total}")
            st.markdown(f"**{q['question']}**")
            if i not in state.checked:
                key = f"{quiz['id']}_{i}"
                pick = st.radio("Choose one answer", range(4), index=None, key=key,
                                format_func=lambda n: q["options"][n], label_visibility="collapsed")
                st.button("Check answer", key=f"btn_{key}", type="primary",
                          disabled=pick is None, on_click=check, args=(i, key))
                continue
            pick, right = state.checked[i], q["correct_index"]
            for n, option in enumerate(q["options"]):
                style, mark = ("good", "✓ ") if n == right else ("bad", "✕ ") if n == pick else ("", "")
                note = " (your answer)" if n == pick else ""
                st.markdown(f'<div class="opt {style}">{mark}{html.escape(option)}{note}</div>',
                            unsafe_allow_html=True)
            st.markdown(f"**{'Correct, well done.' if pick == right else 'Not quite.'}**")
            st.markdown(f'<div class="why">{html.escape(q["explanation"])}</div>', unsafe_allow_html=True)

    if done == total:
        percent = round(100 * score / total)
        st.markdown(f'<div class="score">{score}/{total}</div>', unsafe_allow_html=True)
        verdict = ("Excellent work." if percent >= 80 else "Good effort. Review the ones you missed."
                   if percent >= 50 else "Keep going. Read the explanations, then try again.")
        st.markdown(f"<p style='text-align:center'>{percent}%. {verdict}</p>", unsafe_allow_html=True)
        if percent == 100:
            st.balloons()
        st.button("Retake this quiz", on_click=retake, width="stretch")


with st.sidebar:
    st.markdown("## ✨ StudyMate AI")
    st.caption("Your AI study partner")
    page = st.radio("Navigation", ["Workspace", "API status", "About"], label_visibility="collapsed")
    if state.history:
        st.divider()
        st.markdown("**Recent requests**")
        for item in state.history[:5]:
            st.caption(f"{item['mode']}: {item['question'][:60]}")

if page == "Workspace":
    hero("What are we learning today?", "Ask a question, paste your notes, or test yourself with a quiz.")
    with st.container(key="composer"):
        mode = st.segmented_control("Task", list(MODES), default="Explain simply",
                                    format_func=MODES.get) or "Explain simply"
        question = st.text_area("Topic or question", height=150, max_chars=8000,
                                placeholder="Example: How does photosynthesis work?")
        wants_quiz = mode == "Create quiz" or (
            mode == "Explain simply" and re.search(r"\b(quiz|mcqs?)\b", question, re.I))
        left, right = st.columns(2)
        level = left.selectbox("Level", ["Beginner", "Intermediate", "Advanced"])
        count = right.slider("Number of questions", 5, 10, 5) if wants_quiz else 5
        submit = st.button("Create quiz" if wants_quiz else "Generate answer",
                           type="primary", width="stretch")

    if submit:
        topic = question.strip()
        if len(topic) < 2:
            st.warning("Enter a topic or question first.")
        else:
            with st.spinner("Writing your quiz..." if wants_quiz else "Thinking..."):
                if wants_quiz:
                    data = call_api("/quiz", {"topic": topic, "num_questions": count, "level": level})
                else:
                    data = call_api("/ask", {"question": topic, "mode": mode, "level": level})
            if data:
                if wants_quiz:
                    state.quiz, state.checked, state.answer = {**data, "id": uuid.uuid4().hex}, {}, ""
                else:
                    state.answer, state.quiz = data["answer"], None
                state.history.insert(0, {"mode": "Create quiz" if wants_quiz else mode, "question": topic})

    if state.quiz:
        show_quiz()
    elif state.answer:
        with st.container(key="answer"):
            st.markdown(state.answer)
            st.download_button("Download as TXT", state.answer, "studymate_answer.txt", "text/plain")

elif page == "API status":
    hero("Connection check", "See whether the backend and Gemini key are ready.")
    st.code(API_URL)
    if st.button("Check API health", type="primary"):
        try:
            info = requests.get(f"{API_URL}/health", timeout=10)
            info.raise_for_status()
            info = info.json()
            if info["llm_configured"]:
                st.success(f"Ready. Model: {info['model']}")
            else:
                st.warning("Backend is running. Add GEMINI_API_KEY to the backend .env file.")
        except requests.exceptions.RequestException as e:
            st.error(f"Could not reach the backend: {e}")
    st.link_button("Open API documentation", f"{API_URL}/docs")

else:
    hero("About StudyMate", "A full-stack study assistant with a separate API and web app.")
    st.markdown("""
1. You enter a topic in **Streamlit**.
2. Streamlit sends it to **FastAPI** (`/ask` or `/quiz`).
3. **Pydantic** validates the request.
4. **Google Gemini** writes the answer or quiz.
5. Streamlit displays it and checks your quiz answers.
""")