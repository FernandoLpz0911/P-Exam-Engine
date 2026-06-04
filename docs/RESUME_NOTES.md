# Résumé Notes

How to talk about this project on a résumé and in interviews. Bullets are written to be
**defensible** — only claim what the code actually does. Fill in metrics once you have
them; don't invent numbers.

## 1. One-line project title

> **Adaptive Exam-Prep Engine** — local-first intelligent tutoring system combining
> deep knowledge tracing, spaced-repetition scheduling, and a deterministic
> worked-solution feedback layer (no LLM).

## 2. Résumé bullets by stage

Pick the bullets that match what you've actually shipped. Update as phases land.

**After Phases 2–4 (FSRS + generator + deterministic feedback):**
- Built a local-first intelligent tutoring system (Python, FastAPI, SQLite) that schedules
  study with the FSRS spaced-repetition algorithm and generates unlimited exam problems
  with closed-form answers via SciPy.
- Designed a fully deterministic feedback layer — a worked-solution generator sharing one
  computation with the answer key, plus misconception-diagnostic distractors — delivering
  instant, always-correct explanations with no LLM, no inference latency, and no API cost.

**After Phase 5 (DKT):**
- Implemented Deep Knowledge Tracing (PyTorch LSTM) to model per-concept mastery from
  interaction sequences, achieving validation AUC of **\<fill in\>** and driving an adaptive
  next-concept policy that prioritizes weakest, highest-yield topics.
- Engineered a hybrid scheduler that blends rule-based FSRS decay with learned DKT
  predictions, avoiding the cold-start problem (FSRS from day one, DKT once data accrues).

**After Phases 6–7 (UI + validation):**
- Shipped a TypeScript/React dashboard visualizing per-concept retention, weakness
  heatmaps, and a calibrated exam-readiness score; validated the full system by using it
  as the primary study tool to pass SOA Exam P.
- Ran an ablation (FSRS-only vs FSRS+DKT concept selection) demonstrating **\<fill in\>**
  improvement in practice-exam score trajectory.

> Keep to 2–4 bullets total on the résumé. Lead with the DKT + hybrid-scheduler bullet.

## 3. The skills, explicitly demonstrated

| Skill | What you can point to |
|---|---|
| PyTorch | DKT LSTM: model, training loop, AUC eval, checkpointing, inference |
| NumPy | FSRS update math, parameter sampling, vectorized analytics |
| pandas | interaction-log → training frames, session/readiness stats |
| matplotlib | retention curves, weakness heatmap, readiness-over-time charts |
| SciPy | closed-form distribution answers + worked-solution computation |
| Deterministic feedback | worked-solution generator + misconception-diagnostic distractors |
| TypeScript | React study UI + dashboard; typed API client |
| Node.js | Express BFF (sessions/persistence) when multi-user |
| HuggingFace | (optional, Phase 7) `sentence-transformers` for non-generative note retrieval |
| Systems | FastAPI service, SQLite schema design, reproducible problem generation |
| ML research | implementing a published model (DKT) and running an ablation |

## 4. Interview talking points

1. **"Why no LLM at all?"**
   The domain is finite and computational: every answer has a closed form. So problems,
   answers, *and* explanations are all computed in Python — the worked-solution generator
   shares one computation with the answer key, and distractors are keyed to specific
   misconceptions so a wrong choice is self-diagnosing. A local LLM would be slower, would
   contend for VRAM with DKT, and could produce an incorrect worked example.

2. **"Why two learning models (FSRS + DKT)?"**
   FSRS is rule-based and works on interaction one (no cold start) but is per-card with no
   cross-concept transfer. DKT learns transfer and predicts next-item correctness but needs
   data. The hybrid uses FSRS for *when to review* and DKT for *what to study next*.

3. **"How do you generate infinite problems without an answer bank?"**
   Parameterized generators sample within ranges and compute closed-form answers;
   distractors are keyed to specific misconceptions, so a wrong choice is diagnostic and
   feeds targeted feedback. Every problem is reproducible from `(kind, ask, params, seed)`.

4. **"How do you know it works?"**
   The readiness score is calibrated against real SOA sample-exam scores, and the whole
   study history is logged, enabling a before/after comparison and an ablation —
   culminating in the actual exam result.

5. **"What were the constraints?"**
   6 GB consumer GPU (GTX 1660 Super), local-only, no paid APIs. Drove the fully
   deterministic architecture and a small LSTM for DKT — the GPU is dedicated to
   training, not inference.

## 5. Framing for the actuarial track specifically

This project doubles as evidence for both career paths:
- **Software/ML roles:** a full-stack ML system with a published-model implementation.
- **Actuarial track:** concrete, demonstrated mastery of the entire Exam P probability
  syllabus (you built the concept graph and every generator) plus the credential itself.

The honest, strongest pitch: *"I built the tool that taught me the material, and the
credential is the validation that it worked."*
