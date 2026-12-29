#!/usr/bin/env bash
set -euo pipefail
out="${1:?fresh output directory}"
test ! -e "$out"
mkdir -p "$out/results"
/usr/bin/python3 produksjon/footprints.py "$out"
cp "$out/Footprint-check.csv" "$out/results/"
python produksjon/build.py "$out" "$2"
python produksjon/connectors.py "$out" | tee "$out/results/TE-check.txt"
python produksjon/jlc.py "$out" "$2"
python produksjon/verify.py "$out" | tee "$out/results/Kobberkontroll.txt"
python -m zipfile -c "$out/results/AdaptiveEFI_P19B_Gerber.zip" "$out"/cam/P19*
