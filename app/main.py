"""FastAPI local server for Toán 10 Gia Sư Cá Nhân (GDPT 2018 + Gemini + VieNeu-TTS)."""
from __future__ import annotations

import hmac
import shutil
import socket
import uuid
from collections import defaultdict
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app import curriculum, db, tutor
from app.tts import tts_manager

import os

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = Path("/tmp/toan10_uploads") if os.environ.get("VERCEL") else BASE_DIR / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

db.init_db()

app = FastAPI(title="Gia Sư Toán 10 GDPT 2018", version="1.0.0")


def get_lan_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def _require_app_pin(request: Request) -> None:
    """Optional family PIN gate when APP_PIN env var is configured (e.g. on public Vercel)."""
    expected = (os.environ.get("APP_PIN") or "").strip()
    if not expected:
        return
    provided = (request.headers.get("x-app-pin") or "").strip()
    if not hmac.compare_digest(provided, expected):
        raise HTTPException(status_code=401, detail="Sai hoặc thiếu mã PIN gia đình.")


MAX_IMAGE_BYTES = 4_200_000  # stay safely under Vercel's 4.5MB serverless limit
MAX_AUDIO_BYTES = 4_200_000
ALLOWED_IMAGE_MIMES = {"image/jpeg", "image/jpg", "image/png", "image/webp", "image/heic", "image/heif"}


def _resolve_request_api_key(request: Request, settings: dict[str, str]) -> str:
    hdr_key = (request.headers.get("x-gemini-api-key") or "").strip()
    if hdr_key:
        return hdr_key
    return tutor.resolve_api_key(settings.get("gemini_api_key"))


@app.get("/api/meta")
def api_meta(request: Request) -> dict[str, Any]:
    settings = db.get_settings()
    has_key = bool(_resolve_request_api_key(request, settings))
    lan_ip = get_lan_ip()
    return {
        "lan_url": f"http://{lan_ip}:8790",
        "has_gemini_key": has_key,
        "textbooks": curriculum.TEXTBOOKS,
        "settings": {
            "textbook": settings.get("textbook", "kntt"),
            "gemini_model": settings.get("gemini_model", "gemini-helium"),
            "tts_voice": settings.get("tts_voice", "Thiền Tâm Đức"),
            "tts_auto_play": settings.get("tts_auto_play", "0") == "1",
            "tutor_mode": settings.get("tutor_mode", "socratic"),
            "student_name": settings.get("student_name", "Em"),
        },
        "tts": tts_manager.status(),
    }


class SettingsPayload(BaseModel):
    gemini_api_key: str | None = None
    gemini_model: str | None = None
    textbook: str | None = None
    tts_auto_play: bool | None = None
    tutor_mode: str | None = None
    student_name: str | None = None


@app.post("/api/settings")
def api_save_settings(payload: SettingsPayload, request: Request) -> dict[str, Any]:
    _require_app_pin(request)
    if payload.gemini_api_key is not None:
        db.set_setting("gemini_api_key", payload.gemini_api_key.strip())
    if payload.gemini_model in ("gemini-helium", "gemini-4-neon", "gemini-3.5-flash-lite"):
        db.set_setting("gemini_model", payload.gemini_model)
    if payload.textbook in ("kntt", "ctst", "cd"):
        db.set_setting("textbook", payload.textbook)
    if payload.tts_auto_play is not None:
        db.set_setting("tts_auto_play", "1" if payload.tts_auto_play else "0")
    if payload.tutor_mode in ("socratic", "direct", "visual", "handwriting"):
        db.set_setting("tutor_mode", payload.tutor_mode)
    if payload.student_name is not None and payload.student_name.strip():
        db.set_setting("student_name", payload.student_name.strip()[:40])
    return api_meta(request)


