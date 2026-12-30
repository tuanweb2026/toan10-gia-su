"""SQLite persistence for Toán 10 Gia Sư Cá Nhân."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

import os

_IS_VERCEL = bool(os.environ.get("VERCEL"))
DB_PATH = (
    Path("/tmp/toan10_tutor.db")
    if _IS_VERCEL
    else Path(__file__).resolve().parent.parent / "data" / "toan10_tutor.db"
)


def get_conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS lesson_progress (
                lesson_id TEXT PRIMARY KEY,
                status TEXT NOT NULL DEFAULT 'not_started', -- not_started | learning | completed
                bookmarked INTEGER NOT NULL DEFAULT 0,
                mastery_score INTEGER NOT NULL DEFAULT 0,
                last_viewed_at TEXT,
                completed_at TEXT,
                notes TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS study_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL, -- lesson | chat | photo | voice | quiz | diagnostic
                ref_id TEXT DEFAULT '',
                title TEXT NOT NULL,
                detail TEXT DEFAULT '',
                branch TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS chat_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                mode TEXT NOT NULL DEFAULT 'socratic', -- socratic | direct | handwriting
                lesson_id TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                role TEXT NOT NULL, -- user | assistant
                content TEXT NOT NULL,
                spoken_summary TEXT DEFAULT '',
                image_path TEXT DEFAULT '',
                input_type TEXT DEFAULT 'text', -- text | photo | handwriting | voice
                tags_json TEXT DEFAULT '{}',
                diagram_json TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS skill_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL, -- chat | photo | handwriting | quiz | diagnostic
                branch TEXT NOT NULL, -- Đại số | Hình học | Lượng giác | Vectơ | Hàm số | Tọa độ Oxy | Tổ hợp & Xác suất | Thống kê | Nền tảng 6-9
                chapter_id TEXT DEFAULT '',
                skill TEXT NOT NULL,
                grade_origin INTEGER DEFAULT 10,
                error_type TEXT DEFAULT '', -- concept | calculation | sign | formula | reading | none
                is_correct INTEGER, -- 1 correct, 0 wrong, NULL question/asked
                question_preview TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quiz_type TEXT NOT NULL, -- diagnostic | lesson
                ref_id TEXT NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                details_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        # Sensible defaults
        defaults = {
            "textbook": "kntt",
            "gemini_model": "gemini-3.5-flash-lite",
            "tts_voice": "Thiền Tâm Đức",
            "tts_auto_play": "0",
            "tutor_mode": "socratic",
            "student_name": "Em",
        }
        for k, v in defaults.items():
            conn.execute(
                "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v)
            )
        # Safe migration for existing DBs: add diagram_json if missing
        cols = [r["name"] for r in conn.execute("PRAGMA table_info(chat_messages)").fetchall()]
        if "diagram_json" not in cols:
            conn.execute("ALTER TABLE chat_messages ADD COLUMN diagram_json TEXT DEFAULT ''")


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def get_settings() -> dict[str, str]:
    with get_conn() as conn:
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
    return {r["key"]: r["value"] for r in rows}


def set_setting(key: str, value: str) -> None:
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, str(value)),
        )


def log_history(
    event_type: str, title: str, detail: str = "", ref_id: str = "", branch: str = ""
) -> None:
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO study_history (event_type, ref_id, title, detail, branch, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (event_type, ref_id, title, detail, branch, now_iso()),
        )


def log_skill(
    source: str,
    branch: str,
    skill: str,
    chapter_id: str = "",
    grade_origin: int = 10,
    error_type: str = "",
    is_correct: int | None = None,
    question_preview: str = "",
) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO skill_logs
                (source, branch, chapter_id, skill, grade_origin, error_type, is_correct, question_preview, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                source,
                branch or "Đại số",
                chapter_id or "",
                skill or "Kiến thức chung",
                int(grade_origin) if grade_origin in (6, 7, 8, 9, 10) else 10,
                error_type or "",
                is_correct,
                (question_preview or "")[:200],
                now_iso(),
            ),
        )


def get_progress_map() -> dict[str, dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM lesson_progress").fetchall()
    return {r["lesson_id"]: dict(r) for r in rows}


def update_lesson_progress(
    lesson_id: str,
    status: str | None = None,
    bookmarked: int | None = None,
    mastery_score: int | None = None,
    notes: str | None = None,
) -> dict[str, Any]:
    ts = now_iso()
    with get_conn() as conn:
        existing = conn.execute(
            "SELECT * FROM lesson_progress WHERE lesson_id = ?", (lesson_id,)
        ).fetchone()
        if existing:
            cur = dict(existing)
        else:
            cur = {
                "lesson_id": lesson_id,
                "status": "learning",
                "bookmarked": 0,
                "mastery_score": 0,
                "last_viewed_at": ts,
                "completed_at": None,
                "notes": "",
            }
        if status is not None:
            cur["status"] = status
            if status == "completed":
                cur["completed_at"] = ts
        if bookmarked is not None:
            cur["bookmarked"] = int(bool(bookmarked))
        if mastery_score is not None:
            cur["mastery_score"] = max(0, min(100, int(mastery_score)))
        if notes is not None:
            cur["notes"] = notes
        cur["last_viewed_at"] = ts

        conn.execute(
            """
            INSERT INTO lesson_progress
                (lesson_id, status, bookmarked, mastery_score, last_viewed_at, completed_at, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(lesson_id) DO UPDATE SET
                status=excluded.status,
                bookmarked=excluded.bookmarked,
                mastery_score=excluded.mastery_score,
                last_viewed_at=excluded.last_viewed_at,
                completed_at=excluded.completed_at,
                notes=excluded.notes
            """,
            (
                cur["lesson_id"],
                cur["status"],
                cur["bookmarked"],
                cur["mastery_score"],
                cur["last_viewed_at"],
                cur["completed_at"],
                cur["notes"],
            ),
        )
    return cur


def create_chat_session(title: str, mode: str = "socratic", lesson_id: str = "") -> int:
    ts = now_iso()
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO chat_sessions (title, mode, lesson_id, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (title[:100] or "Buổi hỏi bài mới", mode, lesson_id, ts, ts),
        )
        return int(cur.lastrowid)


def add_chat_message(
    session_id: int,
    role: str,
    content: str,
    spoken_summary: str = "",
    image_path: str = "",
    input_type: str = "text",
    tags: dict[str, Any] | None = None,
    diagram: dict[str, Any] | None = None,
) -> int:
    ts = now_iso()
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO chat_messages
                (session_id, role, content, spoken_summary, image_path, input_type, tags_json, diagram_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session_id,
                role,
                content,
                spoken_summary,
                image_path,
                input_type,
                json.dumps(tags or {}, ensure_ascii=False),
                json.dumps(diagram, ensure_ascii=False) if diagram else "",
                ts,
            ),
        )
        conn.execute(
            "UPDATE chat_sessions SET updated_at = ? WHERE id = ?", (ts, session_id)
        )
        return int(cur.lastrowid)


def get_chat_sessions(limit: int = 30) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT s.*, COUNT(m.id) AS message_count
            FROM chat_sessions s
            LEFT JOIN chat_messages m ON m.session_id = s.id
            GROUP BY s.id
            ORDER BY s.updated_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]


def get_chat_messages(session_id: int) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM chat_messages WHERE session_id = ? ORDER BY id ASC",
            (session_id,),
        ).fetchall()
    result = []
    for r in rows:
        item = dict(r)
        try:
            item["tags"] = json.loads(item.get("tags_json") or "{}")
        except json.JSONDecodeError:
            item["tags"] = {}
        try:
            raw_diag = item.get("diagram_json") or ""
            item["diagram"] = json.loads(raw_diag) if raw_diag else None
        except json.JSONDecodeError:
            item["diagram"] = None
        result.append(item)
    return result
