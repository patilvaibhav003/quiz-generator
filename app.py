"""Streamlit interface: upload notes, generate a quiz, take it, and export it.

Run from the project folder:  streamlit run app.py
"""
import os
import tempfile
from pathlib import Path

import streamlit as st

from src.cleaner import clean_text
from src.exporter import to_csv_bytes, to_excel_bytes, to_pdf_bytes
from src.extractor import extract_text
from src.generator import QUESTION_TYPES, build_question_bank, select_questions
from src.scorer import grade
from src.sectioner import split_sections

MAX_FILES = 10

st.set_page_config(page_title="Quiz Generator", layout="wide")
st.title("Quiz Generator from Course Notes")

uploads = st.file_uploader(
    f"Upload notes (PDF, DOCX or TXT, up to {MAX_FILES} files)",
    type=["pdf", "docx", "txt"],
    accept_multiple_files=True,
)
col1, col2, col3 = st.columns(3)
n_questions = col1.number_input("Number of questions", min_value=1, max_value=100, value=10)
types = col2.multiselect("Question types", list(QUESTION_TYPES), default=list(QUESTION_TYPES))
seed = col3.number_input("Random seed (same seed = same quiz)", value=42, step=1)

if st.button("Generate quiz", type="primary"):
    if not uploads:
        st.warning("Upload at least one notes file first.")
    elif len(uploads) > MAX_FILES:
        st.error(f"Please upload at most {MAX_FILES} files.")
    elif not types:
        st.warning("Choose at least one question type.")
    else:
        sections = []
        for f in uploads:
            suffix = Path(f.name).suffix.lower()
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(f.getbuffer())
                tmp_path = tmp.name
            try:
                text = clean_text(extract_text(tmp_path))
                sections += split_sections(text)
            except ValueError as e:
                st.error(f"{f.name}: {e}")
            finally:
                os.unlink(tmp_path)

        if sections:
            bank = build_question_bank(sections, types=types, seed=seed)
            if not bank:
                st.error("No usable questions found. The notes need sentences such as "
                         "'Photosynthesis is the process...' for definition questions.")
                st.session_state.pop("quiz", None)
            else:
                quiz = select_questions(bank, int(n_questions), seed=seed)
                st.session_state["quiz"] = quiz
                st.session_state["title"] = Path(uploads[0].name).stem
                st.success(f"Built {len(quiz)} questions from {len(bank)} possible.")

quiz = st.session_state.get("quiz")
if quiz:
    st.divider()
    st.subheader("Take the quiz")
    with st.form("quiz_form"):
        for i, q in enumerate(quiz, 1):
            st.markdown(f"**{i}. {q['question']}**  \n*{q['type']} · {q['section']}*")
            if q["options"]:
                labels = [f"{'ABCD'[j]}) {o}" for j, o in enumerate(q["options"])]
                st.radio("Your answer", labels, key=f"q{i}", index=None,
                         label_visibility="collapsed")
            else:
                st.text_input("Your answer", key=f"q{i}", label_visibility="collapsed")
        submitted = st.form_submit_button("Check answers")

    if submitted:
        responses = [st.session_state.get(f"q{i}") for i in range(1, len(quiz) + 1)]
        score, total, details = grade(quiz, responses)
        st.success(f"Score: {score} / {total}")
        for i, d in enumerate(details, 1):
            if d["correct"]:
                st.write(f"{i}. Correct")
            else:
                st.write(f"{i}. Incorrect. Answer: {d['answer']}")

    st.divider()
    st.subheader("Export")
    title = st.session_state.get("title", "Quiz")
    c1, c2, c3 = st.columns(3)
    c1.download_button("Download CSV", to_csv_bytes(quiz), "quiz.csv", "text/csv")
    c2.download_button(
        "Download Excel", to_excel_bytes(quiz), "quiz.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    c3.download_button("Download PDF (with answer key)", to_pdf_bytes(quiz, title),
                       "quiz.pdf", "application/pdf")
