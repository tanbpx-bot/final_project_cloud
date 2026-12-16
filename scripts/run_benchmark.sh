#!/usr/bin/env bash
# Standardized Amazon EBS benchmark runner using fio.
# Measures 3 workload groups matching Week 1 design matrix:
#   - Database (OLTP): 4k randread, 4k randwrite, 8k randrw (70/30)
#   - Log / WAL:       128k sequential write
#   - Backup/Archive:  1m sequential read, 1m sequential write
#
# Usage:
#   sudo ./scripts/run_benchmark.sh <profile_name> <block_device> [output_dir]
# Example:
#   sudo ./scripts/run_benchmark.sh gp3_50g_default /dev/nvme1n1 results/raw
set -euo pipefail

if [[ $EUID -ne 0 ]]; then
  echo "Please run with sudo: sudo $0 <profile_name> <block_device> [output_dir]" >&2
  exit 1
fi

if [[ $# -lt 2 || $# -gt 3 ]]; then
  echo "Usage: sudo $0 <profile_name> <block_device> [output_dir=results/raw]" >&2
  exit 1
fi

PROFILE="$1"
DEVICE="$2"
OUT_DIR="${3:-results/raw}"

TEST_SIZE="${TEST_SIZE:-2G}"
RUNTIME="${RUNTIME:-30}"
RAMP_TIME="${RAMP_TIME:-5}"
SKIP_PREFILL="${SKIP_PREFILL:-0}"

if [[ ! "$PROFILE" =~ ^[a-zA-Z0-9_-]+$ ]]; then
  echo "ERROR: profile_name must match [a-zA-Z0-9_-]+ (got '$PROFILE')." >&2
  exit 1
fi

for cmd in fio jq lsblk findmnt blockdev; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "ERROR: required command '$cmd' not found. Run sudo ./scripts/setup_env.sh first." >&2
    exit 1
  fi
done

# Safety checks: never allow raw writes to OS root disk or any mounted device.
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

ROOT_DISK="$(get_root_disk)"
if [[ ! -b "$DEVICE" ]]; then
  echo "ERROR: '$DEVICE' is not a valid block device." >&2
  exit 1
fi
if [[ "$DEVICE" == "$ROOT_DISK" || "$DEVICE" == "${ROOT_DISK}"* ]]; then
  echo "SAFETY ABORT: '$DEVICE' belongs to root OS disk ($ROOT_DISK)." >&2
  exit 1
fi
if lsblk -no MOUNTPOINT "$DEVICE" | grep -qE '\S'; then
  echo "SAFETY ABORT: '$DEVICE' (or a partition on it) is mounted. Unmount before raw benchmarking." >&2
  exit 1
fi

mkdir -p "$OUT_DIR"

# Fetch EC2 instance metadata via IMDSv2 (best-effort, never fails outside EC2).
IMDS_TOKEN="$(curl -sS --max-time 2 -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 21600" 2>/dev/null || true)"
imds_get() {
  local path="$1"
  if [[ -n "$IMDS_TOKEN" ]]; then
    curl -sS --max-time 2 -H "X-aws-ec2-metadata-token: $IMDS_TOKEN" "http://169.254.169.254/latest/meta-data/${path}" 2>/dev/null || echo "unknown"
  else
    echo "unknown"
  fi
}

INSTANCE_TYPE="$(imds_get instance-type)"
AVAILABILITY_ZONE="$(imds_get placement/availability-zone)"
INSTANCE_ID="$(imds_get instance-id)"
DEV_SIZE_BYTES="$(blockdev --getsize64 "$DEVICE")"
DEV_SIZE_GIB="$(awk "BEGIN {printf \"%.2f\", $DEV_SIZE_BYTES / (1024*1024*1024)}")"
TIMESTAMP_UTC="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

META_FILE="${OUT_DIR}/${PROFILE}__meta.json"
jq -n \
  --arg profile "$PROFILE" \
  --arg device "$DEVICE" \
  --argjson device_size_bytes "$DEV_SIZE_BYTES" \
  --arg device_size_gib "$DEV_SIZE_GIB" \
  --arg instance_id "$INSTANCE_ID" \
  --arg instance_type "$INSTANCE_TYPE" \
  --arg availability_zone "$AVAILABILITY_ZONE" \
  --arg hostname "$(hostname)" \
  --arg kernel "$(uname -r)" \
  --arg fio_version "$(fio --version)" \
  --arg test_size "$TEST_SIZE" \
  --argjson runtime_sec "$RUNTIME" \
  --argjson ramp_time_sec "$RAMP_TIME" \
  --arg timestamp_utc "$TIMESTAMP_UTC" \
  '{
    profile: $profile,
    device: $device,
    device_size_bytes: $device_size_bytes,
    device_size_gib: $device_size_gib,
    instance_id: $instance_id,
    instance_type: $instance_type,
    availability_zone: $availability_zone,
    hostname: $hostname,
    kernel: $kernel,
    fio_version: $fio_version,
    test_size: $test_size,
    runtime_sec: $runtime_sec,
    ramp_time_sec: $ramp_time_sec,
    timestamp_utc: $timestamp_utc
  }' > "$META_FILE"

