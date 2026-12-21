"""Step 2a: remove page numbers and extra whitespace."""
import re

# A line that is only a page number, e.g. "12", "Page 12", "Page 12 of 40".
PAGE_NUMBER_RE = re.compile(r"^\s*(page\s+)?\d+(\s+of\s+\d+)?\s*$", re.IGNORECASE)


def clean_text(text: str) -> str:
    kept = []
    for line in text.splitlines():
        if PAGE_NUMBER_RE.match(line):
            continue
        kept.append(re.sub(r"[ \t]+", " ", line).strip())
    cleaned = "\n".join(kept)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()
