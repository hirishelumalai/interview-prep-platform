"""
database.py
-----------
SQLite schema and helper functions for the AI Interview Preparation Platform.
"""

import sqlite3
import os
import json
from datetime import datetime

from questions_data import QUESTIONS

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "interview_prep.db")


def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    username        TEXT UNIQUE NOT NULL,
    password_hash   TEXT NOT NULL,
    salt            TEXT NOT NULL,
    created_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS questions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    category        TEXT NOT NULL,
    question_text   TEXT NOT NULL,
    difficulty      TEXT NOT NULL,
    keywords_json   TEXT NOT NULL,
    sample_answer   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users(id),
    category        TEXT NOT NULL,
    started_at      TEXT NOT NULL,
    completed_at    TEXT,
    total_score     REAL,
    max_score       REAL
);

CREATE TABLE IF NOT EXISTS session_answers (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id      INTEGER NOT NULL REFERENCES sessions(id),
    question_id     INTEGER NOT NULL REFERENCES questions(id),
    user_answer     TEXT NOT NULL,
    score           REAL NOT NULL,
    feedback        TEXT NOT NULL,
    missing_keywords TEXT,
    answered_at     TEXT NOT NULL
);
"""


def init_db():
    conn = get_connection()
    conn.executescript(SCHEMA)
    conn.commit()

    # Seed the question bank only if it's empty, so re-running the app doesn't duplicate rows.
    count = conn.execute("SELECT COUNT(*) AS c FROM questions").fetchone()["c"]
    if count == 0:
        for q in QUESTIONS:
            conn.execute(
                "INSERT INTO questions (category, question_text, difficulty, keywords_json, sample_answer) "
                "VALUES (?, ?, ?, ?, ?)",
                (q["category"], q["question_text"], q["difficulty"],
                 json.dumps(q["keywords"]), q["sample_answer"])
            )
        conn.commit()
    conn.close()
