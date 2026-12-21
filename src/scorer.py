"""Quiz mode: grade the user's answers."""


def grade(questions: list[dict], responses: list) -> tuple[int, int, list[dict]]:
    """Return (score, total, details). responses[i] is the user's answer to questions[i].

    For MCQ and True/False the response is an option label such as "B) text".
    For fill-in-the-blank it is free text. A missing answer counts as wrong.
    """
    score = 0
    details = []
    for q, resp in zip(questions, responses):
        if q["options"]:
            chosen = resp[0].upper() if resp else None
            ok = chosen == q["key"]
        else:
            ok = bool(resp) and resp.strip().lower() == q["key"].strip().lower()
        score += int(ok)
        details.append({"correct": ok, "your_answer": resp, "answer": q["answer"]})
    return score, len(questions), details
