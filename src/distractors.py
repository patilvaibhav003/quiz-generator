"""Wrong answers for MCQs: plausible, unique, and close in length to the correct answer."""
import random


def pick_distractors(correct: str, candidates: list[str], k: int = 3,
                     rng: random.Random | None = None) -> list[str]:
    rng = rng or random.Random()
    target_len = len(correct.split())
    seen = {correct.strip().lower()}
    pool = []
    for c in candidates:
        key = c.strip().lower()
        if key in seen:
            continue
        seen.add(key)
        pool.append(c)
    rng.shuffle(pool)
    pool.sort(key=lambda c: abs(len(c.split()) - target_len))
    return pool[:k]
