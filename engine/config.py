"""Runtime configuration — all values overridable via environment variables."""
import os

TARGET_RETENTION: float = float(os.getenv("TARGET_RETENTION", "0.9"))
MASTERY_STABILITY_DAYS: float = float(os.getenv("MASTERY_STABILITY_DAYS", "21.0"))
MASTERY_MIN_REPS: int = int(os.getenv("MASTERY_MIN_REPS", "3"))
DKT_MIN_INTERACTIONS: int = int(os.getenv("DKT_MIN_INTERACTIONS", "300"))
DKT_MIN_AUC: float = float(os.getenv("DKT_MIN_AUC", "0.70"))
