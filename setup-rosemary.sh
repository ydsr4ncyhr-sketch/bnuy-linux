#!/usr/bin/env bash
set -euo pipefail

m(){ printf '################# MALFUNCTION %s #################\n' "$1" >&2; exit 1; }
d=$(cd "$(dirname "$0")" && pwd)
q=$d/mocktail/proxy
r=$d/rosemary
s=$r/src
x=$r/client/RobloxPlayer.app
w=17a0491ed47de37cb7333409a30a9ce718e6c81dfe81bba25f6fb152e5ebaa56

for i in git cargo curl unzip openssl sha256sum; do command -v "$i" >/dev/null || m 34; done
mkdir -p "$r"

echo "[1/3] proxy CA"
if [ ! -f "$q/ca.key" ]; then
	(umask 077; openssl req -x509 -newkey rsa:2048 -nodes -keyout "$q/ca.key" -out "$q/ca.crt" -days 3650 \
		-subj /CN=BnuyPlazaLocalProxyCA \
		-addext 'basicConstraints=critical,CA:TRUE,pathlen:0' \
		-addext 'keyUsage=critical,digitalSignature,keyCertSign,cRLSign' 2>/dev/null)
	chmod 644 "$q/ca.crt"
fi

echo "[2/3] mac client 0.712.0.7120919"
if [ ! -d "$x" ]; then
	curl -fL --progress-bar -o "$r/client.zip" https://setup.rbxcdn.com/mac/version-32eefca77f3c4d1f-RobloxPlayer.zip || m 35
	echo "$w  $r/client.zip" | sha256sum -c --quiet || m 35
	unzip -q -o "$r/client.zip" -d "$r/client"
	rm "$r/client.zip"
fi
c=$x/Contents/Resources/ssl/cacert.pem
grep -qF "$(sed -n 5p "$q/ca.crt")" "$c" || cat "$q/ca.crt" >>"$c"

echo "[3/3] rosemary 0.6.1"
[ -d "$s" ] || git clone -q -c advice.detachedHead=false --depth 1 --branch v0.6.1 https://github.com/microlift/rosemary "$s"
grep -q copy_levels "$s/crates/metal/src/encoder/mod.rs" || git -C "$s" apply "$d/patches/rosemary.patch"
(cd "$s" && cargo build --release --locked --bin rosemary)
echo "done, run ./launch-rosemary.sh"
