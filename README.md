# Exam P Engine

[![CI](https://github.com/FernandoLpz0911/P-Exam-Engine/actions/workflows/ci.yml/badge.svg)](https://github.com/FernandoLpz0911/P-Exam-Engine/actions/workflows/ci.yml)

Practice tool for the SOA Exam P (Probability). It picks a topic, writes a new problem, grades the
answer, shows the worked solution, and schedules the next review.

This was the first version. The same idea now covers several courses in
[StudyEngine](https://github.com/FernandoLpz0911/StudyEngine), and new work happens there.

![A practice question with four answer choices](docs/screenshot.png)

## How it works

1. Pick a topic. 44 topics are linked by prerequisites. FSRS, a spaced repetition algorithm,
   estimates which ones you are about to forget. Those come first, weighted by how much they count
   on the exam.
2. Write a problem. A seeded generator draws the numbers and computes the answer with SciPy or a
   closed-form formula, so any problem can be rebuilt from its seed.
3. Grade and explain. The worked solution is built from the same numbers. Wrong choices stand for
   specific mistakes, such as reporting the standard deviation instead of the variance, and the
   feedback names the mistake.
4. Update. The answer sets the next review date. A missed question type comes back within a few
   questions.

New topics start with an attempt before the theory is shown. Harder question types unlock after 3 and
6 reviews of a topic.

The mock exam has 30 questions in 3 hours, split by the topic ranges in the January 2027 syllabus.

After 300 logged answers, a small PyTorch LSTM (deep knowledge tracing) can be trained to predict
which topics you would get wrong. It changes the topic order only if its validation AUC reaches 0.70.

## Run it

Needs Python 3.12 or newer and Node 18 or newer.

```bash
git clone https://github.com/FernandoLpz0911/P-Exam-Engine.git
cd P-Exam-Engine
make install                          # creates .venv and installs the CUDA build of PyTorch
(cd frontend && npm install)
make seed                             # builds data/app.db
make dev                              # API on :8000, app on http://localhost:5173
```

Without an NVIDIA GPU, install the CPU build of PyTorch instead. Training takes seconds either way.
Everything runs on your machine.

## Tests

```bash
make test
make lint
```

The tests check generated answers against independent calculations, and check that the worked solution
for each question type ends on the graded answer.

## Layout

- `engine/generation/`: Question generators
- `engine/feedback/`: Worked solutions and notes on common mistakes
- `engine/scheduler/`: FSRS scheduling and the choice of the next topic
- `engine/tracing/`: Knowledge tracing model and training
- `engine/analytics/`: Readiness score, charts, and a comparison of the two topic pickers
- `data/`: Topics, prerequisites and theory notes
- `frontend/`: React and TypeScript app

## License

[MIT](LICENSE)
