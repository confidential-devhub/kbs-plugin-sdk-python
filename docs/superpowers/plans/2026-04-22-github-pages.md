# GitHub Pages Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Set up a MkDocs site with the `readthedocs` theme deployed to GitHub Pages via a SHA-pinned GitHub Actions workflow, with User Guide and Development sections.

**Architecture:** MkDocs reads `docs/` markdown files and `mkdocs.yml` config, builds a static site into `site/`, and the GitHub Actions workflow builds on every PR and deploys on `main` push using official Pages actions. No third-party deploy actions used.

**Tech Stack:** MkDocs (`readthedocs` theme, built-in), GitHub Actions (actions/checkout v4, actions/setup-python v5, actions/configure-pages v5, actions/upload-pages-artifact v3, actions/deploy-pages v4 — all SHA-pinned)

---

## File Map

| Action | Path | Responsibility |
|--------|------|----------------|
| Create | `mkdocs.yml` | MkDocs configuration, nav, theme |
| Modify | `pyproject.toml` | Add `[docs]` optional-dependency extra |
| Create | `docs/index.md` | Landing page |
| Create | `docs/user/installation.md` | Install instructions |
| Create | `docs/user/quickstart.md` | Minimal working plugin |
| Create | `docs/user/usage.md` | Full API reference |
| Create | `docs/user/example.md` | Echo plugin walkthrough |
| Create | `docs/user/versioning.md` | Version scheme |
| Create | `docs/development/setup.md` | Dev environment setup |
| Create | `docs/development/testing.md` | Unit + e2e tests |
| Create | `docs/development/proto.md` | Proto stub regeneration |
| Create | `docs/development/release.md` | Release script walkthrough |
| Create | `.github/workflows/docs.yml` | CI/CD — build on PR, deploy on main |

---

## Task 1: MkDocs config and pyproject.toml

**Files:**
- Create: `mkdocs.yml`
- Modify: `pyproject.toml`

- [ ] **Step 1: Create `mkdocs.yml`**

```yaml
site_name: kbs-plugin-sdk-python
site_description: Python SDK for building KBS external plugins over gRPC
site_url: https://confidential-devhub.github.io/kbs-plugin-sdk-python/
repo_url: https://github.com/confidential-devhub/kbs-plugin-sdk-python
repo_name: confidential-devhub/kbs-plugin-sdk-python
edit_uri: edit/main/docs/

theme:
  name: readthedocs

nav:
  - Home: index.md
  - User Guide:
    - Installation: user/installation.md
    - Quick Start: user/quickstart.md
    - Usage: user/usage.md
    - Example Plugin: user/example.md
    - Versioning: user/versioning.md
  - Development:
    - Setup: development/setup.md
    - Testing: development/testing.md
    - Proto Stubs: development/proto.md
    - Release Process: development/release.md
```

- [ ] **Step 2: Add `docs` extra to `pyproject.toml`**

In `pyproject.toml`, add a new entry inside `[project.optional-dependencies]`:

```toml
docs = [
    "mkdocs>=1.6",
]
```

The full `[project.optional-dependencies]` block becomes:

```toml
[project.optional-dependencies]
dev = [
    "grpcio-tools>=1.78.0",
    "pytest>=8",
]
docs = [
    "mkdocs>=1.6",
]
```

- [ ] **Step 3: Install MkDocs and do a smoke-build**

```bash
pip install mkdocs
mkdocs build --strict
```

Expected: build completes with no errors. MkDocs will warn about missing `docs/` files — that's fine at this stage. If it exits non-zero, check the error output and fix `mkdocs.yml` syntax.

- [ ] **Step 4: Commit**

```bash
git add mkdocs.yml pyproject.toml
git commit -s -m "chore: add mkdocs config and docs extra"
```

---

## Task 2: Create all doc stub files

All 11 content files must exist before MkDocs will build cleanly. Create them all as stubs now so `mkdocs build --strict` passes; we fill in real content in Tasks 3–7.

**Files:** `docs/index.md`, `docs/user/*.md` (5 files), `docs/development/*.md` (4 files)

