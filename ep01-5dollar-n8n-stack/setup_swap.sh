#!/usr/bin/env bash
# Yasin AI Systems · EP01 2-Line Linux OOM Swap Shield (4GB NVMe Swap + swappiness=10)
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
  echo "Run as root: sudo bash setup_swap.sh"
  exit 1
fi

if swapon --show | grep -q "/swapfile"; then
  echo "[OK] /swapfile is already active."
else
  fallocate -l 4G /swapfile
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  grep -q "/swapfile" /etc/fstab || echo "/swapfile none swap sw 0 0" >> /etc/fstab
  sysctl -w vm.swappiness=10
  grep -q "vm.swappiness" /etc/sysctl.conf || echo "vm.swappiness=10" >> /etc/sysctl.conf
  echo "[OK] 4GB Swap OOM Shield activated."
fi

free -h
