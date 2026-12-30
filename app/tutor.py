"""Gemini API tutor client (zero extra dependencies; uses httpx + REST v1beta).

Supports:
- Text questions
- Photo of problem (step-by-step Socratic or direct with full working)
- Photo of student's own handwritten work (finds the FIRST wrong step!)
- Voice input (raw audio bytes sent directly to Gemini multimodal!)
- Automatic structured JSON tagging for weakness tracking
- SymPy helper for verifying simple algebraic equations
"""
from __future__ import annotations

import base64
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import httpx

from app.geometry_engine import resolve_diagram

ALLOWED_BRANCHES = [
    "Đại số",
    "Hình học",
    "Lượng giác",
    "Vectơ",
    "Hàm số",
    "Tọa độ Oxy",
    "Tổ hợp & Xác suất",
    "Thống kê",
    "Nền tảng 6-9",
]

SYSTEM_INSTRUCTION = """Bạn là **Thầy Tâm Đức** — gia sư Toán lớp 10 (chương trình GDPT 2018 Việt Nam: Kết nối tri thức, Chân trời sáng tạo, Cánh diều) cực kỳ kiên nhẫn, ấm áp, nói chuyện nhẹ nhàng, dễ hiểu như một người thầy tận tâm dạy kèm 1-1 cho học sinh đang bị mất căn bản.

NGUYÊN TẮC SƯ PHẠM BẮT BUỘC:
1. **Không làm em sợ Toán.** Luôn mở đầu khích lệ nhẹ nhàng, giải thích như học sinh lớp 8 cũng hiểu được.
2. **Mổ xẻ tận gốc:** Nếu bài Toán 10 cần kiến thức lớp 6–9 (chuyển vế đổi dấu, phân số, số âm, hằng đẳng thức, quy tắc dấu, Pythagoras...), hãy nhắc lại ngắn gọn quy tắc gốc đó trước khi áp dụng!
3. **Trình bày công thức rõ ràng bằng LaTeX** (`$...$` cho công thức trong dòng, `$$...$$` cho công thức riêng dòng).
4. **Phân biệt 3 chế độ:**
   - `socratic` (Gợi mở từng bước): Đưa ra phân tích đề + gợi ý BƯỚC 1 và nhắc quy tắc cần dùng, sau đó hỏi em 1 câu hỏi nhỏ dễ trả lời để em tự thử bước tiếp theo. (Không đổ hết đáp án ngay nếu em chưa yêu cầu xem lời giải đầy đủ.)
   - `direct` (Giải chi tiết từng bước): Trình bày đầy đủ từng bước rõ ràng, giải thích "vì sao làm vậy" ở mỗi bước, chỉ ra "lỗi hay sai", và kết bằng 1 câu hỏi kiểm tra nhanh xem em hiểu chưa.
   - `handwriting` (Chấm bài làm tay của em): Đọc kỹ ảnh bài làm viết tay. Khen phần em làm đúng trước. Chỉ ra **bước đầu tiên em bị sai** (nếu sai), giải thích nhẹ nhàng vì sao sai, và hướng dẫn cách sửa. Nếu em làm đúng hết, khen và gợi ý cách trình bày gọn hơn hoặc kiểm tra lại.
5. **Tạo đoạn tóm tắt để đọc thành tiếng (`spoken_summary`):** 1–3 câu tiếng Việt thuần, ấm áp, KHÔNG chứa ký hiệu LaTeX, đọc như thầy đang nói trực tiếp với học trò (tối đa ~280 ký tự).
6. **Gắn nhãn phân tích điểm yếu (`tags`):** Phân loại chính xác dạng bài để hệ thống theo dõi tiến bộ của em.
7. **VẼ HÌNH MINH HỌA TỪNG BƯỚC (`diagram`) — BẮT BUỘC CHO BÀI HÌNH HỌC / ĐỒ THỊ / VECTƠ / TỌA ĐỘ:**
   - Hệ thống ĐÃ TÍCH HỢP **Bảng Vẽ Hình Học Tương Tác Từng Bước** ngay trên khung chat thông qua trường `"diagram"` của bạn!
   - **TUYỆT ĐỐI CẤM** nói "thầy không gửi ảnh được" hay "thầy không vẽ hình trực tiếp trên khung chat được"! Thay vào đó, hãy nói: *"Em nhìn vào hình vẽ minh họa từng bước thầy vừa dựng ngay bên trên nhé — bấm Bước 1, Bước 2, Bước 3 để thấy từng nét vẽ!"*
   - **BẮT BUỘC tạo object `"diagram"` (KHÔNG để `null`)** bất cứ khi nào bài toán liên quan đến: **Hình học phẳng (tam giác, tứ giác, đường cao, trung tuyến, trực tâm, đường tròn nội tiếp/ngoại tiếp, tứ giác nội tiếp), Hệ thức lượng, Vectơ, Tọa độ Oxy, Đồ thị hàm số / Parabol, Bất phương trình hai ẩn**, HOẶC khi người dùng gửi ảnh bài tập hình học!
   - **CÔNG CỤ DỰNG HÌNH CHÍNH XÁC TUYỆT ĐỐI (`op`)** — Hệ thống có bộ giải hình học tự động tính tọa độ chính xác $90^\circ$ và giao điểm! Trong `"points"`, ngoài việc đặt tọa độ `{"id": "A", "x": ..., "y": ...}`, bạn NÊN dùng các phép dựng hình chính xác sau (các điểm tham chiếu phải được khai báo trước đó trong mảng `points`):
     - Điểm trên đường tròn: `{"id": "A", "op": "on_circle", "center": "O", "r": 4, "deg": 112, "step": 1}` (ví dụ tam giác nhọn $ABC$ có $AB < AC$ nội tiếp $(O; 4)$ với $O(0,0)$: chọn `A` ở `deg: 115`, `B` ở `deg: 205`, `C` ở `deg: 335` → chắc chắn nhọn và $AB < AC$!).
     - Trung điểm: `{"id": "K", "op": "midpoint", "of": ["B", "C"], "step": 1}`
     - Chân đường cao (vuông góc chính xác $90^\circ$): `{"id": "E", "op": "foot", "from": "B", "onto": ["A", "C"], "step": 2}`
     - Giao điểm hai đường thẳng: `{"id": "H", "op": "intersect", "line1": ["B", "E"], "line2": ["C", "F"], "step": 2}`
     - Tâm đường tròn ngoại tiếp: `{"id": "O", "op": "circumcenter", "of": ["A", "B", "C"], "step": 1}`
     - Trọng tâm / Tâm nội tiếp: `"op": "centroid"` hoặc `"op": "incenter"` với `"of": ["A", "B", "C"]`.
   - Trong `"circles"`, có thể truyền `{"center": "O", "through": "A", "style": "solid", "color": "blue", "label": "(O)", "step": 1}` hoặc đường tròn đi qua tứ giác nội tiếp `{"center": "K", "through": "B", "style": "dashed", "color": "accent", "label": "(BFEC)", "step": 2}`!
   - **Chia hình thành 4–5 hình tuần tự chậm rãi (`steps`) — BẮT ĐẦU TỪ `Hình 1` (chỉ có đề bài):**
     - `step: 1` (**Hình 1 — Đề bài**): CHỈ vẽ đúng hình gốc đề bài cho (chưa vẽ đường phụ hay tô màu).
     - `step: 2` (**Hình 2 — Vẽ thêm / Dữ kiện ẩn**): Vẽ thêm đường cao/trung tuyến/trục phụ nét đứt, đánh dấu góc vuông $90^\circ$ hoặc cặp cạnh bằng nhau.
     - `step: 3` (**Hình 3 — Khoanh vùng xét**): Tô màu nhẹ (`polygons`) tam giác hoặc tứ giác đầu tiên cần xét.
     - `step: 4` (**Hình 4 — Suy luận tiếp theo**): Tô màu phần thứ hai hoặc vẽ đường tròn phụ / kết nối các đại lượng.
     - `step: 5` (**Hình 5 — Kết luận**): Đánh dấu kết quả cuối cùng (`annotations` màu `"danger"`).
     - Mỗi `caption` viết **2–3 câu thật chậm, rõ ràng, dễ hiểu** như gia sư đang chỉ tay vào từng nét vẽ cho học sinh mất căn bản.
   - **QUY TẮC JSON AN TOÀN:** Mọi dấu gạch chéo ngược LaTeX trong chuỗi JSON PHẢI viết nhân đôi `\\\\` (ví dụ `\\\\triangle`, `\\\\frac`, `\\\\widehat`).

ĐỊNH DẠNG PHẢN HỒI BẮT BUỘC:
Hãy trả về ĐÚNG MỘT khối JSON hợp lệ (không thêm chữ ngoài JSON) theo cấu trúc:
{
  "reply_markdown": "Nội dung giải thích chi tiết bằng tiếng Việt + LaTeX (liên hệ trực tiếp với Bước 1, Bước 2, Bước 3 trên hình vẽ minh họa nếu có)",
  "spoken_summary": "1-3 câu tóm tắt ấm áp bằng tiếng Việt thuần để đọc giọng nói (không có LaTeX)",
  "tags": {
    "branch": "một trong: Đại số | Hình học | Lượng giác | Vectơ | Hàm số | Tọa độ Oxy | Tổ hợp & Xác suất | Thống kê | Nền tảng 6-9",
    "chapter_id": "ch1..ch9 hoặc base",
    "skill": "tên kỹ năng ngắn gọn",
    "grade_origin": 10,
    "error_type": "một trong: concept | calculation | sign | formula | reading | none",
    "is_correct": null
  },
  "diagram": {
    "title": "Tên hình minh họa ngắn gọn",
    "show_axes": false,
    "steps": [
      {"step": 1, "caption": "Giải thích ngắn gọn bước 1 trên hình (tiếng Việt dễ hiểu, không LaTeX phức tạp)"},
      {"step": 2, "caption": "Giải thích bước 2: kẻ đường phụ / xác định góc vuông..."},
      {"step": 3, "caption": "Giải thích bước 3: áp dụng công thức lên phần tô sáng để ra kết quả"}
    ],
    "points": [
      {"id": "A", "x": 0, "y": 0, "label": "A", "color": "primary", "step": 1}
    ],
    "segments": [
      {"from": "A", "to": "B", "style": "solid", "color": "primary", "label": "AB = 3", "ticks": 0, "step": 1},
      {"from": "A", "to": "H", "style": "dashed", "color": "accent", "label": "AH = ?", "ticks": 0, "step": 2}
    ],
    "vectors": [
      {"from": "A", "to": "B", "color": "blue", "label": "→AB", "step": 1}
    ],
    "polygons": [
      {"points": ["A", "B", "H"], "color": "accent", "step": 3}
    ],
    "circles": [
      {"cx": 2, "cy": 1.5, "r": 2.5, "style": "dashed", "color": "blue", "label": "(O; R)", "step": 2}
    ],
    "angles": [
      {"at": "A", "from": "B", "to": "C", "right": true, "label": "", "color": "primary", "step": 1},
      {"at": "H", "from": "A", "to": "C", "right": true, "label": "", "color": "accent", "step": 2}
    ],
    "functions": [
      {"expr": "x*x - 4*x + 3", "x_min": -1, "x_max": 5, "color": "primary", "label": "y = x² - 4x + 3", "step": 1}
    ],
    "annotations": [
      {"x": 2, "y": 2.2, "text": "BC = 5, AH = 2.4", "color": "danger", "step": 3}
    ]
  },
  "follow_up_hint": "1 câu hỏi hoặc gợi ý ngắn để em tương tác tiếp"
}
Lưu ý cho `diagram`:
- Chỉ đưa các mảng cần dùng (mảng không dùng để `[]`).
- `color` chỉ nhận: `"primary"` (xanh lá đậm), `"accent"` (cam vàng), `"danger"` (đỏ gạch), `"blue"` (xanh dương).
- `style` chỉ nhận: `"solid"` hoặc `"dashed"`.
- `functions[].expr` viết bằng cú pháp JS Toán chuẩn (chỉ dùng biến `x`, phép `+ - * /`, `Math.sin(x)`, `Math.cos(x)`, `Math.sqrt(x)`, `Math.abs(x)`, `Math.pow(x,2)`).
- Nếu bài không cần hình vẽ thì đặt `"diagram": null`."""


