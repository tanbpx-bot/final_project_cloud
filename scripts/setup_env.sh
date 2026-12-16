#!/usr/bin/env bash
# Install EBS benchmarking tools on Amazon Linux 2023 or Ubuntu EC2 instances.
set -euo pipefail

if [[ $EUID -ne 0 ]]; then
  echo "Please run with sudo: sudo $0" >&2
  exit 1
fi

echo "=== Detecting package manager and installing benchmark tools ==="
if command -v dnf >/dev/null 2>&1; then
  dnf -y update
  dnf -y install fio mdadm nvme-cli jq sysstat python3 awscli
elif command -v yum >/dev/null 2>&1; then
  yum -y update
  yum -y install fio mdadm nvme-cli jq sysstat python3 awscli
elif command -v apt-get >/dev/null 2>&1; then
  apt-get update -y
  DEBIAN_FRONTEND=noninteractive apt-get install -y fio mdadm nvme-cli jq sysstat python3 awscli
else
  echo "Unsupported OS package manager (expected dnf, yum, or apt-get)." >&2
  exit 1
fi

echo ""
echo "=== Installed tool versions ==="
fio --version
mdadm --version 2>&1 || true
nvme version || true
jq --version
python3 --version
aws --version

echo ""
echo "=== Current block devices ==="
lsblk -o NAME,SIZE,TYPE,MOUNTPOINT,MODEL
