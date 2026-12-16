#!/usr/bin/env bash
# Download the Quran and Hadith source files used by fill_sources.py.
# Usage: tools/get_sources.sh <dir>
set -euo pipefail
d="${1:-sources}"; mkdir -p "$d"
Q=https://raw.githubusercontent.com/fawazahmed0/quran-api/1/editions
H=https://raw.githubusercontent.com/fawazahmed0/hadith-api/1/editions
curl -fsSL -o "$d/ara-quransimple.json"  "$Q/ara-quransimple.json"
curl -fsSL -o "$d/eng-ummmuhammad.json"  "$Q/eng-ummmuhammad.json"   # Saheeh International
curl -fsSL -o "$d/eng-abdelhaleem.json"  "$Q/eng-abdelhaleem.json"
for c in bukhari muslim; do
  curl -fsSL -o "$d/editions_ara-$c.json" "$H/ara-$c.json"
  curl -fsSL -o "$d/editions_eng-$c.json" "$H/eng-$c.json"
done
echo "Sources saved in $d"
