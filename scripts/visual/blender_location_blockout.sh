#!/data/data/com.termux/files/usr/bin/bash

set -Eeuo pipefail

# ============================================================
# CONFIGURATION
# ============================================================

SESSION_NAME="blender-blockout"
BRANCH="feature/blender-location-blockout-pipeline"
REPOSITORY="https://github.com/bulanramadhan/Lorong-Yang-Tidak-Ada-Di-Peta.git"
DEFAULT_FOLDER="/content/drive/MyDrive/Lorong-Yang-Tidak-Ada-Di-Peta/production-output/location-blockouts"
BLENDER_VERSION="4.2.0"
RESOLUTION="960"
RENDER_ENGINE="BLENDER_WORKBENCH"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
PY_FILE="$SCRIPT_DIR/blender_location_blockout.py"

TMP_DIR="$(mktemp -d "${TMPDIR:-$PREFIX/tmp}/blender-blockout.XXXXXX")"
CONFIG_FILE="$TMP_DIR/config.json"
CHECK_FILE="$TMP_DIR/check_drive.py"
CHECK_OUTPUT_FILE="$TMP_DIR/check_output.txt"
VERIFY_FILE="$TMP_DIR/verify_drive.py"
VERIFY_OUTPUT_FILE="$TMP_DIR/verify_output.txt"
GPU_CHECK_FILE="$TMP_DIR/check_gpu.py"
GPU_OUTPUT_FILE="$TMP_DIR/check_gpu_output.txt"
WRAPPER_FILE="$TMP_DIR/blender_location_blockout_wrapper.py"

cleanup() {
    if [[ -n "${TMP_DIR:-}" && -d "$TMP_DIR" ]]; then
        rm -rf "$TMP_DIR"
    fi
}
trap cleanup EXIT

run_visible() {
    if command -v script >/dev/null 2>&1; then
        local command_line
        printf -v command_line '%q ' "$@"
        script -q -e -c "$command_line" /dev/null
    else
        "$@"
    fi
}

for command_name in colab python; do
    if ! command -v "$command_name" >/dev/null 2>&1; then
        echo "[ERROR] Perintah $command_name tidak ditemukan."
        exit 1
    fi
done

clear
echo "============================================================"
echo "          BLENDER LOCATION BLOCKOUT — COLAB"
echo "============================================================"

if [[ ! -f "$PY_FILE" ]]; then
    echo "[ERROR] File Python tidak ditemukan: $PY_FILE"
    exit 1
fi

echo "[OK] Python runner ditemukan."
echo "[INFO] Script directory: $SCRIPT_DIR"
echo "[INFO] Repository: $REPOSITORY"
echo "[INFO] Branch: $BRANCH"

echo
read -r -p "Folder output Google Drive [$DEFAULT_FOLDER]: " FOLDER_TUJUAN
FOLDER_TUJUAN="${FOLDER_TUJUAN:-$DEFAULT_FOLDER}"

echo
read -r -p "Resolusi preview [$RESOLUTION]: " INPUT_RESOLUTION
RESOLUTION="${INPUT_RESOLUTION:-$RESOLUTION}"

if ! [[ "$RESOLUTION" =~ ^[0-9]+$ ]] || (( RESOLUTION < 320 || RESOLUTION > 4096 )); then
    echo "[ERROR] Resolusi harus angka 320–4096."
    exit 1
fi

python - "$CONFIG_FILE" "$REPOSITORY" "$BRANCH" "$FOLDER_TUJUAN" "$BLENDER_VERSION" "$RESOLUTION" "$RENDER_ENGINE" <<'PY'
import json
import sys

config = {
    "repository": sys.argv[2],
    "branch": sys.argv[3],
    "drive_output": sys.argv[4],
    "blender_version": sys.argv[5],
    "resolution": int(sys.argv[6]),
    "render_engine": sys.argv[7],
}
with open(sys.argv[1], "w", encoding="utf-8") as stream:
    json.dump(config, stream, ensure_ascii=False, indent=2)
print("[OK] Konfigurasi berhasil dibuat.")
PY

# ============================================================
# CHECK / CREATE COLAB SESSION
# ============================================================

echo
echo "============================================================"
echo " MEMERIKSA COLAB SESSION"
echo "============================================================"

if colab status -s "$SESSION_NAME"; then
    echo "[OK] Session tersedia."
else
    echo "[INFO] Session belum tersedia. Membuat session GPU T4..."
    if ! run_visible colab new -s "$SESSION_NAME" --gpu T4; then
        echo "[ERROR] Gagal membuat session Colab dengan GPU T4."
        echo "[INFO] Pastikan kuota/akses GPU T4 tersedia pada akun Colab."
        exit 1
    fi
    echo "[OK] Permintaan session GPU T4 berhasil."
fi

# ============================================================
# VERIFY EXACT GPU MODEL
# ============================================================

cat > "$GPU_CHECK_FILE" <<'PY'
import subprocess
import sys

try:
    result = subprocess.run(
        ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
        check=True, capture_output=True, text=True
    )
except (FileNotFoundError, subprocess.CalledProcessError) as error:
    print("GPU_T4_VERIFIED=0", flush=True)
    print("GPU_CHECK_ERROR=" + str(error), flush=True)
    sys.exit(2)

names = [line.strip() for line in result.stdout.splitlines() if line.strip()]
print("GPU_NAMES=" + " | ".join(names), flush=True)
is_t4 = bool(names) and all("T4" in name.upper() for name in names)
print("GPU_T4_VERIFIED=" + ("1" if is_t4 else "0"), flush=True)
if not is_t4:
    sys.exit(3)
PY

