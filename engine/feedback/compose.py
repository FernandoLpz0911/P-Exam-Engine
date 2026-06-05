"""
Compose full feedback from (problem_kind, ask, params, user_answer, is_correct).
Returns {note, solution_steps} — note is None when the answer is correct.
"""
from __future__ import annotations

from engine.feedback.misconceptions import get_note, identify_tag
from engine.feedback.solve import solve


def compose_feedback(
    kind: str,
    ask: str,
    params: dict,
    user_answer: str,
    is_correct: bool | None,
) -> dict:
    """
    Build feedback for one answered problem.

    Returns:
        note           - misconception note (str) if wrong, else None
        solution_steps - list of step strings (always present)
    """
    solved = solve(kind, ask, params)
    steps = solved.steps

    note: str | None = None
    if is_correct is False:
        try:
            user_val = float(user_answer)
        except (ValueError, TypeError):
            user_val = float("nan")

        tag = identify_tag(kind, ask, params, user_val, solved.answer)
        note = get_note(tag)

    return {"note": note, "solution_steps": steps}
