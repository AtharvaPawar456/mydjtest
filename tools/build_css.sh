#!/bin/sh
# Rebuild mainapp/static/mainapp/css/site.css from the templates (Task 15).
# Downloads the Tailwind v3 standalone CLI (no Node/npm) into tools/bin/ on first run.
set -e
cd "$(dirname "$0")/.."
VER=v3.4.17
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*) ASSET=tailwindcss-windows-x64.exe; BIN=tools/bin/tailwindcss.exe ;;
  Darwin) ASSET=tailwindcss-macos-$( [ "$(uname -m)" = arm64 ] && echo arm64 || echo x64); BIN=tools/bin/tailwindcss ;;
  *) ASSET=tailwindcss-linux-$( [ "$(uname -m)" = aarch64 ] && echo arm64 || echo x64); BIN=tools/bin/tailwindcss ;;
esac
if [ ! -x "$BIN" ]; then
  mkdir -p tools/bin
  curl -sSL -o "$BIN" "https://github.com/tailwindlabs/tailwindcss/releases/download/$VER/$ASSET"
  chmod +x "$BIN"
fi
python tools/collect_db_classes.py || echo "warning: could not refresh DB class safelist; using the existing one"
"$BIN" -c tools/tailwind.config.js -i tools/tailwind.input.css -o mainapp/static/mainapp/css/site.css --minify
