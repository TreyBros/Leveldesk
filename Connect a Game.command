#!/bin/bash
set -eu
cd "$(dirname "$0")"
folder=$(osascript -e 'POSIX path of (choose folder with prompt "Choose a game folder to connect to Leveldesk")')
python3 leveldesk.py attach "$folder" --dry-run
printf '\nInstall these local files and open the dashboard? [y/N] '
read -r reply
case "$reply" in
  y|Y|yes|Yes) exec python3 leveldesk.py attach "$folder" ;;
esac
