#!/usr/bin/env bash
# Create, inspect, or cleanly destroy a 2-volume RAID 0 array on EBS using mdadm.
# Usage:
#   sudo ./scripts/setup_raid0.sh create /dev/nvme1n1 /dev/nvme2n1 [/dev/md0]
#   sudo ./scripts/setup_raid0.sh status [/dev/md0]
#   sudo ./scripts/setup_raid0.sh destroy /dev/md0 /dev/nvme1n1 /dev/nvme2n1
set -euo pipefail

if [[ $EUID -ne 0 ]]; then
  echo "Please run with sudo: sudo $0 ..." >&2
  exit 1
fi

ACTION="${1:-}"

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

assert_safe_block_device() {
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
    echo "SAFETY ABORT: '$dev' (or one of its partitions) is currently mounted." >&2
    exit 1
  fi
}

case "$ACTION" in
  create)
    if [[ $# -lt 3 || $# -gt 4 ]]; then
      echo "Usage: sudo $0 create <dev1> <dev2> [md_device=/dev/md0]" >&2
      exit 1
    fi
    DEV1="$2"
    DEV2="$3"
    MD_DEV="${4:-/dev/md0}"
    CHUNK_KB="${RAID_CHUNK_KB:-256}"

    if [[ "$DEV1" == "$DEV2" ]]; then
      echo "ERROR: dev1 and dev2 must be two distinct EBS block devices." >&2
      exit 1
    fi

    assert_safe_block_device "$DEV1"
    assert_safe_block_device "$DEV2"

    echo "=== Creating RAID 0 array $MD_DEV from $DEV1 and $DEV2 (chunk=${CHUNK_KB}K) ==="
    mdadm --create --verbose "$MD_DEV" \
      --level=0 \
      --raid-devices=2 \
      --chunk="$CHUNK_KB" \
      --force \
      "$DEV1" "$DEV2"

    udevadm settle
    echo ""
    echo "=== /proc/mdstat ==="
    cat /proc/mdstat
    echo ""
    echo "=== mdadm --detail $MD_DEV ==="
    mdadm --detail "$MD_DEV"
    echo ""
    echo "=== lsblk ==="
    lsblk -o NAME,SIZE,TYPE,MOUNTPOINT,MODEL
    ;;

  status)
    MD_DEV="${2:-/dev/md0}"
    echo "=== /proc/mdstat ==="
    cat /proc/mdstat
    if [[ -b "$MD_DEV" ]]; then
      echo ""
      echo "=== mdadm --detail $MD_DEV ==="
      mdadm --detail "$MD_DEV"
    fi
    ;;

  destroy)
    if [[ $# -lt 4 ]]; then
      echo "Usage: sudo $0 destroy <md_device> <dev1> <dev2>" >&2
      exit 1
    fi
    MD_DEV="$2"
    DEV1="$3"
    DEV2="$4"

    echo "=== Stopping RAID 0 array $MD_DEV ==="
    if [[ -b "$MD_DEV" ]]; then
      if lsblk -no MOUNTPOINT "$MD_DEV" | grep -qE '\S'; then
        echo "SAFETY ABORT: Unmount $MD_DEV before destroying it." >&2
        exit 1
      fi
      mdadm --stop "$MD_DEV"
    else
      echo "Note: $MD_DEV is not active."
    fi

    echo "=== Clearing RAID superblocks on $DEV1 and $DEV2 ==="
    for d in "$DEV1" "$DEV2"; do
      if [[ -b "$d" ]]; then
        assert_safe_block_device "$d"
        mdadm --zero-superblock "$d" || true
      fi
    done

    udevadm settle
    echo ""
    echo "=== /proc/mdstat (after destroy) ==="
    cat /proc/mdstat
    echo "Done. You can now safely detach and delete the two EBS volumes."
    ;;

  *)
    echo "Usage:" >&2
    echo "  sudo $0 create <dev1> <dev2> [md_device=/dev/md0]" >&2
    echo "  sudo $0 status [md_device=/dev/md0]" >&2
    echo "  sudo $0 destroy <md_device> <dev1> <dev2>" >&2
    exit 1
    ;;
esac
