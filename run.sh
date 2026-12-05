#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

# Не даём Android усыплять процесс в Termux
if [ -n "$PREFIX" ] && printf '%s' "$PREFIX" | grep -q "com.termux"; then
    if command -v termux-wake-lock >/dev/null 2>&1; then
        termux-wake-lock || true
    fi
fi

if [ -x ".venv/bin/python" ]; then
    exec .venv/bin/python main.py
else
    exec python main.py
fi
