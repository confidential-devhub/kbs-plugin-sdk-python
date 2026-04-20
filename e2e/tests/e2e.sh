#!/usr/bin/env bash
# End-to-end tests for the echo plugin via KBS external plugin API.
#
# POST requests go through the InsecureAllowAll admin path — no TEE hardware
# needed. GET requests on the external plugin path require a valid client
# attestation token (real TEE evidence), so those are out of scope here.
#
# Usage:
#   e2e.sh       — run against insecure echo-plugin (port 50051)
#   e2e.sh --tls — run against TLS echo-plugin (port 50052)
set -euo pipefail

KBS_URL="${KBS_URL:-http://localhost:8080}"
ENDPOINT="$KBS_URL/kbs/v0/external/echo-test/hello"

PASS=0
FAIL=0

pass() { echo "  PASS: $1"; PASS=$((PASS + 1)); }
fail() { echo "  FAIL: $1"; FAIL=$((FAIL + 1)); }

wait_for_kbs() {
    echo "Waiting for KBS at $KBS_URL ..."
    for i in $(seq 1 30); do
        # KBS has no /health endpoint — any HTTP response means it is up.
        if curl -s --max-time 2 -o /dev/null "$KBS_URL/kbs/v0/" 2>/dev/null; then
            echo "KBS ready."
            return
        fi
        sleep 2
    done
    echo "ERROR: KBS did not become ready within 60s" >&2
    exit 1
}

test_post_echo() {
    echo "--- POST /external/echo-test/hello ---"
    body=$(curl -sf -X POST \
        -H "Content-Type: text/plain" \
        -d "hello-world" \
        "$ENDPOINT")
    if echo "$body" | grep -q "Echo: method=POST"; then
        pass "POST returns echo response"
    else
        fail "POST unexpected body: $body"
    fi
}

test_post_body_len_reflected() {
    echo "--- POST body_len reflected ---"
    body=$(curl -sf -X POST \
        -H "Content-Type: text/plain" \
        -d "hello-world" \
        "$ENDPOINT")
    if echo "$body" | grep -q "body_len=11"; then
        pass "POST reflects correct body_len"
    else
        fail "POST body_len mismatch: $body"
    fi
}

test_post_path_reflected() {
    echo "--- POST path segments reflected ---"
    body=$(curl -sf -X POST \
        -H "Content-Type: text/plain" \
        -d "" \
        "$KBS_URL/kbs/v0/external/echo-test/foo/bar")
    if echo "$body" | grep -q "foo.*bar\|'foo'.*'bar'"; then
        pass "POST reflects path segments"
    else
        fail "POST path not reflected: $body"
    fi
}

test_get_requires_attestation() {
    echo "--- GET requires attestation token (expected 401) ---"
    status=$(curl -s -o /dev/null -w "%{http_code}" "$ENDPOINT")
    if [[ "$status" == "401" ]]; then
        pass "GET correctly returns 401 without attestation token"
    else
        fail "GET expected 401, got $status"
    fi
}

wait_for_kbs
echo ""
echo "Running e2e tests against $ENDPOINT"
echo ""

test_post_echo
test_post_body_len_reflected
test_post_path_reflected
test_get_requires_attestation

echo ""
echo "Results: $PASS passed, $FAIL failed"
[[ $FAIL -eq 0 ]]
