import sys
import os
import asyncio
from pathlib import Path
from telethon import TelegramClient, connection
from telethon.sessions import StringSession

CONFIG_DIR = Path.home() / ".config" / "tg_fast_uploader"
CONFIG_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_FILE = CONFIG_DIR / "config.env"
STRING_SESSION_FILE = CONFIG_DIR / "session.string"

# Clean old sqlite lock-prone files
for f in CONFIG_DIR.glob("tg_session*"):
    f.unlink(missing_ok=True)

async def setup():
    print("=============================================")
    print("   TELEGRAM FAST UPLOADER: ZERO-LOCK AUTH    ")
    print("=============================================")

    if len(sys.argv) >= 3:
        api_id = sys.argv[1].strip()
        api_hash = sys.argv[2].strip()
    else:
        api_id = input("Enter API ID: ").strip()
        api_hash = input("Enter API HASH: ").strip()

    with open(CONFIG_FILE, "w") as f:
        f.write(f"API_ID={api_id}\nAPI_HASH={api_hash}\n")

    string_session = StringSession()
    client = TelegramClient(
        string_session,
        int(api_id),
        api_hash,
        connection=connection.ConnectionTcpAbridged
    )
    await client.start()
    
    # Save StringSession in plain text (Zero SQLite Database Locks!)
    session_str = client.session.save()
    with open(STRING_SESSION_FILE, "w") as f:
        f.write(session_str)

    me = await client.get_me()
    print(f"\n[SUCCESS] Connected to Telegram Account: {me.first_name} (@{me.username or 'NoUsername'})")
    print("Session permanently saved in memory/string format (Zero database locks).")
    print("Setup completed successfully!")
    await client.disconnect()

if __name__ == "__main__":
    asyncio.run(setup())
