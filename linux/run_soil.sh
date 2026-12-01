#!/usr/bin/env bash
# Soil laboratory results vs Sentinel-2 bare-soil images.
#   bash linux/run_soil.sh                  # synthetic self-test, no lab data needed
#   bash linux/run_soil.sh lab_results.csv  # real run on your own lab file
# Lab file columns: sample_id, lat, lon, date (YYYY-MM-DD), then one column per
# lab property (e.g. organic_carbon_pct, clay_pct). depth/method/unit are kept
# as notes. linux/example_lab_results_SYNTHETIC.csv shows the format; its
# values are invented and prove nothing.
# Output: out/soil-<timestamp>/SUMMARY.md plus one log per step. The report
# holds only summary numbers, no coordinates or sample ids.
set -uo pipefail
cd "$(dirname "$0")/.."
# shellcheck disable=SC1091
[ -f .venv-linux/bin/activate ] && . .venv-linux/bin/activate
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
OUT="out/soil-$STAMP"
mkdir -p "$OUT"
SUMMARY="$OUT/SUMMARY.md"
WORKERS="${WORKERS:-$(nproc 2>/dev/null || echo 4)}"
status=0

step() {
  local name="$1"; shift
  local t0 r
  t0=$(date +%s)
  echo "== $name"
  if "$@" > "$OUT/$name.log" 2>&1; then r=PASS; else r=FAIL; status=1; fi
  echo "| $name | $r | $(( $(date +%s) - t0 )) s | \`$*\` |" >> "$SUMMARY"
  tail -3 "$OUT/$name.log"
}

{
  echo "# Soil vs Sentinel-2 run $STAMP"
  echo
  echo "- commit: $(git rev-parse HEAD 2>/dev/null || echo 'not a git checkout')"
  echo "- input: ${1:-synthetic self-test}"
  echo
  echo "| step | result | time | command |"
  echo "|---|---|---|---|"
} > "$SUMMARY"

if [ $# -eq 0 ]; then
  step selftest python pipeline/run_soil_link.py demo --out "$OUT/selftest.json"
else
  LAB="$1"
  [ -f "$LAB" ] || { echo "no such file: $LAB"; exit 2; }
  step features python pipeline/run_soil_link.py features --samples "$LAB" \
    --out "$OUT/features.csv" --workers "$WORKERS" --cache-dir "$OUT/cache"
  step bare_soil_share python pipeline/run_soil_link.py availability \
    --cache-dir "$OUT/cache" --features "$OUT/features.csv" --out "$OUT/bare_soil_share.json"
  step evaluate python pipeline/run_soil_link.py evaluate --samples "$LAB" \
    --features "$OUT/features.csv" --out "$OUT/report.json"
fi

echo; echo "Summary: $SUMMARY"
exit $status
