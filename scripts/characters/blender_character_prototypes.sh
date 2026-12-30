#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

SESSION_NAME="character-prototypes"
BRANCH="feature/character-pipeline-batch-completion"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
PY_FILE="$SCRIPT_DIR/run_character_prototypes_colab.py"
TMP_DIR="$(mktemp -d "${TMPDIR:-$PREFIX/tmp}/character-prototypes.XXXXXX")"
GPU_CHECK="$TMP_DIR/check_t4.py"
GPU_LOG="$TMP_DIR/check_t4.log"
DRIVE_CHECK="$TMP_DIR/check_drive.py"
DRIVE_LOG="$TMP_DIR/check_drive.log"
cleanup() { [[ -d "$TMP_DIR" ]] && rm -rf "$TMP_DIR"; }
trap cleanup EXIT

for cmd in colab python git; do
  command -v "$cmd" >/dev/null 2>&1 || { echo "[ERROR] Perintah $cmd tidak ditemukan."; exit 1; }
done
[[ -f "$PY_FILE" ]] || { echo "[ERROR] Runner Python tidak ditemukan: $PY_FILE"; exit 1; }

echo "============================================================"
echo "        CHARACTER PROTOTYPES — GOOGLE COLAB"
echo "============================================================"
echo "[INFO] Repository: $REPO_ROOT"
echo "[INFO] Branch: $BRANCH"
echo "[INFO] Session: $SESSION_NAME"

cat > "$GPU_CHECK" <<'PY'
import subprocess, sys
try:
    r = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                       check=True, capture_output=True, text=True)
except Exception as e:
    print("GPU_T4_VERIFIED=0")
    print("GPU_ERROR=" + str(e))
    sys.exit(2)
names = [x.strip() for x in r.stdout.splitlines() if x.strip()]
print("GPU_NAMES=" + " | ".join(names))
ok = bool(names) and all("T4" in x.upper() for x in names)
print("GPU_T4_VERIFIED=" + ("1" if ok else "0"))
sys.exit(0 if ok else 3)
PY

if ! colab status -s "$SESSION_NAME" >/dev/null 2>&1; then
  echo "[INFO] Membuat session Colab dengan GPU Tesla T4..."
  colab new -s "$SESSION_NAME" --gpu T4
fi

echo "[INFO] Memverifikasi GPU Tesla T4..."
if ! colab exec -s "$SESSION_NAME" -f "$GPU_CHECK" >"$GPU_LOG" 2>&1; then
  cat "$GPU_LOG"
  echo "[WARN] Session bukan T4 atau GPU tidak tersedia. Mencoba membuat session T4 baru..."
  colab stop -s "$SESSION_NAME"
  colab new -s "$SESSION_NAME" --gpu T4
  if ! colab exec -s "$SESSION_NAME" -f "$GPU_CHECK" >"$GPU_LOG" 2>&1; then
    cat "$GPU_LOG"
    echo "[ERROR] GPU T4 tidak tersedia. Proses dibatalkan; tidak ada fallback CPU."
    exit 1
  fi
fi
cat "$GPU_LOG"
grep -q "GPU_T4_VERIFIED=1" "$GPU_LOG" || { echo "[ERROR] GPU bukan Tesla T4."; exit 1; }

echo "[INFO] Memastikan Google Drive ter-mount..."
cat > "$DRIVE_CHECK" <<'PY'
import os
print("DRIVE_MOUNTED=" + str(int(os.path.isdir("/content/drive/MyDrive"))))
PY
if ! colab exec -s "$SESSION_NAME" -f "$DRIVE_CHECK" >"$DRIVE_LOG" 2>&1 || ! grep -q "DRIVE_MOUNTED=1" "$DRIVE_LOG"; then
  cat "$DRIVE_LOG" || true
  colab drivemount -s "$SESSION_NAME"
fi

echo "[INFO] Menjalankan runner Python di Colab..."
colab exec -s "$SESSION_NAME" -f "$PY_FILE" --timeout 0

echo "[OK] Pipeline selesai. Output berada di:"
echo "MyDrive/Lorong-Yang-Tidak-Ada-Di-Peta/character-prototypes/"
