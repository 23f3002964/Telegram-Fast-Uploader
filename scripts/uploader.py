import os
import sys
import time
import asyncio
from pathlib import Path
from telethon import TelegramClient
import cryptg

CONFIG_DIR = Path.home() / ".config" / "tg_fast_uploader"
CONFIG_FILE = CONFIG_DIR / "config.env"
SESSION_FILE = CONFIG_DIR / "tg_session"
MAX_WORKERS = 6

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

async def upload_single_file(client, file_path, idx, total_files):
    p = Path(file_path)
    if not p.exists() or not p.is_file():
        return
    file_size = p.stat().st_size
    file_name = p.name

    if file_size > 2000 * 1024 * 1024:
        print(f"ERROR:File '{file_name}' exceeds 2GB Telegram limit. Please compress/split first.", flush=True)
        return

    start_time = time.time()

    def callback(current, total):
        now = time.time()
        elapsed = now - start_time
        if elapsed <= 0:
            elapsed = 0.001
        percent = (current / total) * 100 if total > 0 else 0
        speed_bps = current / elapsed
        if speed_bps >= 1048576:
            speed_str = f"{speed_bps / 1048576:.2f} MB/s"
        else:
            speed_str = f"{speed_bps / 1024:.1f} KB/s"
        curr_mb = current / 1048576
        tot_mb = total / 1048576
        print(f"PROGRESS:{percent:.1f}:{idx}:{total_files}:{file_name}:{curr_mb:.1f}MB/{tot_mb:.1f}MB:{speed_str}:{int(elapsed)}s", flush=True)

    try:
        print(f"STATUS:Uploading {file_name} to Saved Messages (Parallel Streams)...", flush=True)
        await client.send_file(
            'me',
            file_path,
            progress_callback=callback,
            part_size_kb=512,
            workers=MAX_WORKERS
        )
        print(f"SUCCESS:{file_name}", flush=True)
    except Exception as e:
        print(f"ERROR:{str(e)}", flush=True)

async def main():
    api_id, api_hash = load_config()
    if not api_id or not api_hash:
        print("CONFIG_REQUIRED", flush=True)
        return

    client = TelegramClient(str(SESSION_FILE), int(api_id), api_hash, request_retries=10, connection_retries=10)
    await client.connect()

    if not await client.is_user_authorized():
        print("AUTH_REQUIRED", flush=True)
        await client.disconnect()
        return

    files = sys.argv[1:]
    for idx, f in enumerate(files, 1):
        await upload_single_file(client, f, idx, len(files))

    await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
