"""Runtime configuration — all values overridable via environment variables."""
import os

TARGET_RETENTION: float = float(os.getenv("TARGET_RETENTION", "0.9"))
MASTERY_STABILITY_DAYS: float = float(os.getenv("MASTERY_STABILITY_DAYS", "21.0"))
MASTERY_MIN_REPS: int = int(os.getenv("MASTERY_MIN_REPS", "3"))
DKT_MIN_INTERACTIONS: int = int(os.getenv("DKT_MIN_INTERACTIONS", "300"))
DKT_MIN_AUC: float = float(os.getenv("DKT_MIN_AUC", "0.70"))

# Target exam date (ISO yyyy-mm-dd). Drives time-boxed retention and the
# readiness projection. Unset → retention stays flat at TARGET_RETENTION.
EXAM_DATE: str | None = os.getenv("EXAM_DATE") or None

# Time-boxed retention: far from the exam, a lower target retention lengthens
# intervals so more of the syllabus is covered per unit time (breadth). As the
# exam nears, retention rises so learned material is consolidated rather than
# relearned. Retention ramps linearly from FAR to NEAR over the final
# RETENTION_RAMP_DAYS before the exam.
RETENTION_FAR: float = float(os.getenv("RETENTION_FAR", "0.85"))
RETENTION_NEAR: float = float(os.getenv("RETENTION_NEAR", "0.95"))
RETENTION_RAMP_DAYS: float = float(os.getenv("RETENTION_RAMP_DAYS", "30"))

# Early reinforcement: cap the FSRS-scheduled interval to 1 day for the first
# N reviews of any concept. Prevents "Easy" ratings from pushing new procedural
# skills to 8+ day gaps before the skill is actually encoded.
EARLY_REINFORCEMENT_REPS: int = int(os.getenv("EARLY_REINFORCEMENT_REPS", "7"))

# Prerequisite warmth: when routing, prefer concepts whose prerequisites were
# reviewed within this many days (dependency chain stays coherent in memory).
PREREQUISITE_WARMTH_DAYS: int = int(os.getenv("PREREQUISITE_WARMTH_DAYS", "3"))

# Difficulty ladder: reps thresholds for unlocking medium (tier 2) and hard
# (tier 3) problem types within a concept. Below tier2: easy only. Between
# tier2 and tier3: easy + medium. At or above tier3: all difficulty levels.
DIFFICULTY_TIER2_REPS: int = int(os.getenv("DIFFICULTY_TIER2_REPS", "3"))
DIFFICULTY_TIER3_REPS: int = int(os.getenv("DIFFICULTY_TIER3_REPS", "6"))

# Accuracy brake on the difficulty ladder: a concept must answer at least
# DIFFICULTY_MIN_ACCURACY correct over its last DIFFICULTY_ACCURACY_WINDOW
# answered problems before the reps-based tier ceiling is granted in full;
# otherwise the ceiling is held one tier lower.
DIFFICULTY_MIN_ACCURACY: float = float(os.getenv("DIFFICULTY_MIN_ACCURACY", "0.6"))
DIFFICULTY_ACCURACY_WINDOW: int = int(os.getenv("DIFFICULTY_ACCURACY_WINDOW", "10"))

# Readiness calibration: how many logged sample exams (with a recorded readiness
# prediction) are needed before the raw readiness score is linearly remapped onto
# observed exam outcomes. Below this, the raw score is shown uncalibrated.
READINESS_MIN_CALIBRATION_POINTS: int = int(
    os.getenv("READINESS_MIN_CALIBRATION_POINTS", "3")
)

# Readiness fraction treated as exam-ready (SOA Exam P pass proxy), and the daily
# budget of brand-new concepts to introduce so the frontier is paced, not dumped.
PASS_READINESS: float = float(os.getenv("PASS_READINESS", "0.70"))
NEW_CONCEPTS_PER_DAY: int = int(os.getenv("NEW_CONCEPTS_PER_DAY", "5"))
