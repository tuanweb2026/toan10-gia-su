/* Gia Sư Toán 10 (GDPT 2018) — Frontend SPA */
const state = {
  meta: null,
  chapters: [],
  currentLesson: null,
  currentLessonProgress: null,
  tutorMode: "socratic",
  currentSessionId: 0,
  chatLessonId: "",
  chatLessonLabel: "",
  pendingImage: null,
  pendingAudio: null,
  mediaRecorder: null,
  audioChunks: [],
  speechRecognizer: null,
  recordTimer: null,
  recordSeconds: 0,
  isRecording: false,
  isSending: false,
  selectedMicId: localStorage.getItem("toan10_mic_id") || "",
  micTestStream: null,
  micTestRaf: null,
};

// --- Helpers ---
function esc(s) {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function renderMd(md) {
  if (!md) return "";
  // Preserve math blocks while formatting basic markdown
  const placeholders = [];
  let text = String(md).replace(/(\$\$[\s\S]*?\$\$|\$[^$\n]+\$)/g, (m) => {
    const idx = placeholders.push(m) - 1;
    return `@@MATH_${idx}@@`;
  });
  text = esc(text);
  text = text.replace(/^### (.+)$/gm, "<h3>$1</h3>");
  text = text.replace(/^## (.+)$/gm, "<h3>$1</h3>");
  text = text.replace(/^&gt; (.+)$/gm, "<blockquote>$1</blockquote>");
  text = text.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  text = text.replace(/\*(.+?)\*/g, "<em>$1</em>");
  text = text.replace(/`([^`]+)`/g, "<code>$1</code>");
  // Lists
  text = text.replace(/^- (.+)$/gm, "<li>$1</li>");
  text = text.replace(/^\d+\. (.+)$/gm, "<li>$1</li>");
  text = text.replace(/(<li>[\s\S]*?<\/li>\n?)+/g, (m) => `<ul>${m}</ul>`);
  text = text.replace(/\n{2,}/g, "<br/><br/>").replace(/\n/g, "<br/>");
  // Restore math
  text = text.replace(/@@MATH_(\d+)@@/g, (_, i) => placeholders[Number(i)]);
  return text;
}

function renderMath(el) {
  if (!el || typeof window.renderMathInElement !== "function") return;
  try {
    window.renderMathInElement(el, {
      delimiters: [
        { left: "$$", right: "$$", display: true },
        { left: "$", right: "$", display: false },
        { left: "\\(", right: "\\)", display: false },
        { left: "\\[", right: "\\]", display: true },
      ],
      throwOnError: false,
    });
  } catch (_) {}
}

async function api(url, opts = {}) {
  const headers = new Headers(opts.headers || {});
  const localKey = (localStorage.getItem("toan10_gemini_key") || "").trim();
  if (localKey && !headers.has("X-Gemini-Api-Key")) {
    headers.set("X-Gemini-Api-Key", localKey);
  }
  const pin = (localStorage.getItem("toan10_app_pin") || "").trim();
  if (pin && !headers.has("X-App-Pin")) {
    headers.set("X-App-Pin", pin);
  }
  const res = await fetch(url, { ...opts, headers });
  const ct = res.headers.get("content-type") || "";
  if (ct.includes("application/json")) {
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || data.detail || `Lỗi ${res.status}`);
    return data;
  }
  if (!res.ok) throw new Error(`Lỗi ${res.status}`);
  return res;
}

// --- Navigation ---
function switchView(name) {
  document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
  document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
  const target = document.getElementById(`view-${name}`);
  if (target) target.classList.add("active");
  const btn = document.querySelector(`.nav-btn[data-view="${name}"]`);
  if (btn) btn.classList.add("active");

  if (name === "home") loadHome();
  if (name === "roadmap") loadRoadmap();
  if (name === "tips") renderMath(document.getElementById("view-tips"));
  if (name === "tutor") loadChatSessions();
  if (name === "diagnostic") loadDiagnostic();
  if (name === "insights") loadInsights();
  if (name === "settings") fillSettingsForm();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

document.querySelectorAll(".nav-btn").forEach((btn) => {
  btn.addEventListener("click", () => switchView(btn.dataset.view));
});

// --- Meta & Status ---
async function loadMeta() {
  const data = await api("/api/meta");
  state.meta = data;
  document.getElementById("student-name-label").textContent = data.settings.student_name || "em";
  document.getElementById("roadmap-textbook").value = data.settings.textbook || "kntt";

  const keyPill = document.getElementById("key-pill");
  const keyText = document.getElementById("key-pill-text");
  keyPill.querySelector(".dot").className = "dot " + (data.has_gemini_key ? "ok" : "warn");
  keyText.textContent = data.has_gemini_key ? `Gemini: Đã kết nối` : `Gemini: Chưa có Key`;

  const ttsPill = document.getElementById("tts-pill");
  const ttsText = document.getElementById("tts-pill-text");
  const ts = data.tts?.status || "idle";
  ttsPill.querySelector(".dot").className = "dot " + (ts === "ready" ? "ok" : ts === "loading" ? "warn" : "");
  ttsText.textContent =
    ts === "ready" ? "Thiền Tâm Đức: Sẵn sàng" : ts === "loading" ? "Thiền Tâm Đức: Đang nạp..." : "Thiền Tâm Đức: Sẵn gọi";

  document.getElementById("lan-hint").textContent = `Mở trên điện thoại (cùng Wi-Fi): ${data.lan_url}`;
}

// --- Home ---
async function loadHome() {
  const [cur, ins] = await Promise.all([api("/api/curriculum"), api("/api/insights")]);
  state.chapters = cur.chapters;

  const pct = Math.round((ins.completed_lessons * 100) / Math.max(1, ins.total_lessons));
  document.getElementById("home-stats").innerHTML = `
    <div class="stat-card">
      <div class="stat-val">${ins.completed_lessons}/${ins.total_lessons}</div>
      <div class="stat-label">Bài học đã nắm vững (${pct}%)</div>
    </div>
    <div class="stat-card">
      <div class="stat-val">${ins.total_interactions}</div>
      <div class="stat-label">Lượt hỏi bài &amp; luyện tập</div>
    </div>
    <div class="stat-card">
      <div class="stat-val">${ins.bookmarked.length}</div>
      <div class="stat-label">Bài học đang đánh dấu ôn lại</div>
    </div>
  `;

  const base = cur.chapters.find((c) => c.id === "base");
  const baseLessons = (base?.lessons || []).slice(0, 4);
  document.getElementById("home-base-lessons").innerHTML = baseLessons
    .map(
      (l) => `
      <div class="lesson-mini" onclick="openLesson('${l.id}')">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span class="badge ${l.status === "completed" ? "done" : "warn"}">${l.code} · Gốc lớp ${l.grade_origin}</span>
          <span class="muted">${l.duration_min} phút</span>
        </div>
        <strong>${esc(l.title)}</strong>
        <span class="muted">${esc(l.summary)}</span>
      </div>`
    )
    .join("");
  renderMath(document.getElementById("home-base-lessons"));
}

async function runSympyVerify() {
  const eq = document.getElementById("sympy-input").value.trim();
  const out = document.getElementById("sympy-output");
  if (!eq) return;
  out.innerHTML = `<span class="muted">Đang tính...</span>`;
  try {
    const res = await api("/api/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ equation: eq }),
    });
    if (!res.ok) {
      out.innerHTML = `<span style="color:var(--danger);">⚠️ ${esc(res.error)}</span>`;
      return;
    }
    const sols = res.solutions_latex.length ? res.solutions_latex.map((s) => `$x = ${s}$`).join(", \\quad ") : "Vô nghiệm";
    out.innerHTML = `Phương trình: $${res.equation}$ <br/><strong>Nghiệm chính xác:</strong> ${sols}`;
    renderMath(out);
  } catch (e) {
    out.innerHTML = `<span style="color:var(--danger);">${esc(e.message)}</span>`;
  }
}

// --- Roadmap ---
async function loadRoadmap() {
  const data = await api("/api/curriculum");
  state.chapters = data.chapters;
  const wrap = document.getElementById("roadmap-container");
  wrap.innerHTML = data.chapters
    .map(
      (ch) => `
      <div class="chapter-card">
        <div class="chapter-head">
          <div>
            <h3>${esc(ch.display_title)}</h3>
            <div class="chapter-goal">${esc(ch.goal)}</div>
          </div>
          <span class="badge ${ch.completed_count === ch.total_count && ch.total_count > 0 ? "done" : ""}">
            ${ch.completed_count}/${ch.total_count} xong
          </span>
        </div>
        ${ch.lessons
          .map(
            (l) => `
            <div class="lesson-row" onclick="openLesson('${l.id}')">
              <div>
                <strong>${l.code}:</strong> ${esc(l.title)}
                ${l.bookmarked ? '<span class="badge warn">★ Đã đánh dấu</span>' : ""}
                <div class="muted">${esc(l.summary)}</div>
              </div>
              <div style="text-align:right;min-width:96px;">
                <span class="badge ${l.status === "completed" ? "done" : l.status === "learning" ? "warn" : ""}">
                  ${l.status === "completed" ? "✓ Đã hiểu" : l.status === "learning" ? "Đang học" : "Chưa học"}
                </span>
                <div class="muted" style="margin-top:4px;">${l.duration_min} phút</div>
              </div>
            </div>`
          )
          .join("")}
      </div>`
    )
    .join("");
  renderMath(wrap);
}

async function changeTextbook(tb) {
  await api("/api/settings", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ textbook: tb }),
  });
  await loadMeta();
  await loadRoadmap();
}

// --- Lesson Detail ---
async function openLesson(id) {
  const data = await api(`/api/lesson/${id}`);
  state.currentLesson = data.lesson;
  state.currentLessonProgress = data.progress;
  switchView("lesson");

  const l = data.lesson;
  const p = data.progress;
  document.getElementById("btn-bookmark").textContent = p.bookmarked ? "★ Đã đánh dấu" : "☆ Đánh dấu";
  document.getElementById("btn-complete").textContent = p.status === "completed" ? "✓ Đã hoàn thành" : "✓ Đã hiểu bài này";

  const body = document.getElementById("lesson-body");
  body.innerHTML = `
    <span class="badge">${esc(data.chapter?.code || "")} · ${esc(l.branch)} · ${l.duration_min} phút</span>
    <h1>${esc(l.code)}: ${esc(l.title)}</h1>
    <p class="muted">${esc(l.summary)}</p>
    <hr style="border:0;border-top:1px solid var(--border);margin:14px 0;" />
    <div>${renderMd(l.content_md)}</div>
  `;
  renderMath(body);

  const qWrap = document.getElementById("lesson-quiz");
  const quiz = l.quiz || [];
  if (!quiz.length) {
    qWrap.style.display = "none";
    return;
  }
  qWrap.style.display = "block";
  qWrap.innerHTML = `
    <h3>Luyện tập nhanh (${quiz.length} câu)</h3>
    ${quiz
      .map(
        (q, qi) => `
        <div class="quiz-item" data-qi="${qi}">
          <div><strong>Câu ${qi + 1}:</strong> ${renderMd(q.q)}</div>
          ${q.options
            .map(
              (opt, oi) => `
              <label class="quiz-opt">
                <input type="radio" name="lq_${qi}" value="${oi}" />
                <span>${renderMd(opt)}</span>
              </label>`
            )
            .join("")}
          <div class="muted" id="lq-explain-${qi}" style="margin-top:8px;"></div>
        </div>`
      )
      .join("")}
    <button class="btn btn-primary" onclick="submitLessonQuiz()">Chấm bài ngay</button>
    <span id="lq-score" style="margin-left:12px;font-weight:700;"></span>
  `;
  renderMath(qWrap);
}

async function toggleBookmark() {
  if (!state.currentLesson) return;
  const next = !state.currentLessonProgress?.bookmarked;
  const data = await api(`/api/lesson/${state.currentLesson.id}/progress`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ bookmarked: next }),
  });
  state.currentLessonProgress = data.progress;
  document.getElementById("btn-bookmark").textContent = next ? "★ Đã đánh dấu" : "☆ Đánh dấu";
}

async function markLessonComplete() {
  if (!state.currentLesson) return;
  const data = await api(`/api/lesson/${state.currentLesson.id}/progress`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status: "completed" }),
  });
  state.currentLessonProgress = data.progress;
  document.getElementById("btn-complete").textContent = "✓ Đã hoàn thành";
}

function listenLessonIntro() {
  if (!state.currentLesson) return;
  speakText(state.currentLesson.spoken_intro || state.currentLesson.summary);
}

function askAboutCurrentLesson() {
  if (!state.currentLesson) return;
  state.chatLessonId = state.currentLesson.id;
  state.chatLessonLabel = `${state.currentLesson.code}: ${state.currentLesson.title}`;
  switchView("tutor");
  const bar = document.getElementById("chat-context-bar");
  bar.style.display = "flex";
  bar.innerHTML = `<span>📖 Đang hỏi trong ngữ cảnh bài: <strong>${esc(state.chatLessonLabel)}</strong></span><button class="link-btn" onclick="clearChatContext()">Bỏ</button>`;
}

function clearChatContext() {
  state.chatLessonId = "";
  state.chatLessonLabel = "";
  document.getElementById("chat-context-bar").style.display = "none";
}

async function submitLessonQuiz() {
  const l = state.currentLesson;
  if (!l) return;
  const answers = (l.quiz || []).map((_, qi) => {
    const picked = document.querySelector(`input[name="lq_${qi}"]:checked`);
    return picked ? Number(picked.value) : -1;
  });
  const res = await api(`/api/lesson/${l.id}/quiz`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ answers }),
  });
  res.results.forEach((r) => {
    const box = document.getElementById(`lq-explain-${r.index}`);
    box.innerHTML = r.correct
      ? `<span style="color:var(--primary);">✓ Chính xác! ${renderMd(r.explain)}</span>`
      : `<span style="color:var(--danger);">✗ Chưa đúng. ${renderMd(r.explain)}</span>`;
    renderMath(box);
  });
  document.getElementById("lq-score").textContent = `Kết quả: ${res.score}/${res.total} (${res.percent}%)`;
}

// --- Diagnostic ---
async function loadDiagnostic() {
  const data = await api("/api/diagnostic");
  const wrap = document.getElementById("diagnostic-body");
  wrap.innerHTML = `
    <div class="panel">
      ${data.questions
        .map(
          (q, qi) => `
          <div class="quiz-item">
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <strong>Câu ${qi + 1}:</strong>
              <span class="badge">Gốc lớp ${q.grade_origin}</span>
            </div>
            <div style="margin:6px 0;">${renderMd(q.q)}</div>
            ${q.options
              .map(
                (opt, oi) => `
                <label class="quiz-opt">
                  <input type="radio" name="diag_${qi}" value="${oi}" />
                  <span>${renderMd(opt)}</span>
                </label>`
              )
              .join("")}
            <div class="muted" id="diag-exp-${qi}" style="margin-top:6px;"></div>
          </div>`
        )
        .join("")}
      <button class="btn btn-primary" onclick="submitDiagnostic()">Xem kết quả &amp; lộ trình vá lỗ hổng</button>
      <div id="diag-result" style="margin-top:16px;"></div>
    </div>
  `;
  renderMath(wrap);
}

async function submitDiagnostic() {
  const items = document.querySelectorAll('[id^="diag-exp-"]').length;
  const answers = Array.from({ length: items }, (_, qi) => {
    const picked = document.querySelector(`input[name="diag_${qi}"]:checked`);
    return picked ? Number(picked.value) : -1;
  });
  const res = await api("/api/diagnostic/submit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ answers }),
  });
  res.results.forEach((r, qi) => {
    const el = document.getElementById(`diag-exp-${qi}`);
    el.innerHTML = r.correct
      ? `<span style="color:var(--primary);">✓ Vững rồi! ${renderMd(r.explain)}</span>`
      : `<span style="color:var(--danger);">✗ Cần ôn lại (${esc(r.skill)}). ${renderMd(r.explain)}</span>`;
    renderMath(el);
  });
  const out = document.getElementById("diag-result");
  const recs = res.recommended_lessons
    .map(
      (l) => `
      <div class="lesson-row" onclick="openLesson('${l.id}')">
        <div><strong>${l.code}: ${esc(l.title)}</strong><div class="muted">Để vá kỹ năng: ${esc(l.skill)}</div></div>
        <span class="badge warn">Ôn ngay →</span>
      </div>`
    )
    .join("");
  out.innerHTML = `
    <div class="panel soft">
      <h3>Em làm đúng ${res.score}/${res.total} câu (${res.percent}%)</h3>
      ${recs ? `<p class="muted">Thầy gợi ý em ưu tiên xem lại các bài gốc này trước:</p>${recs}` : `<p style="color:var(--primary);">Tuyệt vời! Nền tảng lớp 6–9 của em rất ổn, mình tự tin học tiếp Toán 10 nhé.</p>`}
    </div>
  `;
}

// --- Tutor Chat ---
document.querySelectorAll(".mode-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".mode-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    state.tutorMode = btn.dataset.mode;
    const hint = document.getElementById("composer-hint");
    if (state.tutorMode === "handwriting") {
      hint.textContent = "Chế độ Chấm bài làm tay: chụp vở nháp của em, thầy sẽ khen phần đúng và chỉ đúng bước đầu tiên bị sai.";
    } else if (state.tutorMode === "direct") {
      hint.textContent = "Chế độ Giải chi tiết: thầy trình bày đầy đủ từng bước và giải thích vì sao làm vậy.";
    } else {
      hint.textContent = "Chế độ Gợi mở từng bước: thầy đưa gợi ý nhẹ nhàng để em tự nghĩ trước khi xem lời giải.";
    }
  });
});

function openTutorQuick(kind) {
  switchView("tutor");
  if (kind === "handwriting") {
    document.querySelector('.mode-btn[data-mode="handwriting"]').click();
    document.getElementById("image-input").click();
  } else if (kind === "photo") {
    document.querySelector('.mode-btn[data-mode="socratic"]').click();
    document.getElementById("image-input").click();
  } else if (kind === "voice") {
    toggleVoiceRecord();
  }
}

async function compressImageIfNeeded(file) {
  if (!file || !file.type.startsWith("image/") || file.size < 900_000) return file;
  return new Promise((resolve) => {
    const img = new Image();
    const url = URL.createObjectURL(file);
    img.onload = () => {
      URL.revokeObjectURL(url);
      const maxDim = 1400;
      let { width, height } = img;
      if (width > maxDim || height > maxDim) {
        const ratio = Math.min(maxDim / width, maxDim / height);
        width = Math.round(width * ratio);
        height = Math.round(height * ratio);
      }
      const canvas = document.createElement("canvas");
      canvas.width = width;
      canvas.height = height;
      canvas.getContext("2d").drawImage(img, 0, 0, width, height);
      canvas.toBlob(
        (blob) => {
          if (!blob) return resolve(file);
          resolve(new File([blob], file.name.replace(/\.[^.]+$/, "") + ".jpg", { type: "image/jpeg" }));
        },
        "image/jpeg",
        0.82
      );
    };
    img.onerror = () => { URL.revokeObjectURL(url); resolve(file); };
    img.src = url;
  });
}

async function handleImagePicked(file) {
  if (!file) return;
  setMicHint("Đang chuẩn bị ảnh rõ nét...", "var(--accent)");
  state.pendingImage = await compressImageIfNeeded(file);
  setMicHint("✓ Đã đính kèm ảnh! Bấm Gửi để thầy phân tích.");
  showAttachmentPreview();
}

document.getElementById("image-input").addEventListener("change", (e) => handleImagePicked(e.target.files?.[0]));
const _camInput = document.getElementById("camera-input");
if (_camInput) _camInput.addEventListener("change", (e) => handleImagePicked(e.target.files?.[0]));

function showAttachmentPreview() {
  const box = document.getElementById("attachment-preview");
  if (!state.pendingImage && !state.pendingAudio) {
    box.style.display = "none";
    box.innerHTML = "";
    return;
  }
  box.style.display = "flex";
  let html = "";
  if (state.pendingImage) {
    const url = URL.createObjectURL(state.pendingImage);
    html += `<img src="${url}" alt="ảnh đính kèm" /><span>📷 ${esc(state.pendingImage.name)}</span>`;
  }
  if (state.pendingAudio) {
    html += `<span>🎤 Đã ghi âm câu hỏi (${Math.round(state.pendingAudio.size / 1024)} KB)</span>`;
  }
  html += `<button class="link-btn" style="margin-left:auto;" onclick="clearAttachments()">Xóa</button>`;
  box.innerHTML = html;
}

function clearAttachments() {
  state.pendingImage = null;
  state.pendingAudio = null;
  document.getElementById("image-input").value = "";
  showAttachmentPreview();
}

function setMicHint(msg, color = "") {
  const hint = document.getElementById("composer-hint");
  if (!hint) return;
  hint.textContent = msg;
  hint.style.color = color || "";
}

function startRecordTimer(prefix) {
  stopRecordTimer();
  state.recordSeconds = 0;
  setMicHint(`${prefix} (0s) — bấm ⏹ khi nói xong.`, "var(--danger)");
  state.recordTimer = setInterval(() => {
    state.recordSeconds += 1;
    setMicHint(`${prefix} (${state.recordSeconds}s) — bấm ⏹ khi nói xong.`, "var(--danger)");
  }, 1000);
}

function stopRecordTimer() {
  if (state.recordTimer) {
    clearInterval(state.recordTimer);
    state.recordTimer = null;
  }
}

function stopVoiceRecording() {
  stopRecordTimer();
  const btn = document.getElementById("mic-btn");
  if (state.speechRecognizer) {
    try {
      state.speechRecognizer.stop();
    } catch (_) {}
  }
  if (state.mediaRecorder && state.mediaRecorder.state !== "inactive") {
    try {
      state.mediaRecorder.stop();
    } catch (_) {}
  }
  state.isRecording = false;
  if (btn) {
    btn.classList.remove("recording");
    btn.textContent = "🎤";
    btn.title = "Hỏi bằng giọng nói";
  }
}

async function loadMicDevices() {
  const sel = document.getElementById("mic-device-select");
  if (!sel || !navigator.mediaDevices?.enumerateDevices) return;
  try {
    const devices = await navigator.mediaDevices.enumerateDevices();
    const mics = devices.filter((d) => d.kind === "audioinput");
    if (!mics.length) return;
    sel.innerHTML = `<option value="">Mặc định của trình duyệt</option>` +
      mics.map((m, i) => `<option value="${esc(m.deviceId)}">${esc(m.label || `Micro ${i + 1}`)}</option>`).join("");
    if (state.selectedMicId && mics.some((m) => m.deviceId === state.selectedMicId)) {
      sel.value = state.selectedMicId;
    } else {
      // Auto-prefer built-in MacBook microphone over virtual devices (e.g. BlackHole)
      const builtIn = mics.find((m) => /macbook|built-in|internal/i.test(m.label || ""));
      if (builtIn) {
        sel.value = builtIn.deviceId;
        state.selectedMicId = builtIn.deviceId;
      }
    }
  } catch (_) {}
}

function selectMicDevice(deviceId) {
  state.selectedMicId = deviceId || "";
  localStorage.setItem("toan10_mic_id", state.selectedMicId);
  const sel = document.getElementById("mic-device-select");
  const label = sel?.options?.[sel.selectedIndex]?.text || "Mặc định";
  setMicHint(`✓ Đã chọn micro: ${label}. Bấm "Kiểm tra mức âm" để thử nói xem thanh xanh có nhảy không!`, "var(--primary)");
}

function stopMicTest() {
  if (state.micTestRaf) cancelAnimationFrame(state.micTestRaf);
  state.micTestRaf = null;
  if (state.micTestStream) {
    state.micTestStream.getTracks().forEach((t) => t.stop());
    state.micTestStream = null;
  }
  const fill = document.getElementById("mic-meter-fill");
  if (fill) fill.style.width = "0%";
  const btn = document.getElementById("mic-test-btn");
  if (btn) btn.textContent = "Kiểm tra mức âm";
}

async function testSelectedMic() {
  if (state.micTestStream) {
    stopMicTest();
    return;
  }
  const btn = document.getElementById("mic-test-btn");
  const fill = document.getElementById("mic-meter-fill");
  try {
    const constraints = state.selectedMicId
      ? { audio: { deviceId: { exact: state.selectedMicId } } }
      : { audio: true };
    const stream = await navigator.mediaDevices.getUserMedia(constraints);
    state.micTestStream = stream;
    await loadMicDevices();
    btn.textContent = "Dừng thử";
    setMicHint("Hãy nói \"Alo 1 2 3\" — nếu thanh xanh bên cạnh nhảy là đúng micro rồi nhé!", "var(--primary)");

    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const src = ctx.createMediaStreamSource(stream);
    const analyser = ctx.createAnalyser();
    analyser.fftSize = 256;
    src.connect(analyser);
    const data = new Uint8Array(analyser.frequencyBinCount);

    const tick = () => {
      if (!state.micTestStream) return;
      analyser.getByteFrequencyData(data);
      const avg = data.reduce((a, b) => a + b, 0) / data.length;
      const pct = Math.min(100, Math.round((avg / 80) * 100));
      if (fill) fill.style.width = pct + "%";
      state.micTestRaf = requestAnimationFrame(tick);
    };
    tick();
  } catch (err) {
    setMicHint("⚠️ Không mở được micro này: " + err.message, "var(--danger)");
  }
}

async function startMediaRecorderFallback(reasonMsg = "") {
  const btn = document.getElementById("mic-btn");
  try {
    const constraints = state.selectedMicId
      ? { audio: { deviceId: { exact: state.selectedMicId } } }
      : { audio: true };
    const stream = await navigator.mediaDevices.getUserMedia(constraints);
    state.audioChunks = [];
    const preferredTypes = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4", "audio/ogg"];
    const chosenType = preferredTypes.find((t) => window.MediaRecorder?.isTypeSupported?.(t)) || "";
    const mr = chosenType ? new MediaRecorder(stream, { mimeType: chosenType }) : new MediaRecorder(stream);
    state.mediaRecorder = mr;

    mr.ondataavailable = (ev) => {
      if (ev.data && ev.data.size > 0) state.audioChunks.push(ev.data);
    };
    mr.onstop = () => {
      stopRecordTimer();
      stream.getTracks().forEach((t) => t.stop());
      const btnNow = document.getElementById("mic-btn");
      if (btnNow) {
        btnNow.classList.remove("recording");
        btnNow.textContent = "🎤";
      }
      state.isRecording = false;
      state.mediaRecorder = null;

      if (!state.audioChunks.length) {
        setMicHint("⚠️ Không thu được dữ liệu âm thanh. Em thử bấm 🎤 lại nhé.", "var(--danger)");
        return;
      }
      const mime = mr.mimeType || chosenType || "audio/webm";
      const ext = mime.includes("mp4") ? "mp4" : mime.includes("ogg") ? "ogg" : "webm";
      const blob = new Blob(state.audioChunks, { type: mime });
      if (blob.size < 400) {
        setMicHint("⚠️ Đoạn ghi âm quá ngắn. Em bấm 🎤 nói ít nhất 1–2 giây rồi bấm ⏹ nhé.", "var(--danger)");
        return;
      }
      state.pendingAudio = new File([blob], `cau_hoi.${ext}`, { type: mime });
      showAttachmentPreview();
      setMicHint("⏳ Tôi đang xử lý giọng nói của em...", "var(--primary)");
      sendChat();
    };

    mr.start(250);
    state.isRecording = true;
    btn.classList.add("recording");
    btn.textContent = "⏹";
    btn.title = "Bấm để dừng ghi âm và gửi";
    const label = reasonMsg ? `🎙️ ${reasonMsg} · Đang ghi âm` : "🎙️ Đang ghi âm giọng nói";
    startRecordTimer(label);
  } catch (err) {
    stopRecordTimer();
    state.isRecording = false;
    btn.classList.remove("recording");
    btn.textContent = "🎤";
    setMicHint("⚠️ Không mở được microphone: " + err.message + " (kiểm tra quyền Micro trên trình duyệt & macOS).", "var(--danger)");
  }
}

function attachLiveMeter(stream) {
  const fill = document.getElementById("mic-meter-fill");
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const src = ctx.createMediaStreamSource(stream);
    const analyser = ctx.createAnalyser();
    analyser.fftSize = 256;
    src.connect(analyser);
    const data = new Uint8Array(analyser.frequencyBinCount);
    state.micTestCtx = ctx;
    const tick = () => {
      if (!stream.active) {
        if (fill) fill.style.width = "0%";
        return;
      }
      analyser.getByteFrequencyData(data);
      const avg = data.reduce((a, b) => a + b, 0) / data.length;
      const pct = Math.min(100, Math.round((avg / 60) * 100));
      if (fill) fill.style.width = pct + "%";
      state.micTestRaf = requestAnimationFrame(tick);
    };
    tick();
  } catch (_) {}
}

function stopLiveMeter() {
  if (state.micTestRaf) {
    cancelAnimationFrame(state.micTestRaf);
    state.micTestRaf = null;
  }
  if (state.micTestCtx) {
    try { state.micTestCtx.close(); } catch (_) {}
    state.micTestCtx = null;
  }
  const fill = document.getElementById("mic-meter-fill");
  if (fill) fill.style.width = "0%";
}

async function startSelectedMicRecording() {
  const btn = document.getElementById("mic-btn");
  const input = document.getElementById("chat-input");
  const sel = document.getElementById("mic-device-select");
  const micName = sel?.options?.[sel.selectedIndex]?.text || "Micro mặc định";

  try {
    const constraints = state.selectedMicId
      ? { audio: { deviceId: { exact: state.selectedMicId }, echoCancellation: true, noiseSuppression: true } }
      : { audio: { echoCancellation: true, noiseSuppression: true } };
    const stream = await navigator.mediaDevices.getUserMedia(constraints);
    await loadMicDevices();

    state.audioChunks = [];
    const preferredTypes = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4", "audio/ogg"];
    const chosenType = preferredTypes.find((t) => window.MediaRecorder?.isTypeSupported?.(t)) || "";
    const mr = chosenType ? new MediaRecorder(stream, { mimeType: chosenType }) : new MediaRecorder(stream);
    state.mediaRecorder = mr;

    attachLiveMeter(stream);

    mr.ondataavailable = (ev) => {
      if (ev.data && ev.data.size > 0) state.audioChunks.push(ev.data);
    };

    mr.onstop = async () => {
      stopRecordTimer();
      stopLiveMeter();
      stream.getTracks().forEach((t) => t.stop());
      state.isRecording = false;
      state.mediaRecorder = null;
      btn.classList.remove("recording");
      btn.textContent = "🎤";
      btn.title = "Hỏi bằng giọng nói";

      if (!state.audioChunks.length) {
        setMicHint("⚠️ Chưa thu được dữ liệu âm thanh. Em bấm 🎤 nói lại nhé.", "var(--danger)");
        return;
      }

      const mime = mr.mimeType || chosenType || "audio/webm";
      const ext = mime.includes("mp4") ? "mp4" : mime.includes("ogg") ? "ogg" : "webm";
      const blob = new Blob(state.audioChunks, { type: mime });
      if (blob.size < 400) {
        setMicHint("⚠️ Đoạn ghi âm quá ngắn. Em bấm 🎤 nói ít nhất 1–2 giây rồi bấm ⏹ nhé.", "var(--danger)");
        return;
      }

      // Hiện trạng thái rõ ràng ngay lập tức khi đang chuyển giọng nói thành chữ
      const box = document.getElementById("chat-messages");
      const sttBubble = document.createElement("div");
      sttBubble.className = "msg assistant processing";
      sttBubble.innerHTML = `<div class="msg-meta">Hệ thống giọng nói</div><div class="msg-body">⏳ Tôi đang xử lý giọng nói (${Math.round(blob.size / 1024)} KB)<span class="typing-dots"></span></div>`;
      box.appendChild(sttBubble);
      box.scrollTop = box.scrollHeight;
      setMicHint("⏳ Tôi đang xử lý giọng nói thành chữ tiếng Việt...", "var(--accent)");

      try {
        const fd = new FormData();
        fd.append("audio", new File([blob], `cau_hoi.${ext}`, { type: mime }));
        const res = await api("/api/stt", { method: "POST", body: fd });
        sttBubble.remove();
        const heard = (res.text || "").trim();
        if (!heard) {
          setMicHint("⚠️ Không nhận diện được lời nói. Em thử nói gần micro hơn nhé.", "var(--danger)");
          return;
        }
        input.value = heard;
        setMicHint(`✓ Đã nghe: "${heard}" — Tôi đang gửi tới Thầy Tâm Đức...`, "var(--primary)");
        sendChat();
      } catch (err) {
        sttBubble.remove();
        setMicHint("⚠️ Lỗi nhận diện giọng nói: " + err.message, "var(--danger)");
      }
    };

    mr.start(200);
    state.isRecording = true;
    btn.classList.add("recording");
    btn.textContent = "⏹";
    btn.title = "Bấm để dừng ghi âm và gửi";
    startRecordTimer(`🔴 Đang ghi từ ${micName}`);
  } catch (err) {
    stopRecordTimer();
    stopLiveMeter();
    state.isRecording = false;
    btn.classList.remove("recording");
    btn.textContent = "🎤";
    setMicHint("⚠️ Không mở được microphone: " + err.message, "var(--danger)");
  }
}

async function toggleVoiceRecord() {
  stopMicTest();
  if (state.isRecording) {
    stopVoiceRecording();
    return;
  }
  // Ghi trực tiếp từ đúng micro đã chọn (MacBook Pro Microphone) + đo mức âm xanh trực tiếp
  // rồi chuyển chữ siêu nhanh (~1.4s) bằng Gemini Transcribe 1 (ổn định hơn Web Speech API trên macOS!)
  await startSelectedMicRecording();
}

document.getElementById("chat-input").addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendChat();
  }
});

async function loadChatSessions() {
  const data = await api("/api/chat/sessions");
  const list = document.getElementById("session-list");
  list.innerHTML = (data.sessions || [])
    .map(
      (s) => `
      <div class="session-item ${s.id === state.currentSessionId ? "active" : ""}" onclick="openChatSession(${s.id})">
        ${esc(s.title)}
      </div>`
    )
    .join("") || `<div class="muted" style="padding:8px;">Chưa có buổi hỏi nào.</div>`;
}

function newChatSession() {
  state.currentSessionId = 0;
  document.getElementById("chat-messages").innerHTML = `
    <div class="msg assistant">
      <div class="msg-meta">Thầy Tâm Đức</div>
      <div class="msg-body">Buổi học mới sẵn sàng! Em gửi câu hỏi, ảnh bài toán hoặc bấm micro nói chuyện với thầy nhé.</div>
    </div>`;
  loadChatSessions();
}

function toggleSessionsSheet(forceState) {
  const pane = document.getElementById("sessions-pane");
  const backdrop = document.getElementById("sessions-backdrop");
  if (!pane || !backdrop) return;
  const shouldOpen = typeof forceState === "boolean" ? forceState : !pane.classList.contains("sheet-open");
  pane.classList.toggle("sheet-open", shouldOpen);
  backdrop.hidden = !shouldOpen;
}

async function openChatSession(id) {
  toggleSessionsSheet(false);
  state.currentSessionId = id;
  const data = await api(`/api/chat/sessions/${id}`);
  const box = document.getElementById("chat-messages");
  box.innerHTML = "";
  (data.messages || []).forEach((m) => appendMessage(m.role, m.content, m.spoken_summary, m.image_path, m.tags, m.diagram));
  loadChatSessions();
}

function safeEvalMathExpr(rawExpr, xVal) {
  // Strictly allow only safe math tokens — NO Function()/eval()
  const expr = String(rawExpr || "")
    .replace(/Math\./g, "")
    .replace(/\s+/g, "")
    .replace(/x/gi, `(${Number(xVal)})`);
  if (!/^[0-9+\-*/().,^a-z]+$/i.test(expr)) return NaN;
  // Recursive-descent tokenizer & parser for + - * / ^ and sin/cos/tan/sqrt/abs/pow
  const tokens = expr.match(/\d+(?:\.\d+)?|[a-z]+|[+\-*/^(),]/gi) || [];
  let pos = 0;
  const peek = () => tokens[pos];
  const next = () => tokens[pos++];
  const parseExpr = () => {
    let val = parseTerm();
    while (peek() === "+" || peek() === "-") {
      const op = next();
      val = op === "+" ? val + parseTerm() : val - parseTerm();
    }
    return val;
  };
  const parseTerm = () => {
    let val = parseUnary();
    while (peek() === "*" || peek() === "/") {
      const op = next();
      const rhs = parseUnary();
      val = op === "*" ? val * rhs : val / rhs;
    }
    return val;
  };
  const parseUnary = () => {
    if (peek() === "-") { next(); return -parseUnary(); }
    if (peek() === "+") { next(); return parseUnary(); }
    return parsePow();
  };
  const parsePow = () => {
    let base = parsePrimary();
    if (peek() === "^") { next(); return Math.pow(base, parseUnary()); }
    return base;
  };
  const parsePrimary = () => {
    const t = next();
    if (t === "(") {
      const v = parseExpr();
      if (peek() === ")") next();
      return v;
    }
    if (/^\d/.test(t || "")) return Number(t);
    if (/^[a-z]+$/i.test(t || "")) {
      const fnName = t.toLowerCase();
      if (peek() === "(") {
        next();
        const a = parseExpr();
        let b = null;
        if (peek() === ",") { next(); b = parseExpr(); }
        if (peek() === ")") next();
        if (fnName === "sin") return Math.sin(a);
        if (fnName === "cos") return Math.cos(a);
        if (fnName === "tan") return Math.tan(a);
        if (fnName === "sqrt") return Math.sqrt(a);
        if (fnName === "abs") return Math.abs(a);
        if (fnName === "pow" && b !== null) return Math.pow(a, b);
      }
      if (fnName === "pi") return Math.PI;
    }
    return NaN;
  };
  try {
    return parseExpr();
  } catch (_) {
    return NaN;
  }
}

const DIAG_COLORS = {
  primary: "#1f5a45",
  accent: "#c97a16",
  danger: "#b44337",
  blue: "#1d5fa7",
};

function renderDiagramBoard(diag) {
  if (!diag || (!diag.points?.length && !diag.circles?.length && !diag.functions?.length)) return null;

  const card = document.createElement("div");
  card.className = "diagram-card";
  const steps = diag.steps?.length ? diag.steps : [{ step: 1, caption: diag.title || "Hình đề bài" }];
  const maxStep = Math.max(...steps.map((s) => s.step || 1));
  // Luôn bắt đầu từ Hình 1 (Đề bài) để bé đi tuần tự chậm rãi từng hình
  let activeStep = steps[0].step || 1;

  const head = document.createElement("div");
  head.className = "diagram-head";
  head.innerHTML = `<div class="diagram-title">📐 ${esc(diag.title || "Hình minh họa từng bước")}</div>`;

  const stepBar = document.createElement("div");
  stepBar.className = "diagram-steps";

  const prevBtn = document.createElement("button");
  prevBtn.type = "button";
  prevBtn.className = "diagram-nav-btn";
  prevBtn.textContent = "⬅️";
  prevBtn.title = "Hình trước";

  const nextBtn = document.createElement("button");
  nextBtn.type = "button";
  nextBtn.className = "diagram-nav-btn";
  nextBtn.textContent = "➡️";
  nextBtn.title = "Hình tiếp theo";

  const stepBtns = steps.map((s) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "diagram-step-btn" + (s.step === activeStep ? " active" : "");
    b.textContent = s.step === 1 ? "Hình 1 (Đề bài)" : `Hình ${s.step}`;
    b.onclick = () => {
      activeStep = s.step;
      syncButtons();
      draw();
    };
    return b;
  });

  function syncButtons() {
    stepBtns.forEach((b, idx) => {
      b.classList.toggle("active", steps[idx].step === activeStep);
    });
    const curIdx = steps.findIndex((s) => s.step === activeStep);
    prevBtn.disabled = curIdx <= 0;
    nextBtn.disabled = curIdx >= steps.length - 1;
  }

  prevBtn.onclick = () => {
    const curIdx = steps.findIndex((s) => s.step === activeStep);
    if (curIdx > 0) {
      activeStep = steps[curIdx - 1].step;
      syncButtons();
      draw();
    }
  };
  nextBtn.onclick = () => {
    const curIdx = steps.findIndex((s) => s.step === activeStep);
    if (curIdx < steps.length - 1) {
      activeStep = steps[curIdx + 1].step;
      syncButtons();
      draw();
    }
  };

  stepBar.appendChild(prevBtn);
  stepBtns.forEach((b) => stepBar.appendChild(b));
  stepBar.appendChild(nextBtn);
  head.appendChild(stepBar);
  card.appendChild(head);
  syncButtons();

  const svgNS = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(svgNS, "svg");
  svg.setAttribute("viewBox", "0 0 420 300");
  svg.setAttribute("class", "diagram-svg");
  card.appendChild(svg);

  const caption = document.createElement("div");
  caption.className = "diagram-caption";
  card.appendChild(caption);

  const ptMap = {};
  (diag.points || []).forEach((p) => { ptMap[p.id] = p; });

  function draw() {
    svg.innerHTML = "";
    const curStepObj = steps.find((s) => s.step === activeStep) || steps[0];
    const stepTitle = activeStep === 1 ? "Hình 1 (Đề bài)" : `Hình ${activeStep}/${steps.length}`;
    caption.innerHTML = `<strong>${stepTitle}:</strong> ${esc(curStepObj?.caption || "")}`;

    // Compute bounding box from all geometry so scale stays 1:1 across steps
    const xs = [];
    const ys = [];
    (diag.points || []).forEach((p) => { xs.push(p.x); ys.push(p.y); });
    (diag.circles || []).forEach((c) => {
      xs.push(c.cx - c.r, c.cx + c.r);
      ys.push(c.cy - c.r, c.cy + c.r);
    });
    (diag.functions || []).forEach((f) => {
      xs.push(f.x_min ?? -5, f.x_max ?? 5);
      ys.push(-5, 5);
    });
    if (diag.show_axes) { xs.push(0); ys.push(0); }

    const minX = xs.length ? Math.min(...xs) : -5;
    const maxX = xs.length ? Math.max(...xs) : 5;
    const minY = ys.length ? Math.min(...ys) : -5;
    const maxY = ys.length ? Math.max(...ys) : 5;
    const spanX = Math.max(2, maxX - minX);
    const spanY = Math.max(2, maxY - minY);
    const W = 420, H = 300, PAD = 38;
    const scale = Math.min((W - 2 * PAD) / spanX, (H - 2 * PAD) / spanY);
    const cxWorld = (minX + maxX) / 2;
    const cyWorld = (minY + maxY) / 2;
    const tx = (x) => W / 2 + (x - cxWorld) * scale;
    const ty = (y) => H / 2 - (y - cyWorld) * scale;

    const addEl = (tag, attrs, parent = svg) => {
      const el = document.createElementNS(svgNS, tag);
      Object.entries(attrs).forEach(([k, v]) => el.setAttribute(k, String(v)));
      parent.appendChild(el);
      return el;
    };

    // Optional coordinate axes
    if (diag.show_axes) {
      const ox = tx(0), oy = ty(0);
      addEl("line", { x1: 10, y1: oy, x2: W - 10, y2: oy, stroke: "#c7bfb0", "stroke-width": 1 });
      addEl("line", { x1: ox, y1: 10, x2: ox, y2: H - 10, stroke: "#c7bfb0", "stroke-width": 1 });
    }

    // Polygons (filled highlights)
    (diag.polygons || []).forEach((poly) => {
      if ((poly.step || 1) > activeStep) return;
      const pts = (poly.points || []).map((id) => ptMap[id]).filter(Boolean);
      if (pts.length < 3) return;
      const col = DIAG_COLORS[poly.color] || DIAG_COLORS.accent;
      addEl("polygon", {
        points: pts.map((p) => `${tx(p.x)},${ty(p.y)}`).join(" "),
        fill: col,
        "fill-opacity": 0.14,
        stroke: "none",
      });
    });

    // Circles
    (diag.circles || []).forEach((c) => {
      if ((c.step || 1) > activeStep) return;
      const col = DIAG_COLORS[c.color] || DIAG_COLORS.blue;
      addEl("circle", {
        cx: tx(c.cx),
        cy: ty(c.cy),
        r: c.r * scale,
        fill: "none",
        stroke: col,
        "stroke-width": 1.8,
        ...(c.style === "dashed" ? { "stroke-dasharray": "5,4" } : {}),
      });
    });

    // Functions
    (diag.functions || []).forEach((fn) => {
      if ((fn.step || 1) > activeStep) return;
      const col = DIAG_COLORS[fn.color] || DIAG_COLORS.primary;
      const x0 = fn.x_min ?? -5, x1 = fn.x_max ?? 5;
      const dParts = [];
      for (let i = 0; i <= 80; i++) {
        const x = x0 + ((x1 - x0) * i) / 80;
        try {
          const y = safeEvalMathExpr(fn.expr, x);
          if (Number.isFinite(y) && Math.abs(y) < 1e4) {
            dParts.push(`${dParts.length ? "L" : "M"}${tx(x).toFixed(1)},${ty(y).toFixed(1)}`);
          }
        } catch (_) {}
      }
      if (dParts.length > 1) {
        addEl("path", { d: dParts.join(" "), fill: "none", stroke: col, "stroke-width": 2.2 });
      }
    });

    // Segments
    (diag.segments || []).forEach((s) => {
      if ((s.step || 1) > activeStep) return;
      const p1 = ptMap[s.from], p2 = ptMap[s.to];
      if (!p1 || !p2) return;
      const col = DIAG_COLORS[s.color] || DIAG_COLORS.primary;
      const x1 = tx(p1.x), y1 = ty(p1.y), x2 = tx(p2.x), y2 = ty(p2.y);
      addEl("line", {
        x1, y1, x2, y2,
        stroke: col,
        "stroke-width": s.style === "dashed" ? 1.8 : 2.1,
        ...(s.style === "dashed" ? { "stroke-dasharray": "5,4" } : {}),
      });
      if (s.label) {
        const t = addEl("text", {
          x: (x1 + x2) / 2,
          y: (y1 + y2) / 2 - 6,
          fill: col,
          "font-size": 11,
          "font-weight": 600,
          "text-anchor": "middle",
        });
        t.textContent = s.label;
      }
    });

    // Right-angle markers
    (diag.angles || []).forEach((a) => {
      if ((a.step || 1) > activeStep || !a.right) return;
      const pAt = ptMap[a.at], p1 = ptMap[a.from], p2 = ptMap[a.to];
      if (!pAt || !p1 || !p2) return;
      const ax = tx(pAt.x), ay = ty(pAt.y);
      const u1x = tx(p1.x) - ax, u1y = ty(p1.y) - ay;
      const u2x = tx(p2.x) - ax, u2y = ty(p2.y) - ay;
      const l1 = Math.hypot(u1x, u1y) || 1, l2 = Math.hypot(u2x, u2y) || 1;
      const sz = 10;
      const v1x = (u1x / l1) * sz, v1y = (u1y / l1) * sz;
      const v2x = (u2x / l2) * sz, v2y = (u2y / l2) * sz;
      const col = DIAG_COLORS[a.color] || DIAG_COLORS.accent;
      addEl("polyline", {
        points: `${ax + v1x},${ay + v1y} ${ax + v1x + v2x},${ay + v1y + v2y} ${ax + v2x},${ay + v2y}`,
        fill: "none",
        stroke: col,
        "stroke-width": 1.5,
      });
    });

    // Points & labels
    (diag.points || []).forEach((p) => {
      if ((p.step || 1) > activeStep) return;
      const col = DIAG_COLORS[p.color] || DIAG_COLORS.primary;
      const px = tx(p.x), py = ty(p.y);
      if (!p.hide_dot) {
        addEl("circle", { cx: px, cy: py, r: 3.8, fill: col, stroke: "#fff", "stroke-width": 1.2 });
      }
      if (p.label) {
        const dx = px >= cxWorld ? 7 : -9;
        const dy = py <= H / 2 ? -7 : 14;
        const t = addEl("text", {
          x: px + dx,
          y: py + dy,
          fill: col,
          "font-size": 12.5,
          "font-weight": 700,
        });
        t.textContent = p.label;
      }
    });
  }

  draw();
  return card;
}

function appendMessage(role, content, spoken = "", imagePath = "", tags = null, diagram = null) {
  const box = document.getElementById("chat-messages");
  const div = document.createElement("div");
  div.className = `msg ${role}`;
  const tagHtml =
    role === "assistant" && tags?.skill
      ? `<span class="badge">${esc(tags.branch || "")}</span><span class="badge warn">${esc(tags.skill)}</span>`
      : "";
  div.innerHTML = `
    <div class="msg-meta">${role === "user" ? "Em" : "Thầy Tâm Đức"} ${tagHtml}</div>
    ${imagePath ? `<img class="msg-img" src="${esc(imagePath)}" alt="ảnh" />` : ""}
    <div class="msg-body">${renderMd(content)}</div>
    ${
      role === "assistant"
        ? `<div class="msg-actions">
             <button class="chip-btn speak-btn">🔊 Nghe thầy đọc (Thiền Tâm Đức)</button>
             <button class="chip-btn solve-btn">📖 Cho em xem giải chi tiết</button>
           </div>`
        : ""
    }
  `;
  if (role === "assistant") {
    const diagEl = renderDiagramBoard(diagram);
    if (diagEl) {
      const bodyEl = div.querySelector(".msg-body");
      div.insertBefore(diagEl, bodyEl);
    }
    div.querySelector(".speak-btn").addEventListener("click", () => speakText(spoken || content));
    div.querySelector(".solve-btn").addEventListener("click", () => {
      document.querySelector('.mode-btn[data-mode="direct"]').click();
      document.getElementById("chat-input").value = "Thầy giải chi tiết từng bước bài vừa rồi và giải thích vì sao giúp em với ạ.";
      sendChat();
    });
  }
  box.appendChild(div);
  renderMath(div);
  box.scrollTop = box.scrollHeight;
}

async function sendChat() {
  if (state.isSending) return;
  const input = document.getElementById("chat-input");
  const text = input.value.trim();
  const hasAudio = Boolean(state.pendingAudio);
  const hasImage = Boolean(state.pendingImage);
  if (!text && !hasImage && !hasAudio) return;

  state.isSending = true;
  const btn = document.getElementById("send-btn");
  btn.disabled = true;
  btn.textContent = "Đang xử lý...";

  const previewText = text || (hasAudio ? "🎤 [Câu hỏi giọng nói]" : "📷 [Ảnh bài toán]");
  const localImg = hasImage ? URL.createObjectURL(state.pendingImage) : "";
  appendMessage("user", previewText, "", localImg);

  // Hiện bong bóng trạng thái rõ ràng để bé biết hệ thống đang xử lý
  const box = document.getElementById("chat-messages");
  const loadingDiv = document.createElement("div");
  loadingDiv.className = "msg assistant processing";
  const waitLabel = hasAudio
    ? "Tôi đang lắng nghe giọng nói và xử lý bài toán"
    : hasImage
    ? "Tôi đang đọc ảnh và phân tích từng bước"
    : "Tôi đang xử lý câu hỏi của em";
  loadingDiv.innerHTML = `<div class="msg-meta">Thầy Tâm Đức</div><div class="msg-body">⏳ ${waitLabel}<span class="typing-dots"></span></div>`;
  box.appendChild(loadingDiv);
  box.scrollTop = box.scrollHeight;
  setMicHint(`⏳ ${waitLabel}...`, "var(--accent)");

  const fd = new FormData();
  fd.append("message", text);
  fd.append("mode", state.tutorMode);
  fd.append("session_id", String(state.currentSessionId || 0));
  fd.append("lesson_id", state.chatLessonId || "");
  if (state.pendingImage) fd.append("image", state.pendingImage);
  if (state.pendingAudio) fd.append("audio", state.pendingAudio);

  input.value = "";
  clearAttachments();

  try {
    const data = await api("/api/chat/ask", { method: "POST", body: fd });
    loadingDiv.remove();
    state.currentSessionId = data.session_id;
    const body = data.follow_up_hint
      ? `${data.reply_markdown}\n\n> **Gợi ý tiếp theo:** ${data.follow_up_hint}`
      : data.reply_markdown;
    appendMessage("assistant", body, data.spoken_summary, "", data.tags, data.diagram);
    setMicHint("✓ Thầy đã trả lời xong! Bấm 🎤 để hỏi tiếp hoặc 🔊 để nghe thầy đọc.");
    loadChatSessions();
    if (state.meta?.settings?.tts_auto_play && data.spoken_summary) {
      speakText(data.spoken_summary);
    }
  } catch (err) {
    loadingDiv.remove();
    appendMessage("assistant", `⚠️ ${err.message}`);
    setMicHint("⚠️ Có lỗi xảy ra: " + err.message, "var(--danger)");
  } finally {
    state.isSending = false;
    btn.disabled = false;
    btn.textContent = "Gửi";
  }
}

function speakWithBrowserFallback(rawText, statusEl, audioEl) {
  if (!("speechSynthesis" in window)) {
    statusEl.textContent = "Trình duyệt chưa hỗ trợ đọc giọng nói tự động.";
    return;
  }
  const clean = String(rawText || "")
    .replace(/\$\$?[^$]*\$\$?/g, " ")
    .replace(/[*_`#>]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
  if (!clean) {
    statusEl.textContent = "Không có nội dung để đọc.";
    return;
  }
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(clean);
  utter.lang = "vi-VN";
  utter.rate = 0.95;
  const voices = window.speechSynthesis.getVoices() || [];
  const viVoice = voices.find((v) => /vi[-_]?VN/i.test(v.lang)) || voices.find((v) => /vietnam/i.test(v.name));
  if (viVoice) utter.voice = viVoice;
  audioEl.style.display = "none";
  statusEl.textContent = "Đang đọc bằng giọng tiếng Việt của thiết bị (bản cloud)";
  utter.onend = () => { statusEl.textContent = "Đã đọc xong."; };
  utter.onerror = () => { statusEl.textContent = "Không phát được giọng đọc trên thiết bị này."; };
  window.speechSynthesis.speak(utter);
}

// --- Local TTS ("Thiền Tâm Đức") with automatic browser fallback on cloud ---
async function speakText(text) {
  const bar = document.getElementById("audio-bar");
  const status = document.getElementById("audio-status-text");
  const audio = document.getElementById("tts-audio");
  bar.style.display = "flex";
  audio.style.display = "";
  status.textContent = "Đang tạo giọng Thiền Tâm Đức...";

  try {
    const res = await fetch("/api/tts/speak", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, voice: "Thiền Tâm Đức" }),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: `Lỗi ${res.status}` }));
      if (res.status === 503 || String(err.detail || "").includes("CLOUD_TTS_FALLBACK") || String(err.detail || "").toLowerCase().includes("vieneu")) {
        speakWithBrowserFallback(text, status, audio);
        return;
      }
      throw new Error(err.detail || "Không tạo được âm thanh");
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    audio.src = url;
    await audio.play().catch(() => {});
    status.textContent = "Đang phát · 48kHz cục bộ";
    loadMeta();
  } catch (err) {
    speakWithBrowserFallback(text, status, audio);
  }
}

