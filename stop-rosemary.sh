#!/usr/bin/env bash
set -uo pipefail

d=$(cd "$(dirname "$0")" && pwd)
p=$HOME/.local/share/madwine/proton/GE-Proton11-5-x86_64
r=$d/rosemary

echo "stopping client and proxy"
v=()
for z in /proc/[0-9]*; do
	i=${z#/proc/}
	[ "$i" = "$$" ] && continue
	{ tr '\0' '\n' <"$z/environ" | grep -qx "ROSEMARY_PREFIX=$r/prefix"; } 2>/dev/null && v+=("$i")
done
y=$(cat "$r/proxy.pid" 2>/dev/null) && grep -qa proxy.py "/proc/$y/cmdline" 2>/dev/null && v+=("$y")
if [ ${#v[@]} -gt 0 ]; then
	kill "${v[@]}" 2>/dev/null
	sleep 3
	kill -9 "${v[@]}" 2>/dev/null
fi
[ -f "$r/stack" ] && WINEPREFIX="$d/prefix/pfx" "$p/files/bin/wineserver" -k 2>/dev/null
rm -f "$r/stack" "$r/proxy.pid"
echo done
