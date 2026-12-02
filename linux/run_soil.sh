#!/usr/bin/env bash
# Soil laboratory results vs Sentinel-2 bare-soil images.
#
#   bash linux/run_soil.sh
#       Self-test on invented data. Needs no lab file and no internet.
#
#   bash linux/run_soil.sh collect lab_results.csv [soil_pack]
#       On a computer WITH internet: fetch the small image windows around each
#       sample (plus terrain) into one folder, the "image pack".
#
#   bash linux/run_soil.sh lab_results.csv soil_pack
#       On any machine, NO internet needed: analyse the pack.
#
#   bash linux/run_soil.sh lab_results.csv
#       Both at once, reading images online.
#
# Lab file columns: sample_id, lat, lon, date (YYYY-MM-DD), then one column per
# lab property (e.g. organic_carbon_pct, clay_pct). depth/method/unit are kept
# as notes. linux/example_lab_results_SYNTHETIC.csv shows the format; its
# values are invented and prove nothing.
# Output: out/soil-<timestamp>/SUMMARY.md plus one log per step. The report
# holds only summary numbers. The pack and features.csv DO hold sample
# locations: keep them with the private lab data, never in the repository.
set -uo pipefail
cd "$(dirname "$0")/.."
# shellcheck disable=SC1091
[ -f .venv-linux/bin/activate ] && . .venv-linux/bin/activate
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
OUT="out/soil-$STAMP"
mkdir -p "$OUT"
SUMMARY="$OUT/SUMMARY.md"
WORKERS="${WORKERS:-$(nproc 2>/dev/null || echo 4)}"
SOIL="python pipeline/run_soil_link.py"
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
  echo "- arguments: ${*:-self-test}"
  echo
  echo "| step | result | time | command |"
  echo "|---|---|---|---|"
} > "$SUMMARY"

need_file() { [ -f "$1" ] || { echo "no such file: $1"; exit 2; }; }

if [ $# -eq 0 ]; then
  step selftest $SOIL demo --out "$OUT/selftest.json"

elif [ "$1" = "benchmark" ]; then
  # Timing at larger sample counts from a real pack (synthetic copies).
  step benchmark python linux/benchmark_soil.py --pack "${2:-soil_pack}"     --sizes ${SIZES:-1000 5000 10000} --workers "$WORKERS"

elif [ "$1" = "collect" ]; then
  LAB="${2:?usage: run_soil.sh collect lab_results.csv [soil_pack]}"
  PACK="${3:-soil_pack}"
  need_file "$LAB"
  step collect $SOIL features --samples "$LAB" --out "$PACK/features_online.csv" \
    --workers "$WORKERS" --pack "$PACK"
  n=$(find "$PACK/cache" -name '*.npz' 2>/dev/null | wc -l)
  echo "- image pack: $PACK, $n image windows, $(du -sh "$PACK" | cut -f1)" >> "$SUMMARY"
  tail -1 "$SUMMARY"

else
  LAB="$1"
  need_file "$LAB"
  if [ $# -ge 2 ]; then
    PACK="$2"
    [ -d "$PACK/cache" ] || { echo "not an image pack: $PACK"; exit 2; }
    step features $SOIL features --samples "$LAB" --out "$OUT/features.csv" \
      --offline-pack "$PACK"
    CACHE="$PACK/cache"
  else
    step features $SOIL features --samples "$LAB" --out "$OUT/features.csv" \
      --workers "$WORKERS" --cache-dir "$OUT/cache"
    CACHE="$OUT/cache"
  fi
  step bare_soil_share $SOIL availability --cache-dir "$CACHE" \
    --features "$OUT/features.csv" --out "$OUT/bare_soil_share.json"
  step evaluate $SOIL evaluate --samples "$LAB" \
    --features "$OUT/features.csv" --out "$OUT/report.json" --workers "$WORKERS"
fi

echo; echo "Summary: $SUMMARY"
exit $status