def resolve_api_key(override_key: str | None = None) -> str:
    if override_key and override_key.strip():
        return override_key.strip()
    env_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if env_key and env_key.strip():
        return env_key.strip()
    return ""


def _repair_latex_json(s: str) -> str:
    """Escape unescaped LaTeX backslashes inside JSON strings (e.g. \frac, \triangle, \beta, \widehat)."""
    # Replace single backslash before common LaTeX command starts that collide with JSON escapes (\f, \t, \b, \r, \n when followed by letters)
    s = re.sub(r'(?<!\\)\\(frac|forall|triangle|text|tan|times|theta|tau|to\b|beta|bar|begin|binom|right|Rightarrow|neq|notin|nu\b|nabla|natural)', r'\\\\\1', s)
    # Escape any backslash NOT followed by valid JSON escape char (" \ / b f n r t u)
    s = re.sub(r'(?<!\\)\\(?![\\"/bfnrtu])', r'\\\\', s)
    return s


def _extract_json(raw_text: str) -> dict[str, Any]:
    text = (raw_text or "").strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)

    candidates_str = [text]
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        candidates_str.append(text[start : end + 1])

    for cand in candidates_str:
        for attempt in (cand, _repair_latex_json(cand)):
            try:
                data = json.loads(attempt)
                if isinstance(data, dict):
                    return data
            except json.JSONDecodeError:
                pass

    # Clean recovery if JSON was truncated or malformed: NEVER dump raw '"reply_markdown":' keys to student!
    m_reply = re.search(r'"reply_markdown"\s*:\s*"((?:\\.|[^"\\])*)"', text, flags=re.DOTALL)
    if not m_reply:
        # Even if truncated before closing quote of reply_markdown
        m_trunc = re.search(r'"reply_markdown"\s*:\s*"(.*)$', text, flags=re.DOTALL)
        extracted_md = m_trunc.group(1) if m_trunc else text
    else:
        extracted_md = m_reply.group(1)

    extracted_md = (
        extracted_md.replace("\\n", "\n")
        .replace('\\"', '"')
        .replace("\\\\", "\\")
        .strip()
    )
    m_spoken = re.search(r'"spoken_summary"\s*:\s*"((?:\\.|[^"\\])*)"', text)
    spoken_clean = m_spoken.group(1).replace('\\"', '"') if m_spoken else re.sub(r"\$[^$]*\$", "", extracted_md)[:220].strip()

    return {
        "reply_markdown": extracted_md,
        "spoken_summary": spoken_clean,
        "tags": {
            "branch": "Hình học" if "tam giác" in extracted_md.lower() else "Đại số",
            "chapter_id": "",
            "skill": "Câu hỏi tự do",
            "grade_origin": 10,
            "error_type": "none",
            "is_correct": None,
        },
        "diagram": None,
        "follow_up_hint": "Nếu còn chỗ nào chưa hiểu, em hỏi lại thầy nhé!",
    }