- [ ] **Step 1: Create directory structure and stub files**

```bash
mkdir -p docs/user docs/development

cat > docs/index.md      <<'EOF'
# kbs-plugin-sdk-python
EOF
cat > docs/user/installation.md <<'EOF'
# Installation
EOF
cat > docs/user/quickstart.md   <<'EOF'
# Quick Start
EOF
cat > docs/user/usage.md        <<'EOF'
# Usage
EOF
cat > docs/user/example.md      <<'EOF'
# Example Plugin
EOF
cat > docs/user/versioning.md   <<'EOF'
# Versioning
EOF
cat > docs/development/setup.md    <<'EOF'
# Setup
EOF
cat > docs/development/testing.md  <<'EOF'
# Testing
EOF
cat > docs/development/proto.md    <<'EOF'
# Proto Stubs
EOF
cat > docs/development/release.md  <<'EOF'
# Release Process
EOF
```

- [ ] **Step 2: Verify build passes**

```bash
mkdocs build --strict
```

Expected: exits 0. If there are nav warnings about missing files, double-check the file names match exactly what's in `mkdocs.yml`.

- [ ] **Step 3: Commit stubs**

```bash
git add docs/
git commit -s -m "docs: add stub pages for all sections"
```

---

## Task 3: Landing page (`docs/index.md`)

**Files:**
- Modify: `docs/index.md`

- [ ] **Step 1: Write landing page content**

Replace `docs/index.md` with:

```markdown
# kbs-plugin-sdk-python

Python SDK for building external [KBS](https://github.com/confidential-containers/trustee)
plugins over gRPC.

KBS (Key Broker Service) supports external plugins that receive HTTP requests forwarded
from the Key Broker Service, process them, and return HTTP responses. This SDK handles
the gRPC plumbing so you only implement your plugin logic.

## Install

```
pip install kbs-plugin-sdk-python
```

## 30-second example

```python
import asyncio
from kbs_plugin_sdk import PluginHandler, PluginServer, PluginRequest, PluginResponse

class MyPlugin(PluginHandler):
    async def handle(self, request: PluginRequest) -> PluginResponse:
        return PluginResponse(body=b'{"status": "ok"}', status_code=200)

async def main():
    await PluginServer(MyPlugin()).with_address("0.0.0.0:50051").serve()

asyncio.run(main())
```

See [Quick Start](user/quickstart.md) for the next steps, or [Usage](user/usage.md)
for the full API reference.

## Links

- [GitHub repository](https://github.com/confidential-devhub/kbs-plugin-sdk-python)
- [KBS / Trustee project](https://github.com/confidential-containers/trustee)
- [PyPI package](https://pypi.org/project/kbs-plugin-sdk-python/)
```

- [ ] **Step 2: Verify build**

```bash
mkdocs build --strict
```

Expected: exits 0, no warnings.

- [ ] **Step 3: Commit**

```bash
git add docs/index.md
git commit -s -m "docs: write landing page"
```

---

## Task 4: User Guide — Installation and Quick Start

**Files:**
- Modify: `docs/user/installation.md`
- Modify: `docs/user/quickstart.md`

- [ ] **Step 1: Write `docs/user/installation.md`**

```markdown
# Installation

## Requirements

- Python 3.9 or later
- pip

## Install from PyPI

```
pip install kbs-plugin-sdk-python
```

## Install from source

```
git clone https://github.com/confidential-devhub/kbs-plugin-sdk-python.git
cd kbs-plugin-sdk-python
pip install .
```

## Dependencies

The package pulls in these runtime dependencies automatically:

| Package | Purpose |
|---------|---------|
| `grpcio` | gRPC transport |
| `grpcio-health-checking` | gRPC health check service |
| `grpcio-reflection` | gRPC server reflection |
| `protobuf` | Protocol Buffers runtime |

The gRPC stubs are pre-generated and committed to the repository — no protobuf
compiler is needed.
```

- [ ] **Step 2: Write `docs/user/quickstart.md`**

