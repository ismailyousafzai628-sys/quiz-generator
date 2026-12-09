import json
import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

st.set_page_config(page_title="Quiz Generator", page_icon="📝", layout="centered")
st.title("📝 Quiz Generator")
st.caption("Powered by Groq API (`llama-3.3-70b-versatile`)")

api_key = os.getenv("GROQ_API_KEY") or st.text_input(
    "Enter your Groq API Key", type="password", help="Get a key from console.groq.com"
)

if not api_key:
    st.info("Enter your Groq API key above or set `GROQ_API_KEY` in a `.env` file to start.")
    st.stop()

client = Groq(api_key=api_key)

topic = st.text_input("Quiz Topic", placeholder="e.g., World Geography, Python Basics")
num_questions = st.slider("Number of Questions", min_value=1, max_value=10, value=5)
difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])

if st.button("Generate Quiz", type="primary"):
    if not topic.strip():
        st.warning("Please enter a quiz topic.")
    else:
        prompt = (
            f"Create a {difficulty} multiple-choice quiz about '{topic}' with {num_questions} questions. "
            "Return ONLY valid JSON with this structure:\n"
            '{"questions": [{"question": "...", "options": ["A) ...", "B) ...", "C) ...", "D) ..."], '
            '"answer": "A) ...", "explanation": "..."}]}'
        )
        with st.spinner("Generating quiz..."):
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "You are a helpful quiz generator that outputs strict JSON."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.6,
                response_format={"type": "json_object"},
            )
            raw_content = response.choices[0].message.content
            try:
                data = json.loads(raw_content)
                st.session_state["quiz_data"] = data.get("questions", [])
            except json.JSONDecodeError:
                st.error("Could not parse model output as JSON. Try generating again.")

if "quiz_data" in st.session_state and st.session_state["quiz_data"]:
    questions = st.session_state["quiz_data"]
    score = 0

    for idx, q in enumerate(questions, start=1):
        st.subheader(f"Q{idx}. {q['question']}")
        user_choice = st.radio(
            "Select an answer:",
            q["options"],
            key=f"q_{idx}",
            index=None,
        )
        if user_choice:
            if user_choice == q["answer"]:
                st.success("Correct!")
                score += 1
            else:
                st.error(f"Incorrect. Correct answer: {q['answer']}")
            if q.get("explanation"):
                st.caption(f"Explanation: {q['explanation']}")
        st.divider()

    st.metric("Current Score", f"{score} / {len(questions)}")