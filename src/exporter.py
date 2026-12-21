"""Step 7: export the quiz as CSV, Excel, or PDF (with an answer key)."""
import io
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

COLUMNS = ["number", "type", "section", "question",
           "option_a", "option_b", "option_c", "option_d", "answer"]


def to_dataframe(questions: list[dict]) -> pd.DataFrame:
    rows = []
    for i, q in enumerate(questions, 1):
        opts = list(q["options"]) + [""] * (4 - len(q["options"]))
        rows.append({
            "number": i, "type": q["type"], "section": q["section"],
            "question": q["question"],
            "option_a": opts[0], "option_b": opts[1],
            "option_c": opts[2], "option_d": opts[3],
            "answer": q["answer"],
        })
    return pd.DataFrame(rows, columns=COLUMNS)


def to_csv_bytes(questions: list[dict]) -> bytes:
    return to_dataframe(questions).to_csv(index=False).encode("utf-8")


def to_excel_bytes(questions: list[dict]) -> bytes:
    buf = io.BytesIO()
    to_dataframe(questions).to_excel(buf, index=False, sheet_name="Quiz")
    return buf.getvalue()


def to_pdf_bytes(questions: list[dict], title: str = "Quiz") -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [Paragraph(escape(title), styles["Title"])]
    for i, q in enumerate(questions, 1):
        story.append(Paragraph(f"{i}. {escape(q['question'])}", styles["Normal"]))
        for j, opt in enumerate(q["options"]):
            story.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;{'ABCD'[j]}) {escape(opt)}",
                                   styles["Normal"]))
        story.append(Spacer(1, 8))
    story.append(PageBreak())
    story.append(Paragraph("Answer key", styles["Heading2"]))
    for i, q in enumerate(questions, 1):
        story.append(Paragraph(f"{i}. {escape(q['answer'])}", styles["Normal"]))
    doc.build(story)
    return buf.getvalue()
