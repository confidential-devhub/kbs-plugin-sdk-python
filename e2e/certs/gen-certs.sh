#!/usr/bin/env bash
# Generates a CA cert and a leaf server cert for the echo-plugin TLS service.
#
# rustls (used by KBS) enforces RFC 5280 strictly: a certificate with the
# CA basic constraint cannot be presented as a leaf/end-entity cert. So we
# generate a proper two-tier chain:
#   ca.key / ca.pem          — CA (signs the server cert, used by KBS to verify)
#   echo-plugin.key / .crt  — leaf server cert (no CA constraint, SAN=echo-plugin)
#   echo-plugin-ca.pem       — copy of ca.pem for the KBS config ca_cert_path
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT="${SCRIPT_DIR}"

if [[ -f "$OUT/echo-plugin.crt" && -f "$OUT/echo-plugin.key" ]]; then
    echo "Certs already exist — remove $OUT/echo-plugin.{crt,key} to regenerate."
    exit 0
fi

# CA key and self-signed CA certificate
openssl req -x509 \
    -newkey ec -pkeyopt ec_paramgen_curve:P-256 \
    -keyout "$OUT/ca.key" \
    -out    "$OUT/ca.pem" \
    -days 3650 -nodes \
    -subj "/CN=echo-plugin-ca" \
    -addext "basicConstraints=critical,CA:true" \
    -addext "keyUsage=critical,keyCertSign,cRLSign"

# Server (leaf) key and CSR
openssl req \
    -newkey ec -pkeyopt ec_paramgen_curve:P-256 \
    -keyout "$OUT/echo-plugin.key" \
    -out    "$OUT/echo-plugin.csr" \
    -nodes \
    -subj "/CN=echo-plugin"

# Sign the leaf cert with the CA — no CA basic constraint, SAN matches the
# docker-compose service name so KBS can verify the hostname.
openssl x509 -req \
    -in     "$OUT/echo-plugin.csr" \
    -CA     "$OUT/ca.pem" \
    -CAkey  "$OUT/ca.key" \
    -CAcreateserial \
    -out    "$OUT/echo-plugin.crt" \
    -days 3650 \
    -extfile <(printf "subjectAltName=DNS:echo-plugin\nbasicConstraints=CA:false\n")

cp "$OUT/ca.pem" "$OUT/echo-plugin-ca.pem"
rm -f "$OUT/echo-plugin.csr"

echo "Generated: ca.key  ca.pem  echo-plugin.key  echo-plugin.crt  echo-plugin-ca.pem"
