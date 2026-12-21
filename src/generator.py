"""Step 4: build questions from facts using rule-based templates (version 1)."""
import random
import re

from .distractors import pick_distractors
from .fact_finder import find_definitions, is_usable, split_sentences

QUESTION_TYPES = ("MCQ", "True/False", "Fill-in-the-blank")
LETTERS = "ABCD"


def _find_term(sentence: str, terms: list[str]) -> str | None:
    """Return the longest known term that appears in the sentence."""
    for term in sorted(terms, key=len, reverse=True):
        if re.search(rf"\b{re.escape(term)}\b", sentence, re.IGNORECASE):
            return term
    return None


def _definition_mcq(fact: dict, section: str, pool: list[dict],
                    rng: random.Random) -> dict | None:
    correct = fact["definition"]
    candidates = [
        f["definition"] for f in pool
        if f["term"].lower() != fact["term"].lower()
    ]
    distractors = pick_distractors(correct, candidates, 3, rng)
    if len(distractors) < 3:
        return None
    options = [correct] + distractors
    rng.shuffle(options)
    key = LETTERS[options.index(correct)]
    return {
        "type": "MCQ",
        "section": section,
        "question": f"What is {fact['term']}?",
        "options": options,
        "key": key,
        "answer": f"{key}) {correct}",
        "dedupe": fact["term"],
    }


def _fill_question(sentence: str, term: str, section: str) -> dict:
    blanked = re.sub(rf"\b{re.escape(term)}\b", "_____", sentence,
                     count=1, flags=re.IGNORECASE)
    return {
        "type": "Fill-in-the-blank",
        "section": section,
        "question": blanked,
        "options": [],
        "key": term,
        "answer": term,
        "dedupe": term,
    }


def _true_false_question(sentence: str, term: str, all_terms: list[str],
                         section: str, rng: random.Random) -> dict | None:
    make_false = rng.random() < 0.5
    statement, is_true = sentence, True
    if make_false:
        others = [t for t in all_terms
                  if t.lower() != term.lower()
                  and not re.search(rf"\b{re.escape(t)}\b", sentence, re.IGNORECASE)]
        if others:
            replacement = rng.choice(others)
            statement = re.sub(rf"\b{re.escape(term)}\b", replacement, sentence,
                               count=1, flags=re.IGNORECASE)
            is_true = False
    key = "A" if is_true else "B"
    return {
        "type": "True/False",
        "section": section,
        "question": statement,
        "options": ["True", "False"],
        "key": key,
        "answer": "True" if is_true else "False",
        "dedupe": statement,
    }


def build_question_bank(sections, types=QUESTION_TYPES, seed=None) -> list[dict]:
    """Build every question the notes can support. Never repeats an answer."""
    rng = random.Random(seed)
    prepared = []
    all_defs: list[dict] = []
    for sec in sections:
        sentences = split_sentences(sec.text)
        facts = find_definitions(sentences)
        prepared.append((sec, sentences, facts))
        all_defs.extend(facts)
    all_terms = list(dict.fromkeys(f["term"] for f in all_defs))

    bank: list[dict] = []
    used: set[str] = set()

    def add(q):
        if q is None:
            return
        k = q["dedupe"].strip().lower()
        if k in used:
            return
        used.add(k)
        bank.append(q)

    for sec, sentences, facts in prepared:
        if "MCQ" in types:
            for fact in facts:
                add(_definition_mcq(fact, sec.title, facts + all_defs, rng))
        for s in sentences:
            if not is_usable(s):
                continue
            term = _find_term(s, all_terms)
            if term is None:
                continue
            if "Fill-in-the-blank" in types:
                add(_fill_question(s, term, sec.title))
            if "True/False" in types:
                add(_true_false_question(s, term, all_terms, sec.title, rng))

    for q in bank:
        q.pop("dedupe", None)
    return bank


def select_questions(bank: list[dict], n: int, seed=None) -> list[dict]:
    rng = random.Random(seed)
    if n >= len(bank):
        picked = list(bank)
        rng.shuffle(picked)
        return picked
    return rng.sample(bank, n)
