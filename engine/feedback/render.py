"""
Render a Solved object into a client-facing payload.
Steps are already formatted as strings; this module is a thin adapter.
"""
from __future__ import annotations

from engine.feedback.solve import Solved


def render_solution(solved: Solved) -> dict:
    """Convert Solved into the payload returned to the client."""
    return {
        "solution_steps": solved.steps,
        "answer": f"{solved.answer:.4f}" if not _is_nan(solved.answer) else "N/A",
        "intermediates": solved.intermediates,
    }


def _is_nan(v: float) -> bool:
    try:
        import math
        return math.isnan(v)
    except Exception:
        return False
