#!/usr/bin/env bash
set -euo pipefail

d=$(cd "$(dirname "$0")" && pwd)
c="$d/Bnuy Plaza Client"
p=$HOME/.local/share/madwine/proton/GE-Proton11-5-x86_64
u=$HOME/.local/share/madwine/umu/umu/umu-run
m=$HOME/.config/mocktail/config.yaml
a=$HOME/Downloads/Mocktail-1.0.5-x86_64.AppImage

m2(){ printf '################# MALFUNCTION %s #################\n' "$1" >&2; exit 1; }

[ -f "$c/webserver/apache/www/bnuylocal/.allow_remote" ] || m2 6
[ -x "$u" ] || m2 7
[ -f "$m" ] || m2 8
[ -x "$a" ] || m2 9

echo "[1/5] server stack up"
export WINEPREFIX="$d/prefix" PROTONPATH="$p" GAMEID=umu-default PROTON_VERB=run
( cd "$c" && "$u" "webserver\\apache\\bin\\httpd.exe" >"$d/apache.run.log" 2>&1 & )
( cd "$c/2026E" && "$u" "UDPProxy.exe" --quiet >"$d/udpproxy.run.log" 2>&1 & )
echo "waiting for Apache (443) and UDPProxy (53640) to actually bind"
for i in $(seq 120); do
	curl -sk -o /dev/null --connect-timeout 1 https://127.0.0.1:443/ && \
	ss -ltnuH 2>/dev/null | grep -q '127.0.0.1:53640' && break
	sleep 1
done
ss -ltnuH 2>/dev/null | grep -q '127.0.0.1:53640' || m2 10

echo "[2/5] proxy up"
python3 "$d/mocktail/proxy/proxy.py" >"$d/mocktail/proxy/proxy.run.log" 2>&1 &
echo $! >"$d/mocktail/proxy/proxy.pid"
sleep 2

echo "[3/5] backing up config.yaml, patching network block"
cp -n "$m" "$m.launch-bak"
sed -i \
  -e 's/^  # proxy_scheme: http/  proxy_scheme: http/' \
  -e 's/^  # proxy_host: 127.0.0.1/  proxy_host: 127.0.0.1/' \
  -e 's/^  # proxy_port: 8080/  proxy_port: 58443/' \
  -e "s|^  # ca_bundle: .*|  ca_bundle: $d/mocktail/cacert_bnuy.pem|" \
  "$m"

echo "[4/5] launching Mocktail, alt cookie, this is the step that fetches real Roblox assets"
r=""
if [ -n "${RDC:-}" ]; then
	mkdir -p "$d/mocktail/rdc"
	r="ENABLE_VULKAN_RENDERDOC_CAPTURE=1 RENDERDOC_CAPFILE=$d/mocktail/rdc/Mocktail RENDERDOC_CAPOPTS= "
	echo "    [RDC] renderdoc capture layer on. in-game: press F12 at a z-fighting spot. captures -> mocktail/rdc/"
fi
l="$d/mocktail/launch.run.log"
g=()
if [ -n "${BNUY_DEBUG:-}" ]; then
	mkdir -p "$d/mocktail/debug"
	l="$d/mocktail/debug/$(date +%F_%H-%M-%S).log"
	g=(MOCKTAIL_VERBOSE=1 MOCKTAIL_TRACE_ALL=1 MOCKTAIL_FULL_TRACE=1 MOCKTAIL_ENGINE_TRACE=1
	     MOCKTAIL_WINDOW_TRACE=1 MOCKTAIL_TRACE_FPS=1 VK_LOADER_DEBUG=error,warn,layer)
	if [ -f /usr/share/vulkan/explicit_layer.d/VkLayer_khronos_validation.json ]; then
		g+=(VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_LAYER_PATH=/usr/share/vulkan/explicit_layer.d
		      VK_LAYER_VALIDATE_SYNC=1 VK_LAYER_REPORT_FLAGS=error,warn VK_LAYER_DUPLICATE_MESSAGE_LIMIT=5
		      VK_LAYER_DEBUG_ACTION=VK_DBG_LAYER_ACTION_LOG_MSG "VK_LAYER_LOG_FILENAME=$l.vk")
		echo "    [DEBUG] Vulkan validation on -> $l.vk"
	else
		printf '################# MALFUNCTION 18 #################\n' >&2
	fi
	echo "    [DEBUG] verbose log -> $l"
fi
env $r "${g[@]}" \
MOCKTAIL_ROBLOX_COOKIES='.ROBLOSECURITY=bnuylocal' \
MOCKTAIL_VALIDATE_ROBLOX_COOKIE=0 \
"$a" --launch-uri 'roblox://experiences/start?placeId=112203026095205' \
  >"$l" 2>&1 &
echo $! >"$d/mocktail/mocktail.pid"

echo "[5/5] running. check in ~15s:"
echo "  tail -f $l"
echo "  tail -f $d/Bnuy Plaza Client/webserver/apache/logs/access.log"
echo "  ls -t ~/.local/share/mocktail/android/data/files/appData/logs/ | head -1"
echo
echo "to stop and restore everything:"
echo "  $d/stop-render-check.sh"
