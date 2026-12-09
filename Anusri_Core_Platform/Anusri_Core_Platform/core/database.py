import hashlib
import os
import secrets
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "contenthub.db"


def _connect():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=20)
    connection.row_factory = sqlite3.Row
    return connection


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    hashed = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310000)
    return salt.hex(), hashed.hex()


def init_db():
    with _connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_salt TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            task TEXT NOT NULL,
            source TEXT NOT NULL,
            result TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            quiz_name TEXT NOT NULL,
            total_questions INTEGER NOT NULL,
            correct_answers INTEGER NOT NULL,
            percentage REAL NOT NULL,
            time_taken_seconds INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS user_activity (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            activity TEXT NOT NULL,
            seconds INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        )""")


def register_user(name, email, password):
    name = name.strip()
    email = email.strip().lower()
    if not name or not email or not password:
        return False, "Please fill in all fields."
    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        return False, "Enter a valid email address."
    if len(password) < 8:
        return False, "Password must contain at least 8 characters."
    salt, password_hash = _hash_password(password)
    try:
        with _connect() as conn:
            conn.execute(
                "INSERT INTO users (name, email, password_salt, password_hash, created_at) VALUES (?, ?, ?, ?, ?)",
                (name, email, salt, password_hash, _now()),
            )
        return True, "Account created. Please log in."
    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."


def authenticate_user(email, password):
    with _connect() as conn:
        user = conn.execute(
            "SELECT id, name, email, password_salt, password_hash FROM users WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()
    if not user:
        return None
    salt = bytes.fromhex(user["password_salt"])
    _, candidate_hash = _hash_password(password, salt)
    if not secrets.compare_digest(candidate_hash, user["password_hash"]):
        return None
    return {"id": user["id"], "name": user["name"], "email": user["email"]}


def log_activity(user_id, activity, seconds=0):
    with _connect() as conn:
        conn.execute(
            "INSERT INTO user_activity (user_id, activity, seconds, created_at) VALUES (?, ?, ?, ?)",
            (user_id, activity, max(0, int(seconds)), _now()),
        )


def save_history(user_id, task, source, result):
    with _connect() as conn:
        cursor = conn.execute(
            "INSERT INTO history (user_id, task, source, result, created_at) VALUES (?, ?, ?, ?, ?)",
            (user_id, task, source, result, _now()),
        )
        return cursor.lastrowid


def get_history(user_id, limit=100):
    with _connect() as conn:
        rows = conn.execute(
            "SELECT id, task, source, result, created_at FROM history WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, int(limit)),
        ).fetchall()
    return [dict(row) for row in rows]


def save_quiz_result(user_id, quiz_name, total, correct, time_taken_seconds=0):
    total = max(1, int(total))
    correct = max(0, min(int(correct), total))
    percentage = round((correct / total) * 100, 2)
    with _connect() as conn:
        conn.execute(
            "INSERT INTO quiz_results (user_id, quiz_name, total_questions, correct_answers, percentage, time_taken_seconds, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (user_id, quiz_name, total, correct, percentage, max(0, int(time_taken_seconds)), _now()),
        )


def get_quiz_results(user_id, limit=100):
    with _connect() as conn:
        rows = conn.execute(
            "SELECT quiz_name, total_questions, correct_answers, percentage, time_taken_seconds, created_at FROM quiz_results WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, int(limit)),
        ).fetchall()
    return [dict(row) for row in rows]


def get_usage_stats(user_id):
    with _connect() as conn:
        activity = conn.execute(
            "SELECT COUNT(*) AS events, COALESCE(SUM(seconds), 0) AS seconds FROM user_activity WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        history_count = conn.execute(
            "SELECT COUNT(*) FROM history WHERE user_id = ?", (user_id,)
        ).fetchone()[0]
        quiz_count = conn.execute(
            "SELECT COUNT(*) FROM quiz_results WHERE user_id = ?", (user_id,)
        ).fetchone()[0]
    return {
        "activity_events": activity["events"],
        "seconds_spent": activity["seconds"],
        "transformations": history_count,
        "quizzes": quiz_count,
    }