@app.get("/api/curriculum")
def api_curriculum() -> dict[str, Any]:
    progress = db.get_progress_map()
    settings = db.get_settings()
    tb = settings.get("textbook", "kntt")

    chapters_out = []
    for ch in curriculum.CHAPTERS:
        ch_copy = dict(ch)
        if tb != "kntt" and ch.get("alt_names", {}).get(tb):
            ch_copy["display_title"] = ch["alt_names"][tb]
        else:
            ch_copy["display_title"] = f"{ch['code']}: {ch['title']}" if ch["order"] > 0 else ch["title"]

        ch_lessons = []
        done = 0
        for l in curriculum.LESSONS:
            if l["chapter_id"] == ch["id"]:
                p = progress.get(l["id"], {})
                status = p.get("status", "not_started")
                if status == "completed":
                    done += 1
                ch_lessons.append(
                    {
                        "id": l["id"],
                        "code": l["code"],
                        "title": l["title"],
                        "branch": l["branch"],
                        "grade_origin": l["grade_origin"],
                        "duration_min": l["duration_min"],
                        "summary": l["summary"],
                        "status": status,
                        "bookmarked": bool(p.get("bookmarked", 0)),
                        "mastery_score": p.get("mastery_score", 0),
                    }
                )
        ch_copy["lessons"] = ch_lessons
        ch_copy["completed_count"] = done
        ch_copy["total_count"] = len(ch_lessons)
        chapters_out.append(ch_copy)

    return {"chapters": chapters_out}