```markdown
# Quick Start

Get a plugin running in under five minutes.

## 1. Install the SDK

```
pip install kbs-plugin-sdk-python
```

## 2. Create a plugin

Create `my_plugin.py`:

```python
import asyncio
from kbs_plugin_sdk import PluginHandler, PluginServer, PluginRequest, PluginResponse

class MyPlugin(PluginHandler):
    async def handle(self, request: PluginRequest) -> PluginResponse:
        body = f"path={list(request.path)} method={request.method}".encode()
        return PluginResponse(body=body, status_code=200, content_type="text/plain")

async def main():
    server = PluginServer(MyPlugin()).with_address("0.0.0.0:50051")
    await server.serve()

asyncio.run(main())
```

## 3. Run it

```
python my_plugin.py
```

You will see:

```
WARNING  ... Starting plugin server WITHOUT TLS on 0.0.0.0:50051 — insecure, do not use in production
INFO     ... Plugin server started on 0.0.0.0:50051
```

The TLS warning is expected for local development. See [Usage → TLS](usage.md#tls) to
enable TLS for production.

## What happens next

KBS connects to your plugin over gRPC. When a request comes in for your plugin's
registered path, KBS calls `Handle` on your server and forwards the response back to
the original HTTP client.

See [Usage](usage.md) for the full API reference.
```

- [ ] **Step 3: Verify build**

```bash
mkdocs build --strict
```

Expected: exits 0.

- [ ] **Step 4: Commit**

```bash
git add docs/user/installation.md docs/user/quickstart.md
git commit -s -m "docs: write installation and quickstart pages"
```

---

## Task 5: User Guide — Usage reference

**Files:**
- Modify: `docs/user/usage.md`

- [ ] **Step 1: Write `docs/user/usage.md`**

```markdown
# Usage

## PluginHandler

Implement `PluginHandler` to define your plugin's behavior:

```python
from kbs_plugin_sdk import PluginHandler, PluginRequest, PluginResponse
from kbs_plugin_sdk.plugin.plugin_pb2 import ValidateAuthRequest, NeedsEncryptionRequest

class MyPlugin(PluginHandler):
    async def handle(self, request: PluginRequest) -> PluginResponse:
        return PluginResponse(body=b"ok", status_code=200)

    async def validate_auth(self, request: ValidateAuthRequest) -> bool:
        return request.method == "POST"

    async def needs_encryption(self, request: NeedsEncryptionRequest) -> bool:
        return True
```

| Method | Default | Description |
|--------|---------|-------------|
| `handle(request)` | *required* | Process the request and return a response |
| `validate_auth(request)` | `False` | Return `True` to require KBS admin authentication |
| `needs_encryption(request)` | `True` | Return `True` to JWE-encrypt the response with the TEE public key |

### PluginRequest fields

| Field | Type | Description |
|-------|------|-------------|
| `method` | `str` | HTTP method (`GET`, `POST`, etc.) |
| `path` | sequence of `str` | URL path segments |
| `query` | mapping of `str → str` | URL query parameters |
| `body` | `bytes` | Request body |

### PluginResponse fields

| Field | Type | Description |
|-------|------|-------------|
| `body` | `bytes` | Response body |
| `status_code` | `int` | HTTP status code |
| `content_type` | `str` | Content-Type header (optional, default `""`) |

### Authentication note

`validate_auth` controls whether KBS admin credentials are required. GET requests on
the external plugin path **always** require a valid client attestation token from the
caller, regardless of what `validate_auth` returns. In development with
`InsecureAllowAll` admin mode, POST requests work without credentials; GET requests
still require real TEE attestation.

---

## PluginServer

`PluginServer` uses a fluent builder API:

```python
from kbs_plugin_sdk import PluginServer, TlsConfig