echo "========================================================================"
echo " EBS Benchmark Profile : $PROFILE"
echo " Target Block Device   : $DEVICE (${DEV_SIZE_GIB} GiB)"
echo " EC2 Instance / AZ     : $INSTANCE_TYPE ($INSTANCE_ID) @ $AVAILABILITY_ZONE"
echo " Parameters            : size=$TEST_SIZE, ramp=${RAMP_TIME}s, runtime=${RUNTIME}s, direct=1, libaio"
echo " Output Directory      : $OUT_DIR"
echo "========================================================================"

# Step 0: Prefill the test region sequentially so read workloads hit allocated blocks.
if [[ "$SKIP_PREFILL" != "1" ]]; then
  echo ""
  echo "[0/6] Prefilling $TEST_SIZE on $DEVICE (bs=1m sequential write)..."
  fio --name=prefill \
    --filename="$DEVICE" \
    --ioengine=libaio \
    --direct=1 \
    --rw=write \
    --bs=1m \
    --iodepth=16 \
    --numjobs=1 \
    --size="$TEST_SIZE" \
    --group_reporting \
    --output-format=terse >/dev/null
  echo "      Prefill complete."
fi

run_workload() {
  local idx="$1"
  local workload="$2"
  shift 2
  local out_file="${OUT_DIR}/${PROFILE}__${workload}.json"

  echo ""
  echo "[$idx/6] Running workload: $workload ..."
  fio --name="$workload" \
    --filename="$DEVICE" \
    --ioengine=libaio \
    --direct=1 \
    --group_reporting \
    --time_based \
    --ramp_time="$RAMP_TIME" \
    --runtime="$RUNTIME" \
    --randrepeat=0 \
    --lat_percentiles=1 \
    --percentile_list=50:95:99 \
    --output-format=json \
    --output="$out_file" \
    "$@"

  # Print concise human-readable line immediately for console verification/screenshots.
  jq -r '
    .jobs[0] |
    "      Read: \(.read.iops | round) IOPS, \((.read.bw_bytes / 1048576 * 100 | round) / 100) MiB/s, avg \(((.read.clat_ns.mean // 0) / 1000000 * 100 | round) / 100) ms (p95 \(((.read.clat_ns.percentile["95.000000"] // 0) / 1000000 * 100 | round) / 100) ms) | " +
    "Write: \(.write.iops | round) IOPS, \((.write.bw_bytes / 1048576 * 100 | round) / 100) MiB/s, avg \(((.write.clat_ns.mean // 0) / 1000000 * 100 | round) / 100) ms (p95 \(((.write.clat_ns.percentile["95.000000"] // 0) / 1000000 * 100 | round) / 100) ms)"
  ' "$out_file"
}

# 1-3: Database (OLTP) workloads
run_workload 1 "db_randread_4k"   --rw=randread --bs=4k  --iodepth=32 --numjobs=4 --size="$TEST_SIZE"
run_workload 2 "db_randwrite_4k"  --rw=randwrite --bs=4k --iodepth=32 --numjobs=4 --size="$TEST_SIZE"
run_workload 3 "db_randrw_8k"     --rw=randrw --rwmixread=70 --bs=8k --iodepth=32 --numjobs=4 --size="$TEST_SIZE"

# 4: Log / WAL append workload
run_workload 4 "log_seqwrite_128k" --rw=write --bs=128k --iodepth=16 --numjobs=1 --size="$TEST_SIZE"

# 5-6: Backup / Archive sequential workloads (2 non-overlapping 1G streams inside the 2G prefilled span)
run_workload 5 "backup_seqread_1m"  --rw=read  --bs=1m --iodepth=16 --numjobs=2 --size=1G --offset_increment=1G
run_workload 6 "backup_seqwrite_1m" --rw=write --bs=1m --iodepth=16 --numjobs=2 --size=1G --offset_increment=1G

# Hand ownership back to the invoking non-root user so scp / aws s3 cp works smoothly.
if [[ -n "${SUDO_USER:-}" ]]; then
  chown -R "${SUDO_USER}:${SUDO_USER}" "$OUT_DIR"
fi

echo ""
echo "=== Completed all 6 workloads for profile '$PROFILE' ==="
echo "Saved JSON files under: $OUT_DIR/${PROFILE}__*.json"
