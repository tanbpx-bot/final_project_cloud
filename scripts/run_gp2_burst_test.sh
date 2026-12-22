#!/usr/bin/env bash
# Parallel gp2 burst credit exhaustion test: gp2 20 GiB (baseline 100 IOPS) vs gp2 100 GiB (baseline 300 IOPS).
# Running both volumes concurrently drains their 5.4M initial I/O burst credits in ~31-33 min
# instead of ~70 min sequentially, then records steady-state baseline IOPS for comparison.
#
# Usage:
#   sudo ./scripts/run_gp2_burst_test.sh <dev_gp2_20g> <dev_gp2_100g> [output_dir=results/burst]
# Example:
#   sudo ./scripts/run_gp2_burst_test.sh /dev/nvme1n1 /dev/nvme2n1 results/burst
set -euo pipefail

if [[ $EUID -ne 0 ]]; then
  echo "Please run with sudo: sudo $0 <dev_gp2_20g> <dev_gp2_100g> [output_dir]" >&2
  exit 1
fi

if [[ $# -lt 2 || $# -gt 3 ]]; then
  echo "Usage: sudo $0 <dev_gp2_20g> <dev_gp2_100g> [output_dir=results/burst]" >&2
  exit 1
fi

DEV_20G="$1"
DEV_100G="$2"
OUT_DIR="${3:-results/burst}"
RUNTIME="${RUNTIME:-2280}"        # 38 minutes (exhausts 5.4M credits at ~31m & ~33.3m + ~5m steady baseline)
LOG_AVG_MSEC="${LOG_AVG_MSEC:-10000}" # Log average IOPS every 10 seconds
TEST_SIZE="${TEST_SIZE:-1G}"

if [[ "$DEV_20G" == "$DEV_100G" ]]; then
  echo "ERROR: dev_gp2_20g and dev_gp2_100g must be two distinct EBS devices." >&2
  exit 1
fi

for cmd in fio lsblk findmnt python3; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "ERROR: required command '$cmd' not found." >&2
    exit 1
  fi
done

get_root_disk() {
  local root_src parent
  root_src="$(findmnt -n -o SOURCE /)"
  parent="$(lsblk -no PKNAME "$root_src" 2>/dev/null || true)"
  if [[ -n "$parent" ]]; then
    echo "/dev/${parent}"
  else
    echo "$root_src"
  fi
}

assert_safe_device() {
  local dev="$1"
  local root_disk
  root_disk="$(get_root_disk)"
  if [[ ! -b "$dev" ]]; then
    echo "ERROR: '$dev' is not a valid block device." >&2
    exit 1
  fi
  if [[ "$dev" == "$root_disk" || "$dev" == "${root_disk}"* ]]; then
    echo "SAFETY ABORT: '$dev' belongs to root OS disk ($root_disk)." >&2
    exit 1
  fi
  if lsblk -no MOUNTPOINT "$dev" | grep -qE '\S'; then
    echo "SAFETY ABORT: '$dev' is currently mounted." >&2
    exit 1
  fi
}

assert_safe_device "$DEV_20G"
assert_safe_device "$DEV_100G"

mkdir -p "$OUT_DIR"

echo "========================================================================"
echo " Parallel gp2 Burst Credit Exhaustion Benchmark"
echo " gp2 20 GiB  (baseline 100 IOPS) : $DEV_20G"
echo " gp2 100 GiB (baseline 300 IOPS) : $DEV_100G"
echo " Duration                        : ${RUNTIME}s (~$((RUNTIME / 60)) min), 4K randread, QD=32"
echo " Output Directory                : $OUT_DIR"
echo "========================================================================"

echo "[1/3] Prefilling $TEST_SIZE on both gp2 volumes in parallel..."
fio --name=prefill20  --filename="$DEV_20G"  --ioengine=libaio --direct=1 --rw=write --bs=1m --iodepth=16 --size="$TEST_SIZE" --output-format=terse >/dev/null &
PID_P1=$!
fio --name=prefill100 --filename="$DEV_100G" --ioengine=libaio --direct=1 --rw=write --bs=1m --iodepth=16 --size="$TEST_SIZE" --output-format=terse >/dev/null &
PID_P2=$!
wait "$PID_P1" "$PID_P2"
echo "      Prefill complete."

echo "[2/3] Launching sustained 4K randread on both gp2 volumes concurrently..."
fio --name=gp2_20g_burst \
  --filename="$DEV_20G" \
  --ioengine=libaio --direct=1 \
  --rw=randread --bs=4k --iodepth=32 --numjobs=2 --group_reporting \
  --size="$TEST_SIZE" --time_based --runtime="$RUNTIME" --randrepeat=0 \
  --write_iops_log="${OUT_DIR}/gp2_20g" --log_avg_msec="$LOG_AVG_MSEC" \
  --output-format=json --output="${OUT_DIR}/gp2_20g_burst_summary.json" &
PID_20=$!

fio --name=gp2_100g_burst \
  --filename="$DEV_100G" \
  --ioengine=libaio --direct=1 \
  --rw=randread --bs=4k --iodepth=32 --numjobs=2 --group_reporting \
  --size="$TEST_SIZE" --time_based --runtime="$RUNTIME" --randrepeat=0 \
  --write_iops_log="${OUT_DIR}/gp2_100g" --log_avg_msec="$LOG_AVG_MSEC" \
  --output-format=json --output="${OUT_DIR}/gp2_100g_burst_summary.json" &
PID_100=$!

START_EPOCH=$(date +%s)
echo "      PIDs: gp2_20g=$PID_20, gp2_100g=$PID_100. Printing live 10s IOPS every 60s..."
while kill -0 "$PID_20" 2>/dev/null || kill -0 "$PID_100" 2>/dev/null; do
  sleep 60
  ELAPSED=$(( $(date +%s) - START_EPOCH ))
  L20=$(tail -n 1 "${OUT_DIR}/gp2_20g_iops.1.log" 2>/dev/null | awk -F',' '{gsub(/ /,"",$2); print $2}' || echo "...")
  L100=$(tail -n 1 "${OUT_DIR}/gp2_100g_iops.1.log" 2>/dev/null | awk -F',' '{gsub(/ /,"",$2); print $2}' || echo "...")
  printf "      [%02dm %02ds] Latest job-1 IOPS (x2 jobs) -> gp2_20g: %s | gp2_100g: %s\n" $((ELAPSED/60)) $((ELAPSED%60)) "${L20:-...}" "${L100:-...}"
done

wait "$PID_20" "$PID_100"

echo "[3/3] Merging per-job fio IOPS logs into ${OUT_DIR}/gp2_burst_timeseries.csv ..."
python3 - "$OUT_DIR" << 'PYEOF'
from __future__ import annotations
import csv, glob, os, sys
from collections import defaultdict

out_dir = sys.argv[1]

def read_total_iops_series(prefix: str) -> dict[int, float]:
    # Sum IOPS across numjobs (gp2_20g_iops.1.log, gp2_20g_iops.2.log, ...) per 10s bucket
    buckets: dict[int, float] = defaultdict(float)
    for path in sorted(glob.glob(os.path.join(out_dir, f"{prefix}_iops.*.log"))):
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                parts = [p.strip() for p in line.split(",")]
                if len(parts) < 2:
                    continue
                ms = int(float(parts[0]))
                iops = float(parts[1])
                sec_bucket = int(round(ms / 10000.0)) * 10
                buckets[sec_bucket] += iops
    return buckets

s20 = read_total_iops_series("gp2_20g")
s100 = read_total_iops_series("gp2_100g")
all_secs = sorted(set(s20.keys()) & set(s100.keys()))

csv_path = os.path.join(out_dir, "gp2_burst_timeseries.csv")
with open(csv_path, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["elapsed_sec", "elapsed_min", "gp2_20g_iops", "gp2_100g_iops"])
    for sec in all_secs:
        w.writerow([sec, round(sec / 60.0, 2), round(s20[sec], 1), round(s100[sec], 1)])

print(f"Wrote {len(all_secs)} time points -> {csv_path}")
if all_secs:
    first_3 = all_secs[:3]
    last_6 = all_secs[-6:]
    avg_start_20 = sum(s20[s] for s in first_3) / len(first_3)
    avg_start_100 = sum(s100[s] for s in first_3) / len(first_3)
    avg_end_20 = sum(s20[s] for s in last_6) / len(last_6)
    avg_end_100 = sum(s100[s] for s in last_6) / len(last_6)
    print(f"Burst phase (initial)   -> gp2_20g: {avg_start_20:.1f} IOPS | gp2_100g: {avg_start_100:.1f} IOPS")
    print(f"Steady baseline (final) -> gp2_20g: {avg_end_20:.1f} IOPS | gp2_100g: {avg_end_100:.1f} IOPS")
PYEOF

if [[ -n "${SUDO_USER:-}" ]]; then
  chown -R "${SUDO_USER}:${SUDO_USER}" "$OUT_DIR"
fi

echo "=== gp2 Burst Exhaustion Test Complete ==="
