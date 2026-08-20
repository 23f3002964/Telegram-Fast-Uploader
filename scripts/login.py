import sys
import os
import asyncio
from pathlib import Path
from telethon import TelegramClient, connection

CONFIG_DIR = Path.home() / ".config" / "tg_fast_uploader"
CONFIG_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_FILE = CONFIG_DIR / "config.env"
SESSION_FILE = CONFIG_DIR / "tg_session"

# Remove any old corrupted session files before new login
for f in CONFIG_DIR.glob("tg_session*"):
    f.unlink(missing_ok=True)

async def setup():
    print("=============================================")
    print("   TELEGRAM FAST UPLOADER: FRESH AUTH        ")
    print("=============================================")

    if len(sys.argv) >= 3:
        api_id = sys.argv[1].strip()
        api_hash = sys.argv[2].strip()
    else:
        api_id = input("Enter API ID: ").strip()
        api_hash = input("Enter API HASH: ").strip()

    with open(CONFIG_FILE, "w") as f:
        f.write(f"API_ID={api_id}\nAPI_HASH={api_hash}\n")

    client = TelegramClient(
        str(SESSION_FILE),
        int(api_id),
        api_hash,
        connection=connection.ConnectionTcpAbridged
    )
    await client.start()
    
    me = await client.get_me()
    print(f"\n[SUCCESS] Connected to Telegram Account: {me.first_name} (@{me.username or 'NoUsername'})")
    print("Session freshly generated & securely stored.")
    print("Setup completed successfully!")
    await client.disconnect()

if __name__ == "__main__":
    asyncio.run(setup())