function hideAudioBar() {
  const audio = document.getElementById("tts-audio");
  audio.pause();
  if ("speechSynthesis" in window) window.speechSynthesis.cancel();
  document.getElementById("audio-bar").style.display = "none";
}

async function warmTTS() {
  await api("/api/tts/warm", { method: "POST" });
  document.getElementById("settings-msg").textContent = "Đang nạp sẵn mô hình giọng Thiền Tâm Đức trong nền...";
  setTimeout(loadMeta, 1500);
}

// --- Insights / Parent Report ---
async function loadInsights() {
  const ins = await api("/api/insights");
  const pct = Math.round((ins.completed_lessons * 100) / Math.max(1, ins.total_lessons));
  document.getElementById("insights-summary").innerHTML = `
    <div class="stat-card">
      <div class="stat-val">${pct}%</div>
      <div class="stat-label">Tiến độ hoàn thành Toán 10 (${ins.completed_lessons}/${ins.total_lessons} bài)</div>
    </div>
    <div class="stat-card">
      <div class="stat-val">${ins.total_interactions}</div>
      <div class="stat-label">Tổng lượt hỏi bài &amp; làm quiz</div>
    </div>
    <div class="stat-card">
      <div class="stat-val">${ins.branches[0] ? esc(ins.branches[0].branch) : "Chưa có dữ liệu"}</div>
      <div class="stat-label">Mảng cần chú ý nhất hiện tại</div>
    </div>
  `;

  document.getElementById("insights-branches").innerHTML = ins.branches.length
    ? ins.branches
        .map((b) => {
          const acc = b.accuracy === null ? 0 : b.accuracy;
          const isWeak = b.wrong > 0 && acc < 70;
          return `
            <div class="branch-row">
              <div class="branch-top">
                <span>${esc(b.branch)}</span>
                <span class="badge ${isWeak ? "bad" : "done"}">
                  ${b.accuracy === null ? `${b.asked} câu hỏi` : `Đúng ${b.correct}/${b.correct + b.wrong} (${b.accuracy}%)`}
                </span>
              </div>
              <div class="bar-track"><div class="bar-fill ${isWeak ? "weak" : ""}" style="width:${b.accuracy === null ? Math.min(100, b.asked * 20) : acc}%"></div></div>
              <div class="muted">${b.top_skills.length ? `Kỹ năng nổi bật: ${b.top_skills.map(esc).join(", ")}` : ""}</div>
            </div>`;
        })
        .join("")
    : `<p class="muted">Hãy làm bài Kiểm tra nhanh tìm lỗ hổng hoặc hỏi gia sư vài câu để hệ thống bắt đầu vẽ bản đồ điểm yếu.</p>`;

  document.getElementById("insights-bookmarks").innerHTML = ins.bookmarked.length
    ? ins.bookmarked
        .map(
          (b) => `
          <div class="lesson-row" onclick="openLesson('${b.id}')">
            <span>★ <strong>${esc(b.code)}:</strong> ${esc(b.title)}</span>
            <span class="badge">${esc(b.branch)}</span>
          </div>`
        )
        .join("")
    : `<p class="muted">Chưa có bài học nào được đánh dấu.</p>`;

  const grades = Object.entries(ins.grade_gaps || {});
  document.getElementById("insights-grades").innerHTML = grades.length
    ? `<h3>Lỗ hổng gốc từ lớp dưới</h3>` +
      grades.map(([g, cnt]) => `<span class="badge bad" style="margin-right:6px;">Lớp ${g}: ${cnt} lỗi</span>`).join("")
    : "";

  document.getElementById("insights-history").innerHTML = ins.history.length
    ? ins.history
        .map(
          (h) => `
          <div class="history-row">
            <span>${esc(h.title)} <span class="muted">${h.branch ? `· ${esc(h.branch)}` : ""}</span></span>
            <span class="muted">${esc(h.created_at.replace("T", " ").slice(0, 16))}</span>
          </div>`
        )
        .join("")
    : `<p class="muted">Chưa có lịch sử học tập.</p>`;
}

// --- Settings ---
function fillSettingsForm() {
  const s = state.meta?.settings || {};
  document.getElementById("set-name").value = s.student_name || "Em";
  document.getElementById("set-model").value = s.gemini_model || "gemini-helium";
  document.getElementById("set-textbook").value = s.textbook || "kntt";
  document.getElementById("set-autoplay").checked = Boolean(s.tts_auto_play);
  document.getElementById("set-key").value = "";
}

async function saveSettings() {
  const payload = {
    student_name: document.getElementById("set-name").value.trim() || "Em",
    gemini_model: document.getElementById("set-model").value,
    textbook: document.getElementById("set-textbook").value,
    tts_auto_play: document.getElementById("set-autoplay").checked,
  };
  const key = document.getElementById("set-key").value.trim();
  if (key) {
    payload.gemini_api_key = key;
    localStorage.setItem("toan10_gemini_key", key);
  }
  await api("/api/settings", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  await loadMeta();
  document.getElementById("settings-msg").textContent = "✓ Đã lưu cài đặt cục bộ thành công!";
}

// Boot
(async () => {
  await loadMeta();
  await loadHome();
  await loadMicDevices();
})();
