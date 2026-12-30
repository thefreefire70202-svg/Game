#!/data/data/com.termux/files/usr/bin/bash
set -eu
cd "$(dirname "$0")/.."
python -m pip install -e .
guildbot init
exec guildbot "$@"
