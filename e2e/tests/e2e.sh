#!/usr/bin/env bash
# End-to-end tests for the echo plugin via KBS external plugin API.
#
# GET requests on the external plugin path require a valid client attestation
# token. We obtain one using kbs-client with the sample attester (no real TEE
# hardware needed) running inside the KBS container.
#
# Usage:
#   e2e.sh       — run against insecure echo-plugin (port 50051)
#   e2e.sh --tls — run against TLS echo-plugin (port 50052)
set -euo pipefail

KBS_URL="${KBS_URL:-http://localhost:8080}"
ENDPOINT="$KBS_URL/kbs/v0/external/echo-test/hello"
TEE_KEY_PATH="/opt/confidential-containers/kbs/user-keys/tee.key"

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

# Set KBS resource policy to allow the sample attester for external plugins.
# With InsecureAllowAll admin mode any Bearer token is accepted as admin.
# The default policy allows all resources regardless of attestation claims,
# which is appropriate for a dev/e2e environment.
setup_kbs_policy() {
    # POST /kbs/v0/resource-policy with a permissive policy.
    # InsecureAllowAll accepts any Bearer token for admin operations.
    # Policy body must be base64url (no padding) encoded OPA rego bytes.
    local policy='package policy
default allow = true'
    local encoded
    encoded=$(printf '%s' "$policy" | python3 -c \
        "import sys,base64; print(base64.urlsafe_b64encode(sys.stdin.buffer.read()).decode().rstrip('='))")
    curl -sf -X POST \
        -H "Authorization: Bearer dev-token" \
        -H "Content-Type: application/json" \
        -d "{\"policy\": \"$encoded\"}" \
        "$KBS_URL/kbs/v0/resource-policy"
}

# Obtain a sample attestation token from KBS using kbs-client inside the
# KBS container. The sample attester requires no real TEE hardware.
get_attestation_token() {
    docker compose exec -T kbs kbs-client \
        --url http://localhost:8080 \
        attest \
        --tee-key-file "$TEE_KEY_PATH"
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

test_get_without_token_returns_401() {
    echo "--- GET without token → 401 ---"
    status=$(curl -s -o /dev/null -w "%{http_code}" "$ENDPOINT")
    if [[ "$status" == "401" ]]; then
        pass "GET without token correctly returns 401"
    else
        fail "GET without token expected 401, got $status"
    fi
}

test_get_with_attestation_token() {
    echo "--- GET with sample attestation token ---"
    echo "  Obtaining sample attestation token via kbs-client..."
    token=$(get_attestation_token)
    body=$(curl -sf -H "Authorization: Bearer $token" "$ENDPOINT")
    if echo "$body" | grep -q "Echo: method=GET"; then
        pass "GET with attestation token returns echo response"
    else
        fail "GET with token unexpected body: $body"
    fi
}

wait_for_kbs
echo "Configuring KBS resource policy for sample attestation..."
setup_kbs_policy
echo ""
echo "Running e2e tests against $ENDPOINT"
echo ""

test_post_echo
test_post_body_len_reflected
test_post_path_reflected
test_get_without_token_returns_401
test_get_with_attestation_token

echo ""
echo "Results: $PASS passed, $FAIL failed"
[[ $FAIL -eq 0 ]]