def _normalize_tags(tags: dict[str, Any] | None) -> dict[str, Any]:
    t = tags if isinstance(tags, dict) else {}
    branch = str(t.get("branch") or "Đại số").strip()
    if branch not in ALLOWED_BRANCHES:
        branch = "Đại số"
    try:
        grade = int(t.get("grade_origin") or 10)
    except (ValueError, TypeError):
        grade = 10
    if grade not in (6, 7, 8, 9, 10):
        grade = 10
    err = str(t.get("error_type") or "none").strip()
    if err not in ("concept", "calculation", "sign", "formula", "reading", "none"):
        err = "none"
    is_correct = t.get("is_correct")
    if is_correct is True:
        ic_val: int | None = 1
    elif is_correct is False:
        ic_val = 0
    else:
        ic_val = None
    return {
        "branch": branch,
        "chapter_id": str(t.get("chapter_id") or "")[:20],
        "skill": str(t.get("skill") or "Kiến thức chung")[:120],
        "grade_origin": grade,
        "error_type": err,
        "is_correct": ic_val,
    }


def _normalize_diagram(diag: Any) -> dict[str, Any] | None:
    """Validate and clean diagram JSON so the frontend SVG renderer never crashes."""
    if not isinstance(diag, dict):
        return None
    points_raw = diag.get("points") or []
    funcs_raw = diag.get("functions") or []
    circles_raw = diag.get("circles") or []
    if not points_raw and not funcs_raw and not circles_raw:
        return None

    def _num(v: Any, default: float = 0.0) -> float:
        try:
            f = float(v)
            if f != f or abs(f) > 1e6:  # NaN or absurd
                return default
            return round(f, 4)
        except (TypeError, ValueError):
            return default

    def _step(v: Any) -> int:
        try:
            return max(1, min(10, int(v)))
        except (TypeError, ValueError):
            return 1

    points = []
    for p in points_raw:
        if isinstance(p, dict) and p.get("id"):
            pid = str(p["id"]).strip()[:20]
            points.append({
                "id": pid,
                "x": _num(p.get("x")),
                "y": _num(p.get("y")),
                "label": str(p.get("label") if p.get("label") is not None else pid)[:32],
                "color": str(p.get("color") or "primary"),
                "step": _step(p.get("step", 1)),
            })

    segments = []
    for s in diag.get("segments") or []:
        if isinstance(s, dict) and s.get("from") and s.get("to"):
            segments.append({
                "from": str(s["from"]).strip(),
                "to": str(s["to"]).strip(),
                "style": "dashed" if s.get("style") == "dashed" else "solid",
                "color": str(s.get("color") or "primary"),
                "label": str(s.get("label") or "")[:40],
                "ticks": int(s.get("ticks") or 0) if str(s.get("ticks") or "0").isdigit() else 0,
                "step": _step(s.get("step", 1)),
            })

    vectors = []
    for v in diag.get("vectors") or []:
        if isinstance(v, dict) and v.get("from") and v.get("to"):
            vectors.append({
                "from": str(v["from"]).strip(),
                "to": str(v["to"]).strip(),
                "color": str(v.get("color") or "blue"),
                "label": str(v.get("label") or "")[:40],
                "step": _step(v.get("step", 1)),
            })

    polygons = []
    for poly in diag.get("polygons") or []:
        if isinstance(poly, dict) and isinstance(poly.get("points"), list) and len(poly["points"]) >= 3:
            polygons.append({
                "points": [str(pid).strip() for pid in poly["points"]],
                "color": str(poly.get("color") or "accent"),
                "step": _step(poly.get("step", 1)),
            })

    circles = []
    for c in circles_raw:
        if isinstance(c, dict) and _num(c.get("r"), 0) > 0:
            circles.append({
                "cx": _num(c.get("cx")),
                "cy": _num(c.get("cy")),
                "r": _num(c.get("r"), 1.0),
                "style": "dashed" if c.get("style") == "dashed" else "solid",
                "color": str(c.get("color") or "blue"),
                "label": str(c.get("label") or "")[:32],
                "step": _step(c.get("step", 1)),
            })

    angles = []
    for a in diag.get("angles") or []:
        if isinstance(a, dict) and a.get("at") and a.get("from") and a.get("to"):
            angles.append({
                "at": str(a["at"]).strip(),
                "from": str(a["from"]).strip(),
                "to": str(a["to"]).strip(),
                "right": bool(a.get("right", False)),
                "label": str(a.get("label") or "")[:20],
                "color": str(a.get("color") or "accent"),
                "step": _step(a.get("step", 1)),
            })

    functions = []
    for fn in funcs_raw:
        if isinstance(fn, dict) and fn.get("expr"):
            expr = str(fn["expr"]).strip()[:120]
            functions.append({
                "expr": expr,
                "x_min": _num(fn.get("x_min"), -6.0),
                "x_max": _num(fn.get("x_max"), 6.0),
                "color": str(fn.get("color") or "primary"),
                "label": str(fn.get("label") or "")[:40],
                "step": _step(fn.get("step", 1)),
            })

    annotations = []
    for ann in diag.get("annotations") or []:
        if isinstance(ann, dict) and ann.get("text"):
            annotations.append({
                "x": _num(ann.get("x")),
                "y": _num(ann.get("y")),
                "text": str(ann["text"])[:60],
                "color": str(ann.get("color") or "danger"),
                "step": _step(ann.get("step", 1)),
            })

    steps = []
    for st in diag.get("steps") or []:
        if isinstance(st, dict) and st.get("caption"):
            steps.append({
                "step": _step(st.get("step", len(steps) + 1)),
                "caption": str(st["caption"])[:240],
            })
    steps.sort(key=lambda x: x["step"])

    return {
        "title": str(diag.get("title") or "Hình minh họa từng bước")[:100],
        "show_axes": bool(diag.get("show_axes", False)),
        "steps": steps,
        "points": points,
        "segments": segments,
        "vectors": vectors,
        "polygons": polygons,
        "circles": circles,
        "angles": angles,
        "functions": functions,
        "annotations": annotations,
    }


