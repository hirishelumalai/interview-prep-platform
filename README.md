# Mockboard — AI Interview Preparation Platform

A Flask web application that lets a user practice interview questions across
multiple tracks (Software Engineering, Data Science, HR/Behavioral) and get
instant, explainable AI-style scoring on their typed answers — no external
API key required.

## Features

- User accounts with secure PBKDF2-HMAC-SHA256 password hashing (salted)
- Three practice tracks with a real question bank (13 questions with model
  answers and expected-concept keywords)
- Timed practice sessions (4 questions per session, 2-minute timer per
  question, auto-submits when time runs out)
- **Offline NLP scoring engine** (`nlp_engine.py`) — scores each answer out
  of 10 using a blend of:
  - keyword coverage against the concepts a strong answer should mention
  - cosine similarity (bag-of-words, computed from scratch) against a model answer
- Per-question feedback naming exactly which concepts were missed
- Dashboard with a per-track score ring and session history

## Why offline scoring instead of a real AI API?

Calling GPT/Claude for every answer would need an API key, cost money per
request, and stop working the moment the key is missing or the network is
down — a bad experience for a project a grader will actually try to run.
The scoring here is a small, from-scratch NLP pipeline (tokenising, stopword
removal, keyword matching, cosine similarity over term-frequency vectors)
that is fully explainable and always works offline. It's honest about being
a lighter-weight technique than a large language model, but it demonstrates
the same underlying idea — comparing an answer's content to what's expected
— in a way you can walk through line by line in a viva.

## Project structure

```
interview_prep/
├── app.py                 Flask routes and application entry point
├── database.py             SQLite schema + connection helper
├── security.py             Password hashing (PBKDF2-HMAC-SHA256)
├── nlp_engine.py            Answer scoring: keyword coverage + cosine similarity
├── questions_data.py       Seed question bank (13 questions, 3 categories)
├── requirements.txt
├── templates/               Jinja2 HTML templates
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── interview.html
│   └── results.html
└── static/
    └── style.css
```

## Database schema

- **users** — username, password hash + salt
- **questions** — category, question text, difficulty, keywords (JSON), sample answer
- **sessions** — one row per practice session (user, category, total score)
- **session_answers** — one row per answered question (answer text, score, feedback)

## Setup instructions

1. Install Python 3.8 or later.
2. Install the one dependency:
   ```
   pip install -r requirements.txt
   ```
3. Run the app:
   ```
   python app.py
   ```
4. Open **http://127.0.0.1:5000** in your browser.
5. Register an account, pick a track from the dashboard, and answer the
   four questions before the timer runs out on each one.

The SQLite database (`interview_prep.db`) and the question bank are created
automatically on first run — no separate database setup step is needed.

## How scoring works, in detail

For each question, `questions_data.py` stores a list of `keywords` (the
concepts a strong answer should touch on) and a short `sample_answer`.
When a user submits their answer, `nlp_engine.score_answer()`:

1. Rejects answers under 15 characters as too short to evaluate.
2. Computes **keyword coverage**: what fraction of the expected keywords
   appear in the answer text.
3. Computes **cosine similarity**: tokenises both the user's answer and the
   sample answer into bag-of-words term-frequency vectors (after removing
   common stopwords), then measures the cosine of the angle between them —
   a standard information-retrieval technique for comparing document similarity.
4. Combines the two signals (60% keyword coverage, 40% similarity) into a
   score out of 10, and generates feedback text naming any missing keywords.

## Possible extensions

- Swap the offline scorer for a real LLM API call (e.g. Anthropic's Claude)
  behind a feature flag, falling back to the offline scorer if no API key is set
- Voice input using the browser's Web Speech API, so answers are actually spoken
- Admin panel for instructors to add their own question banks
- Export a session's results as a PDF study report
