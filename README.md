# 🚀 Telegram High-Speed Multi-Threaded Uploader for Linux

[![GitHub Release](https://img.shields.io/github/v/release/23f3002964/Telegram-Fast-Uploader?color=blue&logo=github)](https://github.com/23f3002964/Telegram-Fast-Uploader/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Platform](https://img.shields.io/badge/Platform-Linux%20(GNOME%2FNautilus)-orange.svg)]()
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)]()

A high-performance, multi-connection Telegram uploader seamlessly integrated into the **Linux File Manager (GNOME Files / Nautilus)** right-click context menu.

Standard Telegram Desktop uploads use a single connection stream which is often throttled by ISPs and server limits (1–3 MB/s). **Telegram-Fast-Uploader** splits file uploads into **parallel chunk streams** using **16 multi-socket MTProto workers** and C-accelerated Cryptg encryption, unlocking **5x to 10x faster upload speeds** directly to your **Saved Messages**.

---

## ⚡ What's New in v1.1.0 (Turbo Boost)
- 🚀 **16 Parallel MTProto Sockets:** Upgraded from 6 to 16 concurrent chunk upload sockets for maximum bandwidth saturation.
- 🌐 **Native IPv6 Peering:** Direct unthrottled routing to Telegram Datacenters bypassing ISP congestion.
- ⚡ **Optimized Buffer Pipeline:** High-throughput 512KB chunking with non-blocking GUI updates.

---

## 📸 How It Works (Architecture)

```mermaid
flowchart TD
    A[Right Click File/Folder in Nautilus] --> B["Scripts -> Upload to Telegram (Fast)"]
    B --> C[Check 2GB Safety Limit]
    C --> D[Cryptg C-Accelerated Chunker 512KB]
    D --> E[16x Multi-Threaded Parallel MTProto Workers]
    E --> F[Direct IPv6 Turbo Peering]
    F --> G[Live Zenity GUI Progress Bar: Speed MB/s & Time]
    G --> H[Telegram Cloud: Saved Messages]
    H --> I[GNOME Desktop Notification Banner]
```

1. **Right-Click Integration:** Runs natively as a Nautilus script (`~/.local/share/nautilus/scripts/`).
2. **Chunking & Parallelism:** Uses `Telethon` + `Cryptg` with `workers=16` to push 512 KB chunks simultaneously across multiple data sockets.
3. **Live GUI Feedback:** Real-time progress bar powered by `zenity` showing:
   - Live Upload Speed (`MB/s` / `KB/s`)
   - Size Progress (`Uploaded MB / Total MB`)
   - Item counter (`Item 1/3`)
   - Elapsed Time
4. **Direct Cloud Storage:** Uploads directly to your private **Saved Messages** (`me`), ready to forward anywhere with zero data re-upload.
5. **Security First:** Credentials and session keys are stored locally in `~/.config/tg_fast_uploader/` and excluded from git tracking.

---

## ⚡ Quick 1-Line Installation

Open your terminal and run:

```bash
curl -sSL https://raw.githubusercontent.com/23f3002964/Telegram-Fast-Uploader/main/install.sh | bash
```

*Or download the ready installer package from the [Latest Release](https://github.com/23f3002964/Telegram-Fast-Uploader/releases).*

---

## 🛠️ Manual Installation

### Step 1: Clone the repository
```bash
git clone https://github.com/23f3002964/Telegram-Fast-Uploader.git
cd Telegram-Fast-Uploader
```

### Step 2: Run the installer
```bash
bash install.sh
```

### Step 3: 1-Time Telegram Authentication (30 seconds)
1. Go to [my.telegram.org](https://my.telegram.org) and log in with your phone number.
2. Click **API development tools** and create an app (e.g. Title: `FastUploader`, Short name: `fastup`).
3. Copy your `api_id` and `api_hash`.
4. Enter them into the terminal prompt when asked, followed by your Telegram login code (OTP).

---

## 📖 How to Use

1. Open **Files (Nautilus)** on Linux.
2. **Right-click** on any file or video.
3. Select **Scripts** $\rightarrow$ **Upload to Telegram (Fast)**.
4. The live progress window will appear and upload your file directly to **Saved Messages** at maximum bandwidth!

---

## ⚙️ Requirements
- Linux OS with GNOME / Nautilus File Manager (Ubuntu, Debian, Fedora, Arch, etc.)
- Python 3.8+ with `python3-venv`
- `zenity` (standard on GNOME for GUI dialogs)

---

## 🗑️ Uninstallation
To completely remove the uploader from your system:
```bash
bash uninstall.sh
```

---

## 🛡️ License
This project is licensed under the [MIT License](LICENSE).