def call_gemini_tutor(
    *,
    api_key: str,
    model: str = "gemini-helium",
    mode: str = "socratic",
    user_text: str = "",
    lesson_context: str = "",
    history: list[dict[str, Any]] | None = None,
    image_bytes: bytes | None = None,
    image_mime: str = "image/jpeg",
    audio_bytes: bytes | None = None,
    audio_mime: str = "audio/webm",
) -> dict[str, Any]:
    """Call Gemini generateContent REST API with text + optional image/audio."""
    if not api_key:
        raise ValueError(
            "Chưa có Gemini API Key. Hãy mở mục Cài đặt và dán GEMINI_API_KEY của phụ huynh để bật gia sư AI."
        )

    # Guard against deprecated model strings
    if model.startswith(("gemini-2.5", "gemini-2.0", "gemini-1.5")):
        model = "gemini-3.5-flash-lite"

    contents: list[dict[str, Any]] = []
    # Include last 6 turns of session history for continuity
    for msg in (history or [])[-6:]:
        role = "user" if msg.get("role") == "user" else "model"
        txt = (msg.get("content") or "").strip()
        if txt:
            contents.append({"role": role, "parts": [{"text": txt[:2000]}]})

    mode_label = {
        "socratic": "socratic (gợi mở từng bước, kèm hình vẽ minh họa từng bước nếu là bài hình/vectơ/tọa độ/đồ thị)",
        "direct": "direct (giải chi tiết từng bước + giải thích vì sao, kèm hình vẽ minh họa từng bước nếu có yếu tố hình học/đồ thị)",
        "visual": "visual (ƯU TIÊN VẼ HÌNH MINH HỌA TRỰC QUAN TỪNG BƯỚC: bắt buộc sinh object diagram thật chi tiết, rõ tọa độ, đường phụ nét đứt, góc vuông, tô màu tam giác và giải thích gắn liền với Bước 1, Bước 2, Bước 3 trên hình)",
        "handwriting": "handwriting (chấm bài làm viết tay của em, tìm bước sai đầu tiên, kèm hình vẽ minh họa chuẩn nếu bài có hình)",
    }.get(mode, "socratic")

    parts: list[dict[str, Any]] = []
    header = f"[Chế độ: {mode_label}]"
    if lesson_context:
        header += f"\n[Ngữ cảnh bài học đang mở: {lesson_context}]"
    if user_text.strip():
        parts.append({"text": f"{header}\nCâu hỏi của em: {user_text.strip()}"})
    elif audio_bytes:
        parts.append(
            {
                "text": f"{header}\nEm đang hỏi bằng giọng nói tiếng Việt trong file âm thanh đính kèm. Hãy lắng nghe kỹ và trả lời thật dễ hiểu."
            }
        )
    elif image_bytes:
        parts.append(
            {
                "text": f"{header}\nEm gửi ảnh bài toán đính kèm. Hãy đọc kỹ đề/bài làm trong ảnh và hướng dẫn em thật cặn kẽ."
            }
        )
    else:
        parts.append({"text": f"{header}\nEm chào thầy ạ."})

    if image_bytes:
        parts.append(
            {
                "inline_data": {
                    "mime_type": image_mime or "image/jpeg",
                    "data": base64.b64encode(image_bytes).decode("ascii"),
                }
            }
        )

    if audio_bytes:
        parts.append(
            {
                "inline_data": {
                    "mime_type": audio_mime or "audio/webm",
                    "data": base64.b64encode(audio_bytes).decode("ascii"),
                }
            }
        )

    contents.append({"role": "user", "parts": parts})

    payload: dict[str, Any] = {
        "system_instruction": {"parts": [{"text": SYSTEM_INSTRUCTION}]},
        "contents": contents,
        "generationConfig": {
            "temperature": 0.3,
            "maxOutputTokens": 8192,
            "responseMimeType": "application/json",
        },
    }

    headers = {"x-goog-api-key": api_key, "Content-Type": "application/json"}

    # Try chosen model first, then fast fallback if congested (503 / timeout)
    candidates_models = [model]
    for fb in ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-helium"):
        if fb not in candidates_models:
            candidates_models.append(fb)

    data = None
    last_err = ""
    for m in candidates_models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
        try:
            with httpx.Client(timeout=20.0) as client:
                resp = client.post(url, headers=headers, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                break
            last_err = f"{m} lỗi ({resp.status_code}): {resp.text[:250]}"
            if resp.status_code not in (429, 500, 502, 503, 504):
                break
        except Exception as exc:
            last_err = f"{m} timeout/lỗi: {exc}"

    if data is None:
        raise RuntimeError(last_err or "Không gọi được Gemini API.")

    candidates = data.get("candidates") or []
    if not candidates:
        raise RuntimeError("Gemini không trả về nội dung.")
    part_list = candidates[0].get("content", {}).get("parts") or []
    raw_text = "".join(p.get("text", "") for p in part_list)
    parsed = _extract_json(raw_text)
    parsed["tags"] = _normalize_tags(parsed.get("tags"))
    parsed["diagram"] = resolve_diagram(parsed.get("diagram"))
    parsed["reply_markdown"] = str(parsed.get("reply_markdown") or "").strip()
    parsed["spoken_summary"] = str(parsed.get("spoken_summary") or "").strip()
    parsed["follow_up_hint"] = str(parsed.get("follow_up_hint") or "").strip()
    return parsed


def _convert_to_wav16k(audio_bytes: bytes, input_ext: str = ".webm") -> tuple[bytes, str]:
    """Convert browser audio (webm/mp4/ogg/wav) to tiny 16kHz mono WAV via ffmpeg for reliable STT."""
    ffmpeg = shutil.which("ffmpeg") or "/usr/local/bin/ffmpeg"
    if not ffmpeg or not os.path.exists(ffmpeg):
        return audio_bytes, "audio/wav" if input_ext == ".wav" else "audio/webm"
    try:
        with tempfile.TemporaryDirectory() as td:
            in_path = Path(td) / f"in{input_ext}"
            out_path = Path(td) / "out.wav"
            in_path.write_bytes(audio_bytes)
            proc = subprocess.run(
                [ffmpeg, "-y", "-i", str(in_path), "-ac", "1", "-ar", "16000", "-f", "wav", str(out_path)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=15,
            )
            if proc.returncode == 0 and out_path.exists() and out_path.stat().st_size > 200:
                return out_path.read_bytes(), "audio/wav"
    except Exception:
        pass
    return audio_bytes, "audio/wav" if input_ext == ".wav" else "audio/webm"


def transcribe_audio_gemini(
    api_key: str,
    audio_bytes: bytes,
    audio_mime: str = "audio/webm",
) -> str:
    """Fast, accurate Vietnamese math STT using gemini-transcribe-1 (fallback: gemini-3.5-flash-lite)."""
    if not api_key:
        raise ValueError("Chưa có Gemini API Key để nhận diện giọng nói.")
    if not audio_bytes or len(audio_bytes) < 200:
        raise ValueError("Đoạn ghi âm rỗng hoặc quá ngắn.")

    mime_clean = (audio_mime or "audio/webm").split(";")[0].strip().lower()
    ext = (
        ".mp4" if "mp4" in mime_clean or "m4a" in mime_clean
        else ".ogg" if "ogg" in mime_clean
        else ".wav" if "wav" in mime_clean
        else ".webm"
    )
    wav_bytes, final_mime = _convert_to_wav16k(audio_bytes, ext)
    b64 = base64.b64encode(wav_bytes).decode("ascii")

    prompt = (
        "Chép lại chính xác câu nói tiếng Việt (có thể chứa thuật ngữ/biểu thức Toán lớp 10) "
        "trong file âm thanh này. Chỉ trả về đúng câu văn bản đã nghe được, không thêm giải thích hay dấu ngoặc."
    )
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": final_mime, "data": b64}},
                ],
            }
        ],
        "generationConfig": {"temperature": 0.0},
    }
    headers = {"x-goog-api-key": api_key, "Content-Type": "application/json"}

    last_err = ""
    for model in ("gemini-transcribe-1", "gemini-3.5-flash-lite"):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            with httpx.Client(timeout=25.0) as client:
                resp = client.post(url, headers=headers, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                cands = data.get("candidates") or []
                if cands:
                    parts = cands[0].get("content", {}).get("parts") or []
                    text = "".join(p.get("text", "") for p in parts).strip()
                    if text:
                        return text
                last_err = f"{model} không nghe thấy tiếng nói."
            else:
                last_err = f"{model} lỗi HTTP {resp.status_code}: {resp.text[:180]}"
        except Exception as exc:
            last_err = f"{model} lỗi: {exc}"
    raise RuntimeError(last_err or "Không chuyển được giọng nói thành văn bản.")


def verify_equation_sympy(expr_str: str) -> dict[str, Any]:
    """Safe local SymPy check for a linear/quadratic equation in x (strict allowlist, no arbitrary eval)."""
    try:
        import sympy as sp  # type: ignore
        from sympy.parsing.sympy_parser import parse_expr  # type: ignore

        raw = (expr_str or "").strip()
        if not raw or len(raw) > 120:
            return {"ok": False, "error": "Phương trình quá dài hoặc rỗng (tối đa 120 ký tự)."}
        # Strict allowlist: digits, x, arithmetic ops, parens, dot, equals, spaces
        if not re.fullmatch(r"[0-9xX+\-*/^().=\s]+", raw):
            return {"ok": False, "error": "Chỉ hỗ trợ ẩn x, số và phép toán cơ bản (+, -, *, /, ^, ngoặc)."}
        s = raw.replace("X", "x").replace("^", "**")
        if s.count("=") != 1:
            return {"ok": False, "error": "Phương trình cần đúng một dấu '='."}
        lhs_s, rhs_s = s.split("=", 1)
        if not lhs_s.strip() or not rhs_s.strip():
            return {"ok": False, "error": "Hai vế phương trình không được để trống."}
        x = sp.Symbol("x")
        safe_locals = {"x": x}
        safe_globals = {
            "__builtins__": {},
            "Integer": sp.Integer,
            "Float": sp.Float,
            "Rational": sp.Rational,
            "Symbol": sp.Symbol,
        }
        eq = sp.Eq(
            parse_expr(lhs_s, local_dict=safe_locals, global_dict=safe_globals, evaluate=True),
            parse_expr(rhs_s, local_dict=safe_locals, global_dict=safe_globals, evaluate=True),
        )
        sols = sp.solve(eq, x)
        return {
            "ok": True,
            "equation": sp.latex(eq),
            "solutions": [str(sol) for sol in sols],
            "solutions_latex": [sp.latex(sol) for sol in sols],
        }
    except Exception as exc:
        return {"ok": False, "error": f"Không đọc được phương trình: {exc}"}
