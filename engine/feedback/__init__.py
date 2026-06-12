"""
Deterministic feedback system — no LLM involved.

Three modules work together:
  solve.py          Re-computes the problem using the same math as the generator
                    and returns step-by-step solution text.
  misconceptions.py Maps (kind, ask, user_answer) to a short misconception note.
  compose.py        Combines solve + misconceptions into the full feedback dict
                    {note, solution_steps} returned by the /answer endpoint.
"""
