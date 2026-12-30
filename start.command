#!/bin/bash
cd "$(dirname "$0")"
PORT=8790

echo "========================================================"
echo "  GIA SU TOAN 10 (GDPT 2018) - THAY TAM DUC"
echo "========================================================"

# 1. Tim Python phu hop: uu tien VoiceStudio (co san giong Thien Tam Duc),
#    neu sang may Mac moi thi tu tao .venv cuc bo ngay trong thu muc nay.
VOICESTUDIO_PY="$HOME/Library/Application Support/VoiceStudio/runtime/project/.venv/bin/python"
LOCAL_VENV="$PWD/.venv"

if [ -x "$VOICESTUDIO_PY" ]; then
  PY="$VOICESTUDIO_PY"
  echo "Da tim thay moi truong VoiceStudio (co san giong Thien Tam Duc)."
else
  if [ ! -x "$LOCAL_VENV/bin/python" ]; then
    SYS_PY="$(command -v python3 || command -v /opt/homebrew/bin/python3 || command -v /usr/local/bin/python3)"
    if [ -z "$SYS_PY" ]; then
      echo "LOI: May chua cai Python 3. Hay cai Python 3 tu python.org hoac Homebrew roi chay lai."
      read -p "Nhan Enter de dong..."
      exit 1
    fi
    echo "Lan dau chay tren may moi: dang tao moi truong .venv va cai thu vien..."
    "$SYS_PY" -m venv "$LOCAL_VENV"
    "$LOCAL_VENV/bin/pip" install --upgrade pip -q
    "$LOCAL_VENV/bin/pip" install -r requirements.txt
  fi
  PY="$LOCAL_VENV/bin/python"
fi

# Giai phong port neu dang bi chiem
lsof -ti :"$PORT" | xargs -r kill -9 2>/dev/null || true

echo "Dang khoi dong may chu tai: http://127.0.0.1:$PORT"
echo "De tat ung dung, hay dong cua so Terminal nay."
echo ""

(sleep 1.5 && open "http://127.0.0.1:$PORT") &

exec "$PY" -m uvicorn app.main:app --host 0.0.0.0 --port "$PORT"