server = (
    PluginServer(my_handler)
    .with_address("0.0.0.0:50051")
    .with_tls(TlsConfig.server_tls("server.crt", "server.key"))
)
await server.serve()
```

| Method | Description |
|--------|-------------|
| `with_address(address)` | Bind address, default `127.0.0.1:50051` |
| `with_tls(tls_config)` | Enable server-side TLS |
| `without_health()` | Disable the gRPC health service |
| `serve()` | Start the server (async, blocks until SIGTERM/SIGINT) |

The server automatically registers gRPC reflection and health checking. It handles
`SIGTERM` and `SIGINT` with a 5-second grace period.

---

## TLS

KBS supports server-side TLS and insecure (plaintext) connections. Mutual TLS is
**not** supported by KBS.

```python
from kbs_plugin_sdk import TlsConfig

tls = TlsConfig.server_tls("server.crt", "server.key")
server = PluginServer(handler).with_address("0.0.0.0:50051").with_tls(tls)
await server.serve()
```

Starting without TLS emits a warning at startup and should only be used for local
development.

### TlsConfig

| Method | Description |
|--------|-------------|
| `TlsConfig.server_tls(cert, key)` | Create config from PEM cert and key file paths |
```

- [ ] **Step 2: Verify build**

```bash
mkdocs build --strict
```

Expected: exits 0.

- [ ] **Step 3: Commit**

```bash
git add docs/user/usage.md
git commit -s -m "docs: write usage API reference page"
```

---

## Task 6: User Guide — Example plugin and Versioning

**Files:**
- Modify: `docs/user/example.md`
- Modify: `docs/user/versioning.md`

- [ ] **Step 1: Write `docs/user/example.md`**

```markdown
# Example Plugin

`examples/echo_plugin/main.py` is a reference implementation that mirrors the Rust
test server used in the trustee project's own e2e suite.

## What it does

- **POST**: stores or echoes the request body, depending on `PLUGIN_STORE_DATA`
- **GET**: retrieves stored data or echoes the request, depending on `PLUGIN_STORE_DATA`
- Other methods: returns HTTP 400

## Configuration

Configure entirely via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `PLUGIN_LISTEN_ADDR` | `127.0.0.1:50051` | gRPC bind address |
| `PLUGIN_TLS_CERT` | unset | Path to TLS certificate (enables TLS when both cert and key are set) |
| `PLUGIN_TLS_KEY` | unset | Path to TLS private key |
| `PLUGIN_STORE_DATA` | `false` | `true` → POST stores body, GET retrieves it; otherwise both echo |
| `PLUGIN_ENCRYPT_GET` | `false` | `true` → GET responses require JWE encryption |

POST always requires admin auth; GET never does.

## Run with Docker

A `Dockerfile.echo-plugin` is provided in `e2e/`:

```
docker build -f e2e/Dockerfile.echo-plugin -t echo-plugin .
docker run --rm -p 50051:50051 echo-plugin
```

## Implementation walkthrough

The echo plugin implements all three `PluginHandler` methods.

### `handle`

Routes by method. In store mode, POST writes to an in-memory dict and GET reads from
it. Outside store mode, both methods return an echo string with the method, path, query
params, and body length.

```python
async def handle(self, request: PluginRequest) -> PluginResponse:
    key = "/".join(request.path)
    if request.method == "POST":
        if self._store_data:
            with self._lock:
                self._store[key] = bytes(request.body)
            return PluginResponse(body=b"", status_code=200, content_type="")
        body = self._echo(request.method, request)
        return PluginResponse(body=body, status_code=200, content_type="text/plain")
    if request.method == "GET":
        with self._lock:
            stored = self._store.get(key)
        if stored is not None:
            return PluginResponse(body=stored, status_code=200,
                                  content_type="application/octet-stream")
        body = self._echo(request.method, request)
        return PluginResponse(body=body, status_code=200, content_type="text/plain")
    return PluginResponse(
        body=f"method not supported: {request.method}".encode(),
        status_code=400, content_type="text/plain",
    )
```

### `validate_auth`

Returns `True` only for POST — POST requires admin credentials, GET does not.

```python
async def validate_auth(self, request: ValidateAuthRequest) -> bool:
    return request.method == "POST"