@app.get("/api/lesson/{lesson_id}")
def api_lesson(lesson_id: str) -> dict[str, Any]:
    lesson = curriculum.LESSONS_BY_ID.get(lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài học")
    progress = db.get_progress_map().get(lesson_id, {})
    if not progress:
        progress = db.update_lesson_progress(lesson_id, status="learning")
    db.log_history("lesson", f"Đọc bài: {lesson['title']}", lesson["code"], lesson_id, lesson["branch"])
    return {
        "lesson": lesson,
        "chapter": curriculum.CHAPTERS_BY_ID.get(lesson["chapter_id"]),
        "progress": progress,
    }


class ProgressPayload(BaseModel):
    status: str | None = None
    bookmarked: bool | None = None
    notes: str | None = None


@app.post("/api/lesson/{lesson_id}/progress")
def api_lesson_progress(lesson_id: str, payload: ProgressPayload) -> dict[str, Any]:
    if lesson_id not in curriculum.LESSONS_BY_ID:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài học")
    lesson = curriculum.LESSONS_BY_ID[lesson_id]
    updated = db.update_lesson_progress(
        lesson_id,
        status=payload.status,
        bookmarked=int(payload.bookmarked) if payload.bookmarked is not None else None,
        notes=payload.notes,
    )
    if payload.status == "completed":
        db.log_history("lesson", f"Hoàn thành: {lesson['title']}", lesson["code"], lesson_id, lesson["branch"])
    return {"progress": updated}


class QuizSubmitPayload(BaseModel):
    answers: list[int]


@app.post("/api/lesson/{lesson_id}/quiz")
def api_lesson_quiz(lesson_id: str, payload: QuizSubmitPayload) -> dict[str, Any]:
    lesson = curriculum.LESSONS_BY_ID.get(lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài học")
    quiz = lesson.get("quiz") or []
    correct = 0
    results = []
    for idx, q in enumerate(quiz):
        chosen = payload.answers[idx] if idx < len(payload.answers) else -1
        ok = chosen == q["answer"]
        if ok:
            correct += 1
        results.append({"index": idx, "chosen": chosen, "answer": q["answer"], "correct": ok, "explain": q["explain"]})
        db.log_skill(
            source="quiz",
            branch=lesson["branch"],
            chapter_id=lesson["chapter_id"],
            skill=q.get("skill", lesson["title"]),
            grade_origin=q.get("grade_origin", lesson["grade_origin"]),
            error_type="none" if ok else "concept",
            is_correct=1 if ok else 0,
            question_preview=q["q"],
        )
    total = max(1, len(quiz))
    pct = round(correct * 100 / total)
    status = "completed" if pct >= 70 else "learning"
    db.update_lesson_progress(lesson_id, status=status, mastery_score=pct)
    db.log_history("quiz", f"Luyện tập: {lesson['title']} ({correct}/{len(quiz)})", f"{pct}%", lesson_id, lesson["branch"])
    with db.get_conn() as conn:
        import json as _json

        conn.execute(
            "INSERT INTO quiz_attempts (quiz_type, ref_id, score, total, details_json, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            ("lesson", lesson_id, correct, len(quiz), _json.dumps(results, ensure_ascii=False), db.now_iso()),
        )
    return {"score": correct, "total": len(quiz), "percent": pct, "results": results}


@app.get("/api/diagnostic")
def api_diagnostic() -> dict[str, Any]:
    return {"questions": curriculum.DIAGNOSTIC_QUESTIONS}


@app.post("/api/diagnostic/submit")
def api_diagnostic_submit(payload: QuizSubmitPayload) -> dict[str, Any]:
    qs = curriculum.DIAGNOSTIC_QUESTIONS
    correct = 0
    results = []
    weak_lessons: list[dict[str, str]] = []
    seen_lessons = set()
    for idx, q in enumerate(qs):
        chosen = payload.answers[idx] if idx < len(payload.answers) else -1
        ok = chosen == q["answer"]
        if ok:
            correct += 1
        else:
            lid = q["lesson_id"]
            if lid not in seen_lessons and lid in curriculum.LESSONS_BY_ID:
                seen_lessons.add(lid)
                l = curriculum.LESSONS_BY_ID[lid]
                weak_lessons.append({"id": lid, "title": l["title"], "code": l["code"], "skill": q["skill"]})
        results.append(
            {
                "id": q["id"],
                "chosen": chosen,
                "answer": q["answer"],
                "correct": ok,
                "explain": q["explain"],
                "skill": q["skill"],
                "lesson_id": q["lesson_id"],
            }
        )
        db.log_skill(
            source="diagnostic",
            branch=q["branch"],
            chapter_id="base" if q["grade_origin"] < 10 else "ch1",
            skill=q["skill"],
            grade_origin=q["grade_origin"],
            error_type="none" if ok else "concept",
            is_correct=1 if ok else 0,
            question_preview=q["q"],
        )
    pct = round(correct * 100 / max(1, len(qs)))
    db.log_history("diagnostic", f"Kiểm tra tìm lỗ hổng ({correct}/{len(qs)})", f"{pct}%", "diagnostic", "Nền tảng 6-9")
    return {
        "score": correct,
        "total": len(qs),
        "percent": pct,
        "results": results,
        "recommended_lessons": weak_lessons,
    }


# --- CHATBOT (TEXT + PHOTO + HANDWRITING + VOICE INPUT) ---
@app.get("/api/chat/sessions")
def api_chat_sessions() -> dict[str, Any]:
    return {"sessions": db.get_chat_sessions()}


@app.get("/api/chat/sessions/{session_id}")
def api_chat_session_messages(session_id: int) -> dict[str, Any]:
    return {"messages": db.get_chat_messages(session_id)}


@app.post("/api/stt")
async def api_stt(request: Request, audio: UploadFile = File(...)) -> JSONResponse:
    _require_app_pin(request)
    settings = db.get_settings()
    api_key = _resolve_request_api_key(request, settings)
    raw = await audio.read()
    if len(raw) > MAX_AUDIO_BYTES:
        return JSONResponse(status_code=413, content={"ok": False, "error": "File ghi âm quá dài (tối đa 4 MB)."})
    mime = (audio.content_type or "audio/webm").split(";")[0].strip().lower()
    if mime and not mime.startswith("audio/"):
        return JSONResponse(status_code=400, content={"ok": False, "error": "Định dạng file âm thanh không hợp lệ."})
    try:
        text = tutor.transcribe_audio_gemini(api_key=api_key, audio_bytes=raw, audio_mime=mime)
        return JSONResponse(content={"ok": True, "text": text})
    except Exception as exc:
        return JSONResponse(status_code=400, content={"ok": False, "error": str(exc)})


@app.post("/api/chat/ask")
async def api_chat_ask(
    request: Request,
    message: str = Form(""),
    mode: str = Form("socratic"),
    session_id: int = Form(0),
    lesson_id: str = Form(""),
    image: UploadFile | None = File(None),
    audio: UploadFile | None = File(None),
) -> JSONResponse:
    _require_app_pin(request)
    settings = db.get_settings()
    api_key = _resolve_request_api_key(request, settings)
    model = settings.get("gemini_model", "gemini-helium")

    image_bytes: bytes | None = None
    image_mime = "image/jpeg"
    saved_image_rel = ""
    if image and image.filename:
        image_bytes = await image.read()
        if image_bytes:
            if len(image_bytes) > MAX_IMAGE_BYTES:
                return JSONResponse(status_code=413, content={"error": "Ảnh quá lớn (tối đa 4 MB). Hãy chụp lại gần hơn hoặc chọn ảnh nhỏ hơn."})
            image_mime = (image.content_type or "image/jpeg").split(";")[0].strip().lower()
            if image_mime not in ALLOWED_IMAGE_MIMES:
                return JSONResponse(status_code=400, content={"error": "Chỉ hỗ trợ ảnh JPG, PNG, WebP hoặc HEIC."})
            ext = Path(image.filename).suffix.lower() or ".jpg"
            fname = f"{uuid.uuid4().hex}{ext}"
            (UPLOAD_DIR / fname).write_bytes(image_bytes)
            saved_image_rel = f"/api/uploads/{fname}"

    audio_bytes: bytes | None = None
    audio_mime = "audio/webm"
    if audio and audio.filename:
        audio_bytes = await audio.read()
        if audio_bytes:
            audio_mime = (audio.content_type or "audio/webm").split(";")[0]

    input_type = "text"
    if audio_bytes:
        input_type = "voice"
    elif image_bytes:
        input_type = "handwriting" if mode == "handwriting" else "photo"

    if not session_id:
        title_src = message.strip() or ("Ảnh bài làm của em" if mode == "handwriting" else ("Ảnh bài toán" if image_bytes else "Câu hỏi giọng nói"))
        session_id = db.create_chat_session(title=title_src[:70], mode=mode, lesson_id=lesson_id)

    history = db.get_chat_messages(session_id)

    lesson_ctx = ""
    if lesson_id and lesson_id in curriculum.LESSONS_BY_ID:
        l = curriculum.LESSONS_BY_ID[lesson_id]
        lesson_ctx = f"{l['code']}: {l['title']} ({l['branch']})"

    if audio_bytes and not message.strip():
        try:
            transcribed = tutor.transcribe_audio_gemini(
                api_key=api_key, audio_bytes=audio_bytes, audio_mime=audio_mime
            )
            message = transcribed
            audio_bytes = None  # Avoid sending slow raw audio to gemini-helium
        except Exception as exc:
            return JSONResponse(status_code=400, content={"error": f"Không nghe được giọng nói: {exc}", "session_id": session_id})

    user_display = message.strip()
    if not user_display:
        user_display = (
            "🎤 [Câu hỏi bằng giọng nói]" if audio_bytes
            else ("✍️ [Em gửi ảnh bài làm nhờ thầy chấm]" if mode == "handwriting" else "📷 [Em gửi ảnh bài toán nhờ thầy hướng dẫn]")
        )

    db.add_chat_message(
        session_id=session_id,
        role="user",
        content=user_display,
        image_path=saved_image_rel,
        input_type=input_type,
    )

    try:
        ai = tutor.call_gemini_tutor(
            api_key=api_key,
            model=model,
            mode=mode,
            user_text=message,
            lesson_context=lesson_ctx,
            history=history,
            image_bytes=image_bytes,
            image_mime=image_mime,
            audio_bytes=audio_bytes,
            audio_mime=audio_mime,
        )
    except Exception as exc:
        err_msg = str(exc)
        db.add_chat_message(session_id=session_id, role="assistant", content=f"⚠️ {err_msg}", input_type="text")
        return JSONResponse(status_code=400, content={"error": err_msg, "session_id": session_id})

    tags = ai.get("tags") or {}
    diagram = ai.get("diagram")
    reply_md = ai.get("reply_markdown") or ""
    spoken = ai.get("spoken_summary") or ""
    hint = ai.get("follow_up_hint") or ""

    db.add_chat_message(
        session_id=session_id,
        role="assistant",
        content=reply_md,
        spoken_summary=spoken,
        input_type=input_type,
        tags=tags,
        diagram=diagram,
    )

    db.log_skill(
        source=input_type,
        branch=tags.get("branch", "Đại số"),
        chapter_id=tags.get("chapter_id", ""),
        skill=tags.get("skill", "Hỏi bài tự do"),
        grade_origin=tags.get("grade_origin", 10),
        error_type=tags.get("error_type", "none"),
        is_correct=tags.get("is_correct"),
        question_preview=user_display,
    )
    db.log_history(
        event_type=input_type,
        title=f"Hỏi gia sư: {tags.get('skill', 'Toán 10')}",
        detail=user_display[:120],
        ref_id=str(session_id),
        branch=tags.get("branch", "Đại số"),
    )

    return JSONResponse(
        content={
            "session_id": session_id,
            "reply_markdown": reply_md,
            "spoken_summary": spoken,
            "follow_up_hint": hint,
            "tags": tags,
            "diagram": diagram,
            "user_image": saved_image_rel,
        }
    )


@app.get("/api/uploads/{filename}")
def api_get_upload(filename: str) -> FileResponse:
    safe_path = (UPLOAD_DIR / Path(filename).name).resolve()
    if not safe_path.exists() or safe_path.parent != UPLOAD_DIR.resolve():
        raise HTTPException(status_code=404, detail="Not found")
    return FileResponse(str(safe_path))


# --- LOCAL TTS ("Thiền Tâm Đức") ---
@app.get("/api/tts/status")
def api_tts_status() -> dict[str, Any]:
    return tts_manager.status()


@app.post("/api/tts/warm")
def api_tts_warm() -> dict[str, Any]:
    tts_manager.warm_async()
    return tts_manager.status()


class TTSPayload(BaseModel):
    text: str
    voice: str = "Thiền Tâm Đức"


@app.post("/api/tts/speak")
def api_tts_speak(payload: TTSPayload) -> FileResponse:
    if not payload.text or not payload.text.strip():
        raise HTTPException(status_code=400, detail="Nội dung đọc bị rỗng")
    try:
        wav_path = tts_manager.synthesize(payload.text, voice=payload.voice or "Thiền Tâm Đức")
        return FileResponse(str(wav_path), media_type="audio/wav", filename=wav_path.name)
    except ModuleNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="CLOUD_TTS_FALLBACK",
        )
    except Exception as exc:
        if "vieneu" in str(exc).lower():
            raise HTTPException(status_code=503, detail="CLOUD_TTS_FALLBACK")
        raise HTTPException(status_code=500, detail=f"Lỗi TTS cục bộ: {exc}")


# --- SYMPY QUICK VERIFIER ---
class VerifyPayload(BaseModel):
    equation: str


@app.post("/api/verify")
def api_verify(payload: VerifyPayload) -> dict[str, Any]:
    return tutor.verify_equation_sympy(payload.equation)


# --- HISTORY, BOOKMARKS & INSIGHTS / PARENT REPORT ---
@app.get("/api/insights")
def api_insights() -> dict[str, Any]:
    progress = db.get_progress_map()
    completed = sum(1 for p in progress.values() if p.get("status") == "completed")
    bookmarked = [
        {
            "id": lid,
            "code": curriculum.LESSONS_BY_ID[lid]["code"],
            "title": curriculum.LESSONS_BY_ID[lid]["title"],
            "branch": curriculum.LESSONS_BY_ID[lid]["branch"],
        }
        for lid, p in progress.items()
        if p.get("bookmarked") and lid in curriculum.LESSONS_BY_ID
    ]

    with db.get_conn() as conn:
        logs = [dict(r) for r in conn.execute("SELECT * FROM skill_logs ORDER BY id DESC LIMIT 300").fetchall()]
        history = [dict(r) for r in conn.execute("SELECT * FROM study_history ORDER BY id DESC LIMIT 40").fetchall()]

    branch_stats: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"branch": "", "asked": 0, "correct": 0, "wrong": 0, "skills": defaultdict(int)}
    )
    grade_gaps: dict[int, int] = defaultdict(int)

    for row in logs:
        b = row["branch"] or "Đại số"
        st = branch_stats[b]
        st["branch"] = b
        st["asked"] += 1
        if row["is_correct"] == 1:
            st["correct"] += 1
        elif row["is_correct"] == 0:
            st["wrong"] += 1
            st["skills"][row["skill"]] += 1
            if row["grade_origin"] in (6, 7, 8, 9):
                grade_gaps[row["grade_origin"]] += 1
        else:
            st["skills"][row["skill"]] += 1

    branches_list = []
    for b, st in branch_stats.items():
        graded = st["correct"] + st["wrong"]
        accuracy = round(st["correct"] * 100 / graded) if graded else None
        # Priority score for weakness detection
        weak_score = st["wrong"] * 3 + (st["asked"] if accuracy is None else 0)
        top_skills = sorted(st["skills"].items(), key=lambda x: -x[1])[:3]
        branches_list.append(
            {
                "branch": b,
                "asked": st["asked"],
                "correct": st["correct"],
                "wrong": st["wrong"],
                "accuracy": accuracy,
                "weak_score": weak_score,
                "top_skills": [s for s, _ in top_skills],
            }
        )
    branches_list.sort(key=lambda x: (-x["weak_score"], -x["asked"]))

    return {
        "total_lessons": len(curriculum.LESSONS),
        "completed_lessons": completed,
        "total_interactions": len(logs),
        "bookmarked": bookmarked,
        "branches": branches_list,
        "grade_gaps": {str(k): v for k, v in sorted(grade_gaps.items())},
        "history": history,
    }


# Serve static SPA
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(str(STATIC_DIR / "index.html"))
