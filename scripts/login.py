import sys
import asyncio
from pathlib import Path
from telethon import TelegramClient

CONFIG_DIR = Path.home() / ".config" / "tg_fast_uploader"
CONFIG_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_FILE = CONFIG_DIR / "config.env"
SESSION_FILE = CONFIG_DIR / "tg_session"

async def setup():
    print("=============================================")
    print("   TELEGRAM FAST UPLOADER: 1-TIME AUTH       ")
    print("=============================================")
    print("Get your API credentials from: https://my.telegram.org\n")

    api_id = input("Enter API ID: ").strip()
    api_hash = input("Enter API HASH: ").strip()

    with open(CONFIG_FILE, "w") as f:
        f.write(f"API_ID={api_id}\nAPI_HASH={api_hash}\n")

    client = TelegramClient(str(SESSION_FILE), int(api_id), api_hash)
    await client.start()
    me = await client.get_me()
    print(f"\n[SUCCESS] Connected to Telegram Account: {me.first_name}")
    print("Session securely stored in ~/.config/tg_fast_uploader/")
    print("Setup completed! You can now right-click any file to upload.")
    await client.disconnect()

if __name__ == "__main__":
    asyncio.run(setup())
