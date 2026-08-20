#!/bin/bash
set -euo pipefail

echo "=========================================================="
echo "    Installing Telegram High-Speed Parallel Uploader...   "
echo "=========================================================="

APP_DIR="$HOME/.local/share/tg_fast_uploader"
CONFIG_DIR="$HOME/.config/tg_fast_uploader"
NAUTILUS_SCRIPTS="$HOME/.local/share/nautilus/scripts"
SCRIPT_SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

mkdir -p "$APP_DIR" "$CONFIG_DIR" "$NAUTILUS_SCRIPTS"

echo "[1/4] Checking Python 3..."
if ! command -v python3 &>/dev/null; then
    echo "Error: python3 is not installed. Please install python3 and python3-venv."
    exit 1
fi

if [ ! -d "$APP_DIR/venv" ]; then
    python3 -m venv "$APP_DIR/venv"
fi

echo "[2/4] Installing high-speed dependencies (Telethon, Cryptg, TgCrypto)..."
"$APP_DIR/venv/bin/pip" install --quiet --upgrade pip
"$APP_DIR/venv/bin/pip" install --quiet telethon tgcrypto cryptg

echo "[3/4] Setting up File Manager Scripts..."
cp "$SCRIPT_SRC/scripts/uploader.py" "$APP_DIR/uploader.py"
cp "$SCRIPT_SRC/scripts/login.py" "$APP_DIR/login.py"
cp "$SCRIPT_SRC/scripts/Upload to Telegram (Fast)" "$NAUTILUS_SCRIPTS/Upload to Telegram (Fast)"

chmod +x "$APP_DIR/uploader.py" "$APP_DIR/login.py" "$NAUTILUS_SCRIPTS/Upload to Telegram (Fast)"

echo "[4/4] Telegram 1-Time Authentication..."
"$APP_DIR/venv/bin/python3" "$APP_DIR/login.py"
