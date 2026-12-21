"""Step 2b: split notes into sections by heading, or by size when no headings exist."""
import re
from dataclasses import dataclass

MD_HEADING_RE = re.compile(r"^#{1,6}\s+(.+)$")


@dataclass
class Section:
    title: str
    text: str


def _is_plain_heading(line: str, prev_blank: bool, next_blank: bool) -> bool:
    """A short line on its own, with no end punctuation, is treated as a heading."""
    s = line.strip()
    words = s.split()
    return (
        prev_blank
        and next_blank
        and 1 <= len(words) <= 8
        and s[-1] not in ".?!:;,"
        and s[0].isupper()
    )


def _chunk(text: str, max_words: int) -> list[str]:
    words = text.split()
    return [" ".join(words[i : i + max_words]) for i in range(0, len(words), max_words)]


def split_sections(text: str, max_words: int = 300,
                   default_title: str = "Introduction") -> list[Section]:
    lines = text.splitlines()
    sections: list[Section] = []
    title = default_title
    buf: list[str] = []

    def flush():
        body = "\n".join(buf).strip()
        if body:
            sections.append(Section(title, body))

    for i, line in enumerate(lines):
        md = MD_HEADING_RE.match(line)
        if md:
            flush()
            buf = []
            title = md.group(1).strip()
            continue
        prev_blank = i == 0 or not lines[i - 1].strip()
        next_blank = i + 1 >= len(lines) or not lines[i + 1].strip()
        if _is_plain_heading(line, prev_blank, next_blank):
            # Keep the heading line in the body so no sentence is lost.
            flush()
            buf = [line]
            title = line.strip()
            continue
        buf.append(line)
    flush()

    result: list[Section] = []
    for sec in sections:
        if len(sec.text.split()) > max_words * 1.5:
            for n, part in enumerate(_chunk(sec.text, max_words), 1):
                result.append(Section(f"{sec.title} (part {n})", part))
        else:
            result.append(sec)
    return result
