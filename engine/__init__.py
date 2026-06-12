"""
Exam-prep engine — Python backend for the SOA Exam P study tool.

Sub-packages
------------
generation  Algorithmic problem generators with deterministic correct answers.
feedback    Worked-solution generator and misconception notes (no LLM).
scheduler   FSRS spaced-repetition scheduler and concept-selection policy.
tracing     Deep Knowledge Tracing (PyTorch LSTM) — optional DKT layer.
analytics   Readiness scoring, charts, and ablation study.
db          SQLite data-access layer (schema init, DAO, connection pool).
"""
