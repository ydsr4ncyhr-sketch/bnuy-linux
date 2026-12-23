#!/usr/bin/env bash
set -uo pipefail

d=$(cd "$(dirname "$0")" && pwd)
c="$d/Bnuy Plaza Client"
p=$HOME/.local/share/madwine/proton/GE-Proton11-5-x86_64
u=$HOME/.local/share/madwine/umu/umu/umu-run
q=$d/mocktail/proxy
r=$d/rosemary
a=$r/src/target/release/rosemary
x=$r/client/RobloxPlayer.app
w=$c/webserver/apache/www/clientsettings/v2/settings/application/PCDesktopClient.php
o=58445
v=0.712.0.7120919,version-32eefca77f3c4d1f,
n='roblox://experiences/start?placeId=112203026095205'

m(){ printf '################# MALFUNCTION %s #################\n' "$1" >&2; exit 1; }
h(){ curl -sk -o /dev/null --connect-timeout 1 https://127.0.0.1:443/; }
g(){ ss -lnuH 'sport = :53640' | grep -q 127.0.0.1; }
t(){ ss -ltnH "sport = :$o" | grep -q .; }
k(){ local z; for z in /proc/[0-9]*; do { tr '\0' '\n' <"$z/environ" | grep -qx "ROSEMARY_PREFIX=$r/prefix"; } 2>/dev/null && return 0; done; return 1; }

[ -f "$c/webserver/apache/www/bnuylocal/.allow_remote" ] || m 6
[ -x "$u" ] || m 7
[ -x "$a" ] && [ -d "$x" ] || m 36
grep -qF "$(sed -n 5p "$q/ca.crt")" "$x/Contents/Resources/ssl/cacert.pem" || m 37
grep -q '"FFlagNoEndianConversionServerBit":"True"' "$w" || m 38
k && m 39

echo "[1/3] stack"
export WINEPREFIX="$d/prefix" PROTONPATH="$p" GAMEID=umu-default PROTON_VERB=run
h || { ( cd "$c" && "$u" "webserver\\apache\\bin\\httpd.exe" >"$r/apache.log" 2>&1 & ); touch "$r/stack"; }
g || { ( cd "$c/2026E" && "$u" "UDPProxy.exe" --quiet >"$r/udpproxy.log" 2>&1 & ); touch "$r/stack"; }
for i in $(seq 120); do h && g && break; sleep 1; done
h && g || m 10
unset WINEPREFIX PROTONPATH GAMEID PROTON_VERB

echo "[2/3] proxy"
y=$(cat "$r/proxy.pid" 2>/dev/null) && grep -qa proxy.py "/proc/$y/cmdline" 2>/dev/null && kill "$y"
for i in $(seq 20); do t || break; sleep 0.2; done
t && m 40
BNUY_MAC=$v BNUY_MBASE=$w BNUY_PROXY_PORT=$o setsid python3 -I "$q/proxy.py" >"$r/proxy.log" 2>&1 &
echo $! >"$r/proxy.pid"
for i in $(seq 20); do t && break; sleep 0.5; done
t || m 41

echo "[3/3] client"
j=$r/prefix/root/Users/$(id -un)/Library/Cookies/com.roblox.RobloxPlayer.cookies.tsv
[ -d "$r/prefix" ] || "$a" prefix create "$r/prefix" || m 42
mkdir -p "${j%/*}"
cut -f1 "$j" 2>/dev/null | grep -qx '\.ROBLOSECURITY' || printf '.ROBLOSECURITY\tbnuylocal\troblox.com\t/\t1\t4102444800\n' >>"$j" || m 42
export ROSEMARY_PREFIX="$r/prefix" ROSEMARY_ENVIRON="https_proxy=http://127.0.0.1:$o"
cd "$HOME"
setsid "$a" "$x" "$n" > >(head -c 67108864 >"$r/client.log"; cat >/dev/null) 2>&1 &

echo "log   $r/client.log"
echo "stop  $d/stop-rosemary.sh"
