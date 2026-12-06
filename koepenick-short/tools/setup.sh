#!/usr/bin/env bash
# One-time setup: libraries, map data and font in ~/.cache/tarih-videosu (or $TARIH_VIDEO_HOME).
set -e
HOME_DIR="${TARIH_VIDEO_HOME:-$HOME/.cache/tarih-videosu}"
mkdir -p "$HOME_DIR"
cd "$HOME_DIR"
[ -f package.json ] || npm init -y >/dev/null
if [ ! -d node_modules/world-atlas ] || [ ! -d node_modules/@fontsource/patrick-hand ] || [ ! -d node_modules/d3 ]; then
  npm i --silent d3@7.8.5 topojson-client@3.1.0 world-atlas@2 @fontsource/patrick-hand >/dev/null
fi
# Playwright: use a global one if present, otherwise install locally with Chromium
if ! node -e "require('playwright')" 2>/dev/null && [ ! -d node_modules/playwright ]; then
  npm i --silent playwright >/dev/null && npx playwright install chromium
fi
command -v ffmpeg >/dev/null || { echo "ffmpeg missing: install it (apt-get install -y ffmpeg / brew install ffmpeg)"; exit 1; }
python3 -c "import numpy" 2>/dev/null || pip install --quiet numpy
echo "ready: $HOME_DIR"
