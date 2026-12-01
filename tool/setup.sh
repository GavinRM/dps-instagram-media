#!/bin/bash
# One-time setup for a fresh session. Run from the repo root.
set -e
python3 -c "import playwright, PIL, sklearn, numpy" 2>/dev/null || pip install -q --break-system-packages playwright pillow scikit-learn numpy
mkdir -p tool/node
npm i --silent --prefix tool/node @fontsource/inter @fontsource/geist-mono @fontsource/instrument-serif @fontsource/caveat
test -x /usr/bin/google-chrome && echo "setup ok" || echo "WARNING: /usr/bin/google-chrome missing; run: python3 -m playwright install chromium and edit executable_path in tool/make_post.py"
