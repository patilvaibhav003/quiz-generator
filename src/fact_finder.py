"""Step 3: find sentences and definitions ("X is ...") in the notes."""
import re

MIN_WORDS, MAX_WORDS = 6, 35
# Terms starting with these words are general statements, not named concepts.
GENERIC_STARTS = {"all", "the", "this", "these", "those", "it", "they", "he", "she",
                  "a", "an", "each", "some", "many", "most", "there", "we", "you", "i"}
DEF_RE = re.compile(
    r"^(?P<term>[A-Za-z][A-Za-z\s\-']{1,60}?)\s+(?:is|are|refers to|means)\s+(?P<definition>.+)$"
)


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    sentences = []
    for p in parts:
        p = re.sub(r"^#+\s*", "", p.strip())
        if p:
            sentences.append(p)
    return sentences


def word_count(s: str) -> int:
    return len(s.split())


def is_usable(s: str) -> bool:
    return MIN_WORDS <= word_count(s) <= MAX_WORDS


def find_definitions(sentences: list[str]) -> list[dict]:
    facts = []
    for s in sentences:
        if not is_usable(s):
            continue
        m = DEF_RE.match(s.rstrip(".!? "))
        if not m:
            continue
        term = m.group("term").strip()
        definition = m.group("definition").strip()
        if term.split()[0].lower() in GENERIC_STARTS:
            continue
        if len(term.split()) <= 4 and len(definition.split()) >= 2:
            facts.append({"term": term, "definition": definition, "sentence": s})
    return facts
