# Quiz Generator from Course Notes

**Live app:** https://quiz-generator-dfx5ft4dnqyubvprc4pkey.streamlit.app/

Upload course notes (PDF, DOCX, or TXT) and get a quiz with an answer key. The app makes
MCQ, True/False, and fill-in-the-blank questions with rule-based templates. It works offline.
Quizzes export as CSV, Excel, or PDF, and you can take the quiz in the app with scoring.

## Setup (4 steps)

1. Install Python 3.10 or newer.
2. Clone the repository and open the folder: `cd quiz-generator`
3. Create and activate a virtual environment, then install the packages:
   `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
4. Start the app: `streamlit run app.py`

## Run the tests

    pytest

## How it works

| Step | Module | Job |
|---|---|---|
| 1 | `src/extractor.py` | Read PDF, DOCX, TXT |
| 2 | `src/cleaner.py`, `src/sectioner.py` | Remove page numbers; split by heading or size |
| 3 | `src/fact_finder.py` | Find definitions ("X is ...") and sentences of 6 to 35 words |
| 4 | `src/generator.py` | Build questions from templates; never repeat an answer |
| 5 | `src/distractors.py` | Pick wrong options close in length to the correct one |
| 6 | `src/scorer.py` | Grade answers in quiz mode |
| 7 | `src/exporter.py` | Write CSV, Excel, PDF (with answer key) |

## Limits (version 1)

- Scanned PDFs (no text layer) are not supported. OCR is out of scope.
- English notes only. Images and diagrams are ignored.
- Rule-based wording can read awkwardly. Version 2 can add an LLM API.

## Sample

`samples/notes_sample.txt` is a short biology sample. Try it first.
