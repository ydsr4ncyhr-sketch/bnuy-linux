#!/usr/bin/env bash
set -uo pipefail

d=$(cd "$(dirname "$0")" && pwd)
m=$HOME/.config/mocktail/config.yaml

echo "stopping mocktail, proxy, apache, udpproxy"
v=()
k(){ q=$(cat "$1" 2>/dev/null) && grep -qa "$2" "/proc/$q/cmdline" 2>/dev/null && v+=("$q"); }
k "$d/mocktail/mocktail.pid" Mocktail
k "$d/mocktail/proxy/proxy.pid" proxy.py
for q in $(pgrep -f 'Mocktail-.*AppImage --launch-uri|/bin/mocktail --launch-uri'); do v+=("$q"); done
for q in $(pgrep -x Main); do [ "$(readlink /proc/$q/exe)" = /app/bin/sober ] || v+=("$q"); done
if [ ${#v[@]} -gt 0 ]; then
	kill "${v[@]}" 2>/dev/null
	sleep 3
	kill -9 "${v[@]}" 2>/dev/null
fi
WINEPREFIX="$d/prefix/pfx" "$HOME/.local/share/madwine/proton/GE-Proton11-5-x86_64/files/bin/wineserver" -k 2>/dev/null

if [ -f "$m.launch-bak" ]; then
	cp "$m.launch-bak" "$m"
	echo "config.yaml restored"
fi

rm -f "$d/mocktail/mocktail.pid" "$d/mocktail/proxy/proxy.pid"
sleep 2
ss -ltnuH '( sport = :80 or sport = :443 or sport = :53640 or sport = :58443 )' 2>/dev/null
echo "done, ports above should be empty"
