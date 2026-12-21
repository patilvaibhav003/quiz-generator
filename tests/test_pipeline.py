import random
from pathlib import Path

import pandas as pd
import pytest

from src.cleaner import clean_text
from src.distractors import pick_distractors
from src.exporter import to_csv_bytes, to_dataframe, to_pdf_bytes
from src.extractor import extract_text
from src.fact_finder import find_definitions, split_sentences
from src.generator import build_question_bank, select_questions
from src.scorer import grade
from src.sectioner import split_sections

SAMPLE = Path(__file__).resolve().parents[1] / "samples" / "notes_sample.txt"


def test_extract_txt_reads_sample():
    text = extract_text(SAMPLE)
    assert "Mitochondria are the organelles" in text


def test_extract_rejects_unsupported_type(tmp_path):
    f = tmp_path / "notes.md"
    f.write_text("hi")
    with pytest.raises(ValueError):
        extract_text(f)


def test_cleaner_removes_page_numbers():
    raw = "Some text here.\nPage 2\n3\nMore text.\n\n\n\nEnd."
    cleaned = clean_text(raw)
    assert "Page 2" not in cleaned
    assert "\n3\n" not in f"\n{cleaned}\n"
    assert "\n\n\n" not in cleaned


def test_sectioner_uses_markdown_headings():
    text = "# Cells\n\nA cell is the basic unit of life.\n\n# Energy\n\nMitochondria produce energy."
    secs = split_sections(text)
    assert [s.title for s in secs] == ["Cells", "Energy"]
    assert "basic unit" in secs[0].text


def test_sectioner_keeps_all_text():
    text = clean_text(SAMPLE.read_text(encoding="utf-8"))
    joined = " ".join(s.text for s in split_sections(text))
    assert "Water is a liquid" in joined
    assert "Chlorophyll is the green pigment" in joined


def test_fact_finder_finds_definition():
    facts = find_definitions(["Water is a liquid at room temperature."])
    assert len(facts) == 1
    assert facts[0]["term"] == "Water"
    assert facts[0]["definition"].startswith("a liquid")


def test_fact_finder_skips_generic_subjects():
    assert find_definitions(["All living things are made of cells."]) == []


def test_fact_finder_skips_short_sentences():
    assert find_definitions(["Cells are small."]) == []


def test_split_sentences_strips_markdown_heading_marker():
    sents = split_sentences("# Cells\nA cell is small and round.")
    assert sents[0] == "Cells"
    assert "A cell is small and round." in sents


def test_distractors_are_unique_and_exclude_correct():
    correct = "a power station of the cell"
    cands = ["a power station of the cell", "the control center", "small structures",
             "the control center", "a green pigment"]
    picked = pick_distractors(correct, cands, 3, random.Random(1))
    assert correct not in picked
    assert len(picked) == len({p.lower() for p in picked}) == 3


def _sample_bank(seed=42):
    text = clean_text(SAMPLE.read_text(encoding="utf-8"))
    return build_question_bank(split_sections(text), seed=seed)


def test_generator_makes_enough_valid_questions():
    bank = _sample_bank()
    assert len(bank) >= 10
    for q in bank:
        assert q["question"].strip()
        assert all(o.strip() for o in q["options"])


def test_mcq_has_four_unique_options_and_one_correct():
    mcqs = [q for q in _sample_bank() if q["type"] == "MCQ"]
    assert mcqs, "expected at least one MCQ"
    for q in mcqs:
        assert len(q["options"]) == 4
        assert len(set(q["options"])) == 4
        assert q["key"] in "ABCD"
        correct_text = q["options"]["ABCD".index(q["key"])]
        assert q["answer"].endswith(correct_text)


def test_no_duplicate_answers_in_bank():
    bank = _sample_bank()
    fills = [q["answer"].lower() for q in bank if q["type"] == "Fill-in-the-blank"]
    assert len(fills) == len(set(fills))
    # True/False answers are always "True"/"False", so check the statements instead.
    statements = [q["question"].lower() for q in bank if q["type"] == "True/False"]
    assert len(statements) == len(set(statements))


def test_select_questions_respects_n_and_seed():
    bank = _sample_bank()
    a = select_questions(bank, 5, seed=7)
    b = select_questions(bank, 5, seed=7)
    assert len(a) == 5
    assert a == b


def test_grader_scores_correctly():
    quiz = [
        {"type": "MCQ", "options": ["x", "y", "z", "w"], "key": "B", "answer": "B) y"},
        {"type": "True/False", "options": ["True", "False"], "key": "B",
         "answer": "False"},
        {"type": "Fill-in-the-blank", "options": [], "key": "Mitochondria",
         "answer": "Mitochondria"},
    ]
    score, total, _ = grade(quiz, ["B) y", "B) False", "mitochondria"])
    assert (score, total) == (3, 3)
    score, _, _ = grade(quiz, ["A) x", None, ""])
    assert score == 0


def test_csv_export_has_expected_columns():
    quiz = [{"type": "MCQ", "section": "S", "question": "Q?",
             "options": ["a", "b", "c", "d"], "key": "A", "answer": "A) a"}]
    df = pd.read_csv(pd.io.common.BytesIO(to_csv_bytes(quiz)))
    assert list(df.columns) == ["number", "type", "section", "question",
                                "option_a", "option_b", "option_c", "option_d", "answer"]
    assert df.loc[0, "answer"] == "A) a"


def test_pdf_export_produces_pdf_bytes():
    data = to_pdf_bytes(_sample_bank()[:3], title="Test")
    assert data.startswith(b"%PDF")
