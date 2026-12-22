#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
ROOT=".."
mkdir -p resources/icons
cp "$ROOT/android/assets/index.html" resources/index.html
cp "$ROOT/android/assets/nerdamer.js" resources/nerdamer.js
cp "$ROOT/seasonal.js" resources/seasonal.js
cp "$ROOT/android/res/mipmap-xxxhdpi/ic_launcher.png" resources/icons/appIcon.png
cp "$ROOT/android/res/mipmap-xxxhdpi/ic_launcher.png" resources/icons/trayIcon.png
if [ ! -d node_modules ]; then npm install --no-audit --no-fund; fi
./node_modules/.bin/neu build --release --embed-resources
ls -lh dist/
