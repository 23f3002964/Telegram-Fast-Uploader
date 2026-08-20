#!/bin/bash
set -e
echo "Uninstalling Telegram Fast Uploader..."
rm -rf "$HOME/.local/share/tg_fast_uploader"
rm -f "$HOME/.local/share/nautilus/scripts/Upload to Telegram (Fast)"
echo "Do you also want to remove saved session / credentials? (y/N)"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    rm -rf "$HOME/.config/tg_fast_uploader"
    echo "Credentials removed."
fi
echo "Uninstallation complete."
