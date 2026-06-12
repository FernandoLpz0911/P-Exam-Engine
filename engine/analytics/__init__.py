"""
Analytics: readiness scoring, charts, and ablation study.

Modules
-------
readiness  compute_readiness() returns a 0-1 score weighted by exam-weight tier
           and DKT predictions when available. Also persists snapshots.
charts     PNG chart generators (readiness timeline, category mastery, etc.).
ablation   Offline ablation comparing FSRS-only vs DKT-hybrid accuracy curves.
"""
