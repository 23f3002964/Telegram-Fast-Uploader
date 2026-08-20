import os
import sys
import time
import signal
import shutil
import asyncio
import subprocess
from pathlib import Path
from telethon import TelegramClient, connection
from telethon.sessions import StringSession
import cryptg

CONFIG_DIR = Path.home() / ".config" / "tg_fast_uploader"
CONFIG_FILE = CONFIG_DIR / "config.env"
STRING_SESSION_FILE = CONFIG_DIR / "session.string"

MAX_WORKERS = 8
CHUNK_SIZE_KB = 512
TG_LIMIT_BYTES = 2000 * 1024 * 1024  # 2.0 GB Limit
CHUNK_SPLIT_SIZE_MB = 1900           # 1.9 GB per split chunk

ACTIVE_SUBPROCESS = None

def handle_signal(sig, frame):
    global ACTIVE_SUBPROCESS
    if ACTIVE_SUBPROCESS and ACTIVE_SUBPROCESS.poll() is None:
        try:
            os.killpg(os.getpgid(ACTIVE_SUBPROCESS.pid), signal.SIGKILL)
        except Exception:
            pass
    sys.exit(1)

signal.signal(signal.SIGINT, handle_signal)
signal.signal(signal.SIGTERM, handle_signal)

def load_config():
    if not CONFIG_FILE.exists():
        return None, None
    api_id, api_hash = None, None
    with open(CONFIG_FILE, "r") as f:
        for line in f:
            if line.startswith("API_ID="):
                api_id = line.strip().split("=", 1)[1]
            elif line.startswith("API_HASH="):
                api_hash = line.strip().split("=", 1)[1]
    return api_id, api_hash

def get_session():
    if STRING_SESSION_FILE.exists():
        return StringSession(STRING_SESSION_FILE.read_text().strip())
    # Fallback to sqlite if exists
    legacy_file = CONFIG_DIR / "tg_session.session"
    if legacy_file.exists():
        return str(CONFIG_DIR / "tg_session")
    return StringSession()

def format_eta(seconds):
    if seconds <= 0:
        return "0s"
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h}h {m}m"
    elif m > 0:
        return f"{m}m {s}s"
    else:
        return f"{s}s"

async def upload_direct_file(client, file_path, idx, total_files, custom_name=None, caption=None):
    p = Path(file_path)
    file_size = p.stat().st_size
    file_name = custom_name or p.name
    start_time = time.time()
    last_print = [start_time]

    def callback(current, total):
        now = time.time()
        if now - last_print[0] < 0.4 and current < total:
            return
        last_print[0] = now

        elapsed = now - start_time
        if elapsed <= 0:
            elapsed = 0.001

        percent = (current / total) * 100 if total > 0 else 0
        speed_bps = current / elapsed

        remaining_bytes = total - current
        if speed_bps > 0 and remaining_bytes > 0:
            eta_seconds = remaining_bytes / speed_bps
            eta_str = format_eta(eta_seconds)
        else:
            eta_str = "Finishing..."

        if speed_bps >= 1048576:
            speed_str = f"{speed_bps / 1048576:.2f} MB/s"
        else:
            speed_str = f"{speed_bps / 1024:.1f} KB/s"

        curr_mb = current / 1048576
        tot_mb = total / 1048576
        print(f"PROGRESS:{percent:.1f}:{idx}:{total_files}:{file_name}:{curr_mb:.1f}MB/{tot_mb:.1f}MB:{speed_str}:{eta_str}", flush=True)

    try:
        print(f"STATUS:Uploading {file_name} (Parallel Turbo Streams)...", flush=True)
        await client.send_file(
            'me',
            file_path,
            caption=caption,
            progress_callback=callback,
            part_size_kb=CHUNK_SIZE_KB,
            workers=MAX_WORKERS
        )
        print(f"SUCCESS:{file_name}", flush=True)
    except Exception as e:
        print(f"ERROR:{str(e)}", flush=True)

