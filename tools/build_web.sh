#!/usr/bin/env bash
# Builds the browser version into build/web/.
# Then repacks the engine and game-data files as .js so the claude.ai artifact host can serve them
# (see tools/patch_web_html.py). Needs Godot 4.7.2 and its web export templates installed.
set -euo pipefail
cd "$(dirname "$0")/.."
GODOT="${GODOT:-godot}"
rm -rf build/web && mkdir -p build/web
"$GODOT" --headless --path . --export-release "Web" build/web/index.html
python3 tools/patch_web_html.py build/web
ls -la build/web
