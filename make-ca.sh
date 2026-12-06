#!/usr/bin/env bash
set -euo pipefail
m(){ printf '################# MALFUNCTION %s #################\n' "$1" >&2; exit 1; }
d=$(cd "$(dirname "$0")" && pwd)
p="$d/mocktail/proxy"
s=$HOME/.local/share/mocktail/payloads/3222-a67a91ef96c700c0730acd36a250c2f93cfafbc1/assets/ssl/cacert.pem
c="$d/Bnuy Plaza Client/2026E/ssl/cacert.pem"
command -v openssl >/dev/null || m 24
[ -f "$s" ] || m 25
[ -f "$c" ] || m 26
if [ ! -f "$p/ca.key" ]; then
	(umask 077; openssl req -x509 -newkey rsa:2048 -nodes -keyout "$p/ca.key" -out "$p/ca.crt" -days 3650 \
		-subj /CN=BnuyPlazaLocalProxyCA \
		-addext 'basicConstraints=critical,CA:TRUE,pathlen:0' \
		-addext 'keyUsage=critical,digitalSignature,keyCertSign,cRLSign' 2>/dev/null)
	chmod 644 "$p/ca.crt"
	echo "new proxy CA in mocktail/proxy"
fi
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT
awk -v t="$t" '/BEGIN CERT/{n++} n{print > (t "/" n ".pem")} /END CERT/{close(t "/" n ".pem")}' "$c"
r=
for f in "$t"/*.pem; do
	openssl x509 -in "$f" -noout -subject 2>/dev/null | grep -q 'CN *= *RBLXHUBCertificateAuthority' && { r=$f; break; }
done
[ -n "$r" ] || m 27
cat "$s" "$r" "$p/ca.crt" >"$d/mocktail/cacert_bnuy.pem"
echo "mocktail/cacert_bnuy.pem: $(grep -c 'BEGIN CERT' "$d/mocktail/cacert_bnuy.pem") certs"