async def handle_target(client, target_path, idx, total_targets):
    global ACTIVE_SUBPROCESS
    target = Path(target_path)
    if not target.exists():
        return

    if target.is_dir():
        dir_size = sum(f.stat().st_size for f in target.glob('**/*') if f.is_file())
        print(f"STATUS:Preparing folder {target.name}...", flush=True)
        
        if dir_size <= TG_LIMIT_BYTES:
            archive_path = target.parent / f"{target.name}.tar"
            subprocess.run(["tar", "-C", str(target.parent), "-cf", str(archive_path), target.name], check=True)
            await upload_direct_file(client, str(archive_path), idx, total_targets)
            archive_path.unlink(missing_ok=True)
        else:
            split_prefix = target.parent / f"{target.name}.tar.zst.part_"
            cmd = f"tar -C '{target.parent}' -cf - '{target.name}' | zstd -9 -T0 | split -b {CHUNK_SPLIT_SIZE_MB}M - '{split_prefix}'"
            ACTIVE_SUBPROCESS = subprocess.Popen(cmd, shell=True, preexec_fn=os.setsid)
            ACTIVE_SUBPROCESS.wait()
            ACTIVE_SUBPROCESS = None
            
            parts = sorted(list(target.parent.glob(f"{target.name}.tar.zst.part_*")))
            num_parts = len(parts)
            for p_idx, part in enumerate(parts, 1):
                cap = f"📦 Part {p_idx}/{num_parts} of folder '{target.name}'.\n💡 Extract all parts together using 7-Zip, WinRAR, or Archive Manager." if p_idx == num_parts else f"📦 Part {p_idx}/{num_parts} of '{target.name}'"
                await upload_direct_file(client, str(part), p_idx, num_parts, custom_name=part.name, caption=cap)
                part.unlink(missing_ok=True)
        return

    file_size = target.stat().st_size

    if file_size <= TG_LIMIT_BYTES:
        print(f"STATUS:File is within 2GB limit. Uploading directly...", flush=True)
        await upload_direct_file(client, str(target), idx, total_targets)
        return

    split_prefix = target.parent / f"{target.name}.part_"
    cmd = f"split -b {CHUNK_SPLIT_SIZE_MB}M '{target}' '{split_prefix}'"
    ACTIVE_SUBPROCESS = subprocess.Popen(cmd, shell=True, preexec_fn=os.setsid)
    ACTIVE_SUBPROCESS.wait()
    ACTIVE_SUBPROCESS = None

    parts = sorted(list(target.parent.glob(f"{target.name}.part_*")))
    num_parts = len(parts)
    for p_idx, part in enumerate(parts, 1):
        cap = f"📦 Part {p_idx}/{num_parts} of '{target.name}'.\n💡 Merge command: cat {target.name}.part_* > '{target.name}'" if p_idx == num_parts else f"📦 Part {p_idx}/{num_parts} of '{target.name}'"
        await upload_direct_file(client, str(part), p_idx, num_parts, custom_name=part.name, caption=cap)
        part.unlink(missing_ok=True)

async def fast_upload():
    api_id, api_hash = load_config()
    if not api_id or not api_hash:
        print("CONFIG_REQUIRED", flush=True)
        return

    files_to_upload = sys.argv[1:]
    if not files_to_upload:
        print("NO_FILES", flush=True)
        return

    session_obj = get_session()
    client = TelegramClient(
        session_obj,
        int(api_id),
        api_hash,
        connection=connection.ConnectionTcpAbridged,
        request_retries=10,
        connection_retries=10
    )

    await client.connect()
    if not await client.is_user_authorized():
        print("AUTH_REQUIRED", flush=True)
        await client.disconnect()
        return

    total_items = len(files_to_upload)
    for idx, target_path in enumerate(files_to_upload, 1):
        await handle_target(client, target_path, idx, total_items)

    await client.disconnect()

if __name__ == "__main__":
    asyncio.run(fast_upload())
