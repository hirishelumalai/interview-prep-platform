"""
app.py
------
AI Interview Preparation Platform — Flask application.

Run with:
    python app.py

Then open http://127.0.0.1:5000 in a browser.
"""

import json
import random
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, session, flash

import database
import security
from nlp_engine import score_answer
from questions_data import category_list, slugify, category_from_slug

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-this-in-production"  # fine for a college project demo

QUESTIONS_PER_SESSION = 4


# ---------------------------------------------------------------------------
# Auth helpers
# ---------------------------------------------------------------------------

def current_user():
    if "user_id" not in session:
        return None
    conn = database.get_connection()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    conn.close()
    return dict(row) if row else None


def login_required(view):
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    wrapped.__name__ = view.__name__
    return wrapped


# ---------------------------------------------------------------------------
# Auth routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")

        if not username or not password:
            flash("Username and password are required.", "error")
        elif password != confirm:
            flash("Passwords do not match.", "error")
        elif len(password) < 6:
            flash("Password must be at least 6 characters.", "error")
        else:
            conn = database.get_connection()
            existing = conn.execute("SELECT 1 FROM users WHERE username = ?", (username,)).fetchone()
            if existing:
                flash("That username is already taken.", "error")
                conn.close()
            else:
                pwd_hash, salt = security.hash_password(password)
                conn.execute(
                    "INSERT INTO users (username, password_hash, salt, created_at) VALUES (?, ?, ?, ?)",
                    (username, pwd_hash, salt, datetime.now().isoformat())
                )
                conn.commit()
                conn.close()
                flash("Account created! Please log in.", "success")
                return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = database.get_connection()
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        conn.close()

        if user and security.verify_password(user["password_hash"], user["salt"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    conn = database.get_connection()

    past_sessions = conn.execute(
        "SELECT * FROM sessions WHERE user_id = ? AND completed_at IS NOT NULL "
        "ORDER BY completed_at DESC LIMIT 5",
        (user["id"],)
    ).fetchall()

    # Average score per category, to highlight weak areas.
    category_stats = conn.execute(
        "SELECT category, AVG(total_score * 1.0 / max_score) * 100 AS avg_pct, COUNT(*) AS attempts "
        "FROM sessions WHERE user_id = ? AND completed_at IS NOT NULL GROUP BY category",
        (user["id"],)
    ).fetchall()
    conn.close()

    return render_template(
        "dashboard.html",
        user=user,
        categories=category_list(),
        slugify=slugify,
        past_sessions=[dict(r) for r in past_sessions],
        category_stats=[dict(r) for r in category_stats]
    )


# ---------------------------------------------------------------------------
# Interview session flow
# ---------------------------------------------------------------------------

@app.route("/interview/start/<slug>")
@login_required
def start_interview(slug):
    category = category_from_slug(slug)
    if category is None:
        flash("Unknown category.", "error")
        return redirect(url_for("dashboard"))

    conn = database.get_connection()
    all_questions = conn.execute(
        "SELECT id FROM questions WHERE category = ?", (category,)
    ).fetchall()

    if not all_questions:
        conn.close()
        flash("No questions found for that category.", "error")
        return redirect(url_for("dashboard"))

    question_ids = [r["id"] for r in all_questions]
    random.shuffle(question_ids)
    selected_ids = question_ids[:QUESTIONS_PER_SESSION]

    cur = conn.execute(
        "INSERT INTO sessions (user_id, category, started_at) VALUES (?, ?, ?)",
        (session["user_id"], category, datetime.now().isoformat())
    )
    conn.commit()
    session_id = cur.lastrowid
    conn.close()

    session[f"session_{session_id}_queue"] = selected_ids
    session[f"session_{session_id}_index"] = 0

    return redirect(url_for("interview_question", session_id=session_id))


@app.route("/interview/<int:session_id>/question", methods=["GET", "POST"])
@login_required
def interview_question(session_id):
    queue_key, index_key = f"session_{session_id}_queue", f"session_{session_id}_index"
    if queue_key not in session:
        flash("That interview session has expired.", "error")
        return redirect(url_for("dashboard"))

    queue = session[queue_key]
    index = session[index_key]

    conn = database.get_connection()

    if request.method == "POST":
        question_id = queue[index]
        question = conn.execute("SELECT * FROM questions WHERE id = ?", (question_id,)).fetchone()
        user_answer = request.form.get("answer", "")

        result = score_answer(user_answer, json.loads(question["keywords_json"]), question["sample_answer"])

        conn.execute(
            "INSERT INTO session_answers (session_id, question_id, user_answer, score, feedback, "
            "missing_keywords, answered_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (session_id, question_id, user_answer, result["score"], result["feedback"],
             ", ".join(result["missing_keywords"]), datetime.now().isoformat())
        )
        conn.commit()

        index += 1
        session[index_key] = index

        if index >= len(queue):
            total = conn.execute(
                "SELECT SUM(score) AS s FROM session_answers WHERE session_id = ?", (session_id,)
            ).fetchone()["s"] or 0
            conn.execute(
                "UPDATE sessions SET completed_at = ?, total_score = ?, max_score = ? WHERE id = ?",
                (datetime.now().isoformat(), total, len(queue) * 10, session_id)
            )
            conn.commit()
            conn.close()
            return redirect(url_for("interview_results", session_id=session_id))

        conn.close()
        return redirect(url_for("interview_question", session_id=session_id))

    # GET: show the current question
    question_id = queue[index]
    question = conn.execute("SELECT * FROM questions WHERE id = ?", (question_id,)).fetchone()
    conn.close()

    return render_template(
        "interview.html",
        question=dict(question),
        current_number=index + 1,
        total_questions=len(queue),
        session_id=session_id
    )


@app.route("/interview/<int:session_id>/results")
@login_required
def interview_results(session_id):
    conn = database.get_connection()
    interview_session = conn.execute("SELECT * FROM sessions WHERE id = ?", (session_id,)).fetchone()
    answers = conn.execute(
        "SELECT sa.*, q.question_text FROM session_answers sa "
        "JOIN questions q ON q.id = sa.question_id WHERE sa.session_id = ?",
        (session_id,)
    ).fetchall()
    conn.close()

    return render_template(
        "results.html",
        interview_session=dict(interview_session),
        answers=[dict(r) for r in answers]
    )


if __name__ == "__main__":
    database.init_db()
    app.run(debug=False)
