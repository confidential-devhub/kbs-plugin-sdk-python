#!/usr/bin/env bash
# Usage: scripts/release.sh <trustee-tag> [sdk-patch]
# Example: scripts/release.sh v0.10.0 0
#
# SDK version follows TRUSTEE_MAJOR.TRUSTEE_MINOR.SDK_PATCH so that the
# supported Trustee version is self-evident from the SDK version number.

set -euo pipefail

TRUSTEE_TAG="${1:?Usage: $0 <trustee-tag> [sdk-patch]}"
SDK_PATCH="${2:-0}"

VERSION="${TRUSTEE_TAG#v}"
MAJOR="$(echo "$VERSION" | cut -d. -f1)"
MINOR="$(echo "$VERSION" | cut -d. -f2)"
SDK_VERSION="${MAJOR}.${MINOR}.${SDK_PATCH}"

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TRUSTEE_RAW="https://raw.githubusercontent.com/confidential-containers/trustee"

echo "Releasing SDK v${SDK_VERSION} (Trustee ${TRUSTEE_TAG})"

# Fetch proto
mkdir -p "${REPO_ROOT}/proto"
curl -fsSL "${TRUSTEE_RAW}/${TRUSTEE_TAG}/protos/plugin.proto" \
    -o "${REPO_ROOT}/proto/plugin.proto"

# Regenerate stubs using venv if present, otherwise system python
if [ -x "${REPO_ROOT}/venv/bin/python3" ]; then
    PYTHON="${REPO_ROOT}/venv/bin/python3"
else
    PYTHON="python3"
fi

STUB_DIR="${REPO_ROOT}/src/kbs_plugin_sdk/plugin"
mkdir -p "${STUB_DIR}"

"${PYTHON}" -m grpc_tools.protoc \
    -I"${REPO_ROOT}/proto" \
    --python_out="${STUB_DIR}" \
    --grpc_python_out="${STUB_DIR}" \
    "${REPO_ROOT}/proto/plugin.proto"

sed -i.bak \
    's/^import plugin_pb2 as plugin__pb2/from . import plugin_pb2 as plugin__pb2/' \
    "${STUB_DIR}/plugin_pb2_grpc.py"
rm -f "${STUB_DIR}/plugin_pb2_grpc.py.bak"

# Update version files
echo "${TRUSTEE_TAG}" > "${REPO_ROOT}/TRUSTEE_VERSION"
sed -i.bak "s/^version = .*/version = \"${SDK_VERSION}\"/" \
    "${REPO_ROOT}/pyproject.toml"
rm -f "${REPO_ROOT}/pyproject.toml.bak"

# Commit and tag
cd "${REPO_ROOT}"
git add \
    proto/plugin.proto \
    src/kbs_plugin_sdk/plugin/plugin_pb2.py \
    src/kbs_plugin_sdk/plugin/plugin_pb2_grpc.py \
    TRUSTEE_VERSION \
    pyproject.toml

git commit -s -m "chore: release v${SDK_VERSION} (trustee ${TRUSTEE_TAG})"

if git tag -s -m "v${SDK_VERSION}" "v${SDK_VERSION}" 2>/dev/null; then
    echo "Created signed tag v${SDK_VERSION}"
else
    git tag -a -m "v${SDK_VERSION}" "v${SDK_VERSION}"
    echo "Created annotated tag v${SDK_VERSION}"
fi

echo ""
echo "Done. To publish:"
echo "  git push origin main v${SDK_VERSION}"
echo "  python3 -m build && twine upload dist/*"
