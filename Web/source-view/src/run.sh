#!/bin/sh
set -eu

flag="${GZCTF_FLAG:-}"
if [ -z "$flag" ]; then
  flag='HIB{source_view_local}'
fi

printf '%s\n' "$flag" > /app/flag.txt
exec python /app/app.py
