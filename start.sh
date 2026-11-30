#!/bin/sh
# Project 1300 - starts the local site and opens it in your browser.
cd "$(dirname "$0")" || exit 1
if command -v python3 >/dev/null 2>&1; then exec python3 serve.py "$@"; fi
if command -v python >/dev/null 2>&1; then exec python serve.py "$@"; fi
if command -v node >/dev/null 2>&1; then exec node serve.mjs "$@"; fi
echo "Neither Python nor Node.js was found. Install one of them and run ./start.sh again."
exit 1