```

### `needs_encryption`

Returns `True` for GET when `PLUGIN_ENCRYPT_GET=true`.

```python
async def needs_encryption(self, request: NeedsEncryptionRequest) -> bool:
    return self._encrypt_get and request.method == "GET"
```
```

- [ ] **Step 2: Write `docs/user/versioning.md`**

```markdown
# Versioning

## Scheme

SDK versions follow `TRUSTEE_MAJOR.TRUSTEE_MINOR.SDK_PATCH`.

For example, SDK `0.10.1` means:

- Compatible with Trustee `v0.10.x`
- Second SDK patch release for that Trustee minor version

The supported Trustee version is recorded in `TRUSTEE_VERSION` at the repository root.

## Compatibility guarantee

A given SDK version is compatible with any Trustee `v0.10.x` patch release. It is
**not** guaranteed to work with `v0.11.x` or later until a new SDK minor is released.

## Checking your version

```
cat TRUSTEE_VERSION
```

## Upgrading

When Trustee releases a new minor version, a new SDK minor is released alongside it.
Update your dependency to the new minor:

```
pip install "kbs-plugin-sdk-python~=0.11.0"
```
```

- [ ] **Step 3: Verify build**

```bash
mkdocs build --strict
```

Expected: exits 0.

- [ ] **Step 4: Commit**

```bash
git add docs/user/example.md docs/user/versioning.md
git commit -s -m "docs: write example plugin and versioning pages"
```

---

## Task 7: Development Guide

**Files:**
- Modify: `docs/development/setup.md`
- Modify: `docs/development/testing.md`
- Modify: `docs/development/proto.md`
- Modify: `docs/development/release.md`

- [ ] **Step 1: Write `docs/development/setup.md`**

```markdown
# Development Setup

## Prerequisites

- Python 3.9+
- `make`

## Quick start

```
# Create a virtual environment (optional but recommended)
make venv

# Install the package in editable mode with dev dependencies
make dev
```

`make dev` runs `pip install -e ".[dev]"`. Editable mode means changes to
`src/kbs_plugin_sdk/` take effect immediately without reinstalling.

## Dev dependencies

| Package | Purpose |
|---------|---------|
| `grpcio-tools` | Protobuf compiler (for maintainers regenerating stubs) |
| `pytest` | Test runner |
```

- [ ] **Step 2: Write `docs/development/testing.md`**

```markdown
# Testing

## Unit tests

```
make test
```

This runs `pytest tests/ -v`. Unit tests cover the SDK behavior without requiring
Docker or a running KBS instance.

## End-to-end tests

The `e2e/` directory contains a self-contained test harness.

**Prerequisites:** Docker with Compose support.

```
cd e2e
make test       # insecure: KBS + echo-plugin, 5 tests
make test-tls   # TLS: KBS verifies echo-plugin cert, same 5 tests
```

`make test` builds KBS from source on first run (several minutes). Subsequent runs
reuse the cached image.

`make test-tls` additionally generates a CA + leaf certificate pair and configures
KBS to connect to the plugin over TLS.

## e2e Makefile targets

| Target | Description |
|--------|-------------|
| `make build` | Build KBS and echo-plugin images |
| `make certs` | Generate TLS cert chain for the echo plugin |
| `make up` | Start services in the background (insecure) |
| `make up-tls` | Start services in the background (TLS) |
| `make test` | `up` + run tests + `down` |
| `make test-tls` | `certs` + `up-tls` + run tests + `down` |
| `make down` | Stop and remove containers |
| `make logs` | Follow container logs |
```

- [ ] **Step 3: Write `docs/development/proto.md`**

```markdown
# Proto Stubs

## Pre-generated stubs

The gRPC stubs (`src/kbs_plugin_sdk/plugin/plugin_pb2.py` and
`plugin_pb2_grpc.py`) are pre-generated and committed to the repository.
**Users and contributors do not need to run any proto compilation step.**

## Regenerating (maintainers only)

To regenerate stubs from a specific Trustee ref:

```
make proto TRUSTEE_VERSION=<tag-or-commit>
```

This fetches `plugin.proto` from the trustee repository at the given ref and
regenerates the Python stubs using `grpcio-tools`. `TRUSTEE_VERSION` defaults to
the contents of the `TRUSTEE_VERSION` file at the repository root.

Stub regeneration is also handled automatically by `scripts/release.sh`. See
[Release Process](release.md) for details.
```