echo
echo "============================================================"
echo " MEMVERIFIKASI GPU NVIDIA T4"
echo "============================================================"

if ! colab exec -s "$SESSION_NAME" -f "$GPU_CHECK_FILE" >"$GPU_OUTPUT_FILE" 2>&1; then
    cat "$GPU_OUTPUT_FILE"
    echo "[WARN] Session yang ada bukan GPU T4 atau GPU tidak tersedia."
    echo "[INFO] Menghentikan session lama dan meminta T4 baru..."
    if ! run_visible colab stop -s "$SESSION_NAME"; then
        echo "[ERROR] Tidak dapat menghentikan session lama."
        exit 1
    fi
    if ! run_visible colab new -s "$SESSION_NAME" --gpu T4; then
        echo "[ERROR] Colab tidak dapat menyediakan GPU T4."
        echo "[INFO] Tidak ada fallback CPU; proses dibatalkan."
        exit 1
    fi
    if ! colab exec -s "$SESSION_NAME" -f "$GPU_CHECK_FILE" >"$GPU_OUTPUT_FILE" 2>&1; then
        cat "$GPU_OUTPUT_FILE"
        echo "[ERROR] Session baru gagal diverifikasi sebagai GPU T4."
        exit 1
    fi
fi

cat "$GPU_OUTPUT_FILE"
if ! grep -q "GPU_T4_VERIFIED=1" "$GPU_OUTPUT_FILE"; then
    echo "[ERROR] GPU yang tersedia bukan NVIDIA T4. Proses dibatalkan."
    exit 1
fi
echo "[OK] NVIDIA T4 terverifikasi. Tidak ada fallback CPU."
# ============================================================
# CHECK GOOGLE DRIVE
# ============================================================

cat > "$CHECK_FILE" <<'PY'
import os
path = "/content/drive/MyDrive"
print("DRIVE_MOUNTED=" + ("1" if os.path.isdir(path) else "0"), flush=True)
print("DRIVE_PATH=" + path, flush=True)
PY

echo
echo "============================================================"
echo " MEMERIKSA GOOGLE DRIVE"
echo "============================================================"

if colab exec -s "$SESSION_NAME" -f "$CHECK_FILE" >"$CHECK_OUTPUT_FILE" 2>&1; then
    cat "$CHECK_OUTPUT_FILE"
    if ! grep -q "DRIVE_MOUNTED=1" "$CHECK_OUTPUT_FILE"; then
        echo "[INFO] Google Drive belum ter-mount. Memulai autentikasi..."
        if ! run_visible colab drivemount -s "$SESSION_NAME"; then
            echo "[ERROR] Mount Google Drive gagal."
            exit 1
        fi

        cat > "$VERIFY_FILE" <<'PY'
import os
path = "/content/drive/MyDrive"
print("DRIVE_MOUNTED=" + ("1" if os.path.isdir(path) else "0"), flush=True)
PY
        if ! colab exec -s "$SESSION_NAME" -f "$VERIFY_FILE" >"$VERIFY_OUTPUT_FILE" 2>&1; then
            cat "$VERIFY_OUTPUT_FILE"
            echo "[ERROR] Verifikasi Drive gagal."
            exit 1
        fi
        cat "$VERIFY_OUTPUT_FILE"
        if ! grep -q "DRIVE_MOUNTED=1" "$VERIFY_OUTPUT_FILE"; then
            echo "[ERROR] Google Drive belum berhasil ter-mount."
            exit 1
        fi
    fi
    echo "[OK] Google Drive siap."
else
    STATUS=$?
    cat "$CHECK_OUTPUT_FILE"
    echo "[ERROR] Pemeriksaan Drive gagal (exit $STATUS)."
    exit "$STATUS"
fi

# ============================================================
# CREATE PYTHON WRAPPER
# ============================================================

echo
echo "============================================================"
echo " MENYIAPKAN PYTHON RUNNER"
echo "============================================================"

python - "$CONFIG_FILE" "$PY_FILE" "$WRAPPER_FILE" <<'PY'
import json
import os
import sys

config_path, source_path, output_path = sys.argv[1:]
with open(config_path, "r", encoding="utf-8") as stream:
    config = json.load(stream)
with open(source_path, "r", encoding="utf-8") as stream:
    source = stream.read()
with open(output_path, "w", encoding="utf-8") as stream:
    stream.write("BLOCKOUT_CONFIG = " + repr(config) + "\n\n" + source)
print("[OK] Wrapper Python berhasil dibuat.")
print("[OK] Ukuran: " + str(os.path.getsize(output_path)) + " bytes")
PY

if [[ ! -s "$WRAPPER_FILE" ]]; then
    echo "[ERROR] Wrapper Python kosong."
    exit 1
fi

# ============================================================
# EXECUTE
# ============================================================

echo
echo "============================================================"
echo " MENJALANKAN BLENDER LOCATION BLOCKOUT"
echo "============================================================"
echo "[INFO] Session   : $SESSION_NAME"
echo "[INFO] Timeout   : unlimited"
echo "[INFO] Output    : $FOLDER_TUJUAN"
echo "[INFO] Resolution: $RESOLUTION"
echo "[INFO] Engine    : $RENDER_ENGINE"

if run_visible colab exec -s "$SESSION_NAME" -f "$WRAPPER_FILE" --timeout 0; then
    echo
    echo "============================================================"
    echo "[OK] GENERASI DAN BACKUP SELESAI"
    echo "============================================================"
else
    STATUS=$?
    echo
    echo "============================================================"
    echo "[ERROR] EKSEKUSI GAGAL — EXIT CODE: $STATUS"
    echo "============================================================"
    exit "$STATUS"
fi
