#!/usr/bin/env bash
set -euo pipefail
m(){ printf '################# MALFUNCTION %s #################\n' "$1" >&2; exit 1; }
[ "$EUID" -eq 0 ] || m 1
d=$(dirname "$(readlink -f "$0")")
[ -r "$d/hosts.txt" ] || m 2
sed -i '/# bnuy$/d' /etc/hosts
while read -r h; do printf '127.0.0.1 %s # bnuy\n' "$h"; done <"$d/hosts.txt" >>/etc/hosts
echo 'net.ipv4.ip_unprivileged_port_start=80' >/etc/sysctl.d/90-bnuy.conf
sysctl -q -p /etc/sysctl.d/90-bnuy.conf