- [ ] **Step 4: Write `docs/development/release.md`**

```markdown
# Release Process

## Script

```
scripts/release.sh <trustee-tag> [sdk-patch]
```

| Argument | Example | Description |
|----------|---------|-------------|
| `trustee-tag` | `v0.10.0` | The Trustee release tag to target |
| `sdk-patch` | `0` | SDK patch number for this Trustee minor (default: `0`) |

**Examples:**

```
scripts/release.sh v0.10.0 0   # produces SDK v0.10.0
scripts/release.sh v0.10.0 1   # produces SDK v0.10.1 (second patch)
```

## What the script does

1. Computes SDK version from the Trustee tag: `v0.10.0` → `0.10.0`
2. Fetches `plugin.proto` from the trustee repository at the given tag
3. Regenerates gRPC stubs with `grpcio-tools`
4. Updates `TRUSTEE_VERSION` and the `version` field in `pyproject.toml`
5. Creates a signed git commit and an annotated (or signed, if GPG is available) tag

## Publishing

After the script succeeds:

```
git push origin main v<version>
python3 -m build
twine upload dist/*
```

`python3 -m build` requires the `build` package (`pip install build`).
`twine upload` requires PyPI credentials.
```

- [ ] **Step 5: Verify build**

```bash
mkdocs build --strict
```

Expected: exits 0, no warnings.

- [ ] **Step 6: Commit**

```bash
git add docs/development/
git commit -s -m "docs: write development guide pages"
```

---

## Task 8: GitHub Actions workflow

**Files:**
- Create: `.github/workflows/docs.yml`

- [ ] **Step 1: Create the workflow file**

```bash
mkdir -p .github/workflows
```

Create `.github/workflows/docs.yml`:

```yaml
name: Docs

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@34e114876b0b11c390a56381ad16ebd13914f8d5  # v4
      - uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065  # v5
        with:
          python-version: "3.12"
      - run: pip install mkdocs
      - run: mkdocs build --strict
      - name: Configure Pages
        if: github.event_name == 'push' && github.ref == 'refs/heads/main'
        uses: actions/configure-pages@983d7736d9b0ae728b81ab479565c72886d7745b  # v5
      - name: Upload artifact
        if: github.event_name == 'push' && github.ref == 'refs/heads/main'
        uses: actions/upload-pages-artifact@56afc609e74202658d3ffba0e8f6dda462b719fa  # v3
        with:
          path: site/

  deploy:
    needs: build
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    permissions:
      pages: write
      id-token: write
    steps:
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e  # v4
```

- [ ] **Step 2: Validate YAML syntax**

```bash
python3 -c "import yaml, sys; yaml.safe_load(open('.github/workflows/docs.yml')); print('YAML OK')"
```

Expected output: `YAML OK`

- [ ] **Step 3: Verify MkDocs still builds**

```bash
mkdocs build --strict
```

Expected: exits 0.

- [ ] **Step 4: Commit**

```bash
git add .github/workflows/docs.yml
git commit -s -m "ci: add GitHub Pages build and deploy workflow"
```

---

## Task 9: GitHub Pages repository setup (manual step)

This task requires repository admin access on GitHub and cannot be automated.

- [ ] **Step 1: Enable GitHub Pages in repository settings**

1. Go to `https://github.com/confidential-devhub/kbs-plugin-sdk-python/settings/pages`
2. Under **Build and deployment → Source**, select **GitHub Actions**
3. Save

- [ ] **Step 2: Push to main to trigger first deploy**

```bash
git push origin main
```

- [ ] **Step 3: Verify deployment**

After the workflow completes (~2 minutes), open:
`https://confidential-devhub.github.io/kbs-plugin-sdk-python/`

The site should load with the readthedocs theme, two nav sections (User Guide, Development), and search working.
```
