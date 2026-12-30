"""Local Vietnamese TTS service using VieNeu-TTS 48kHz ('Thiền Tâm Đức').

Design choices (from LLM Council):
- Never block server startup: load the ONNX engine lazily or in a background thread.
- Always normalize LaTeX / math expressions into natural spoken Vietnamese before synthesis.
- Cache generated WAV files by SHA-256 hash so repeated lesson summaries play instantaneously.
- Thread-safe inference lock so concurrent requests never crash ONNX Runtime.
"""
from __future__ import annotations

import hashlib
import re
import threading
import time
from pathlib import Path
from typing import Any

import os

AUDIO_CACHE_DIR = Path("/tmp/toan10_audio_cache") if os.environ.get("VERCEL") else Path(__file__).resolve().parent.parent / "data" / "audio_cache"
DEFAULT_VOICE = "Thiền Tâm Đức"


def normalize_math_for_tts(text: str) -> str:
    """Convert markdown/LaTeX math text into warm, speakable Vietnamese."""
    if not text:
        return ""
    s = text

    # Strip code blocks / markdown formatting
    s = re.sub(r"```[\s\S]*?```", " ", s)
    s = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", s)
    s = s.replace("**", "").replace("__", "").replace("`", "")

    # Strip math delimiters $$...$$ and $...$ and \(...\), \[...\]
    s = re.sub(r"\\\[|\\\]|\\\(|\\\)", " ", s)
    s = s.replace("$$", " ").replace("$", " ")

    # Convert common LaTeX fractions, roots, powers, vectors
    for _ in range(3):
        s = re.sub(r"\\d?frac\{([^{}]+)\}\{([^{}]+)\}", r"\1 phần \2", s)
    s = re.sub(r"\\sqrt\{([^{}]+)\}", r"căn bậc hai của \1", s)
    s = re.sub(r"\\vec\{([^{}]+)\}", r"vectơ \1", s)
    s = re.sub(r"\\overrightarrow\{([^{}]+)\}", r"vectơ \1", s)
    s = re.sub(r"\\overline\{([^{}]+)\}", r"\1 gạch ngang", s)
    s = re.sub(r"\\widehat\{([^{}]+)\}", r"góc \1", s)

    # Powers
    s = re.sub(r"\^2\b|\^\{2\}", " bình phương", s)
    s = re.sub(r"\^3\b|\^\{3\}", " lập phương", s)
    s = re.sub(r"\^\{([^{}]+)\}", r" mũ \1", s)
    s = re.sub(r"\^([0-9a-zA-Z]+)", r" mũ \1", s)

    # Math symbols -> natural Vietnamese
    replacements = [
        (r"\\Rightarrow", " suy ra "),
        (r"\\Leftrightarrow", " tương đương "),
        (r"\\forall", " với mọi "),
        (r"\\exists", " tồn tại "),
        (r"\\notin", " không thuộc "),
        (r"\\in", " thuộc "),
        (r"\\subset", " là tập con của "),
        (r"\\cup", " hợp "),
        (r"\\cap", " giao "),
        (r"\\emptyset", " tập rỗng "),
        (r"\\neq", " khác "),
        (r"\\ge|\\geq", " lớn hơn hoặc bằng "),
        (r"\\le|\\leq", " nhỏ hơn hoặc bằng "),
        (r"\\approx", " xấp xỉ "),
        (r"\\infty", " vô cùng "),
        (r"\\pm", " cộng trừ "),
        (r"\\cdot|\\times", " nhân "),
        (r"\\div", " chia "),
        (r"\\Delta", " đen-ta "),
        (r"\\alpha", " an-pha "),
        (r"\\beta", " bê-ta "),
        (r"\\gamma", " gam-ma "),
        (r"\\pi", " pi "),
        (r"\\sin", " sin "),
        (r"\\cos", " cô-sin "),
        (r"\\tan", " tang "),
        (r"\\cot", " cô-tang "),
        (r"\\mathbb\{R\}", " tập số thực R "),
        (r"\\mathbb\{N\}", " tập số tự nhiên N "),
        (r"\\mathbb\{Z\}", " tập số nguyên Z "),
        (r"\\mathbb\{Q\}", " tập số hữu tỉ Q "),
        (r"\\left|\\right|\\big|\\Big", ""),
        (r"\\degree|\^\\circ|°", " độ "),
        (r"≥", " lớn hơn hoặc bằng "),
        (r"≤", " nhỏ hơn hoặc bằng "),
        (r"≠", " khác "),
        (r"⇒", " suy ra "),
        (r"⇔", " tương đương "),
        (r"∀", " với mọi "),
        (r"∃", " tồn tại "),
        (r"∈", " thuộc "),
        (r"∉", " không thuộc "),
        (r"∪", " hợp "),
        (r"∩", " giao "),
        (r"∅", " tập rỗng "),
        (r"Δ", " đen-ta "),
        (r"×", " nhân "),
        (r"√", " căn bậc hai "),
        (r"±", " cộng trừ "),
    ]
    for pattern, repl in replacements:
        s = re.sub(pattern, repl, s)

    # Remove leftover backslashes/braces/bullet noise
    s = re.sub(r"\\[a-zA-Z]+", " ", s)
    s = s.replace("{", " ").replace("}", " ")
    s = re.sub(r"[#*_>|~]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


class VieNeuTTSManager:
    def __init__(self) -> None:
        self._engine: Any = None
        self._load_lock = threading.Lock()
        self._infer_lock = threading.Lock()
        self._status = "idle"  # idle | loading | ready | error
        self._error: str | None = None
        self._load_seconds: float | None = None
        AUDIO_CACHE_DIR.mkdir(parents=True, exist_ok=True)

    def status(self) -> dict[str, Any]:
        return {
            "status": self._status,
            "voice": DEFAULT_VOICE,
            "error": self._error,
            "load_seconds": self._load_seconds,
        }

    def warm_async(self) -> None:
        if self._status in ("loading", "ready"):
            return
        t = threading.Thread(target=self._ensure_loaded, daemon=True)
        t.start()

    def _ensure_loaded(self) -> Any:
        with self._load_lock:
            if self._engine is not None:
                return self._engine
            self._status = "loading"
            self._error = None
            t0 = time.time()
            try:
                from vieneu import Vieneu  # type: ignore

                self._engine = Vieneu()
                self._load_seconds = round(time.time() - t0, 2)
                self._status = "ready"
                return self._engine
            except Exception as exc:  # pragma: no cover
                self._error = str(exc)
                self._status = "error"
                raise

    def synthesize(self, text: str, voice: str = DEFAULT_VOICE) -> Path:
        spoken = normalize_math_for_tts(text)
        if not spoken:
            raise ValueError("Nội dung rỗng sau khi chuẩn hóa tiếng Việt.")

        # Keep live replies concise for calm, fast playback
        if len(spoken) > 750:
            cut = spoken[:750]
            last_dot = max(cut.rfind("."), cut.rfind("!"), cut.rfind("?"))
            spoken = cut[: last_dot + 1] if last_dot > 120 else cut + "..."

        key = hashlib.sha256(f"{voice}::{spoken}".encode("utf-8")).hexdigest()[:24]
        out_path = AUDIO_CACHE_DIR / f"{key}.wav"
        if out_path.exists() and out_path.stat().st_size > 1000:
            return out_path

        engine = self._ensure_loaded()
        with self._infer_lock:
            # Double-check after acquiring lock
            if out_path.exists() and out_path.stat().st_size > 1000:
                return out_path
            audio = engine.infer(spoken, voice=voice)
            engine.save(audio, str(out_path))
        return out_path


tts_manager = VieNeuTTSManager()
