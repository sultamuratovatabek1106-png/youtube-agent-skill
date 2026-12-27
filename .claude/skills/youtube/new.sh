#!/usr/bin/env bash
# bash new.sh milo|unsaid <folder> : a working folder with the engine and a published film as the example
set -e; H=$(cd "$(dirname "$0")" && pwd); Y=${YT_HOME:-$HOME/yt}; [ ! -e "$2" ] || { echo "$2 already exists"; exit 1; }
mkdir -p "$(dirname "$2")"; cp -r "$H/$1" "$2"; [ $1 = unsaid ] || ln -s $Y/k "$2/k"; echo "cd $(cd "$2" && pwd); export PATH=$Y/venv/bin:\$PATH"
