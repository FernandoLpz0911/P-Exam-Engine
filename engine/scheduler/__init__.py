"""
FSRS spaced-repetition scheduler and concept-selection policy.

Modules
-------
fsrs_core   Pure-function FSRS math (retrievability, stability update).
store       CardState dataclass + SQLite persistence (get_or_create, save).
policy      next_concept() — picks the highest-priority concept using FSRS
            urgency weighted by DKT weakness and exam-weight tier.
mastery     Prerequisite-unlock logic (concept available once prereqs pass threshold).
retry       Short retry queue — replays the (kind, ask) of a missed problem before
            normal FSRS scheduling resumes.
"""
