# GitHub Pages Design — kbs-plugin-sdk-python

**Date:** 2026-04-22  
**Status:** Approved

---

## Overview

Set up a MkDocs-based documentation site deployed to GitHub Pages. The site uses
the built-in `readthedocs` theme, splits user-facing content from developer/contributor
content, and is deployed via a single GitHub Actions workflow with SHA-pinned actions.

---

## Site Structure

```
docs/
  index.md              # Landing page: problem statement, 30-sec example, install
  user/
    installation.md     # pip install, Python >=3.9, dependency list
    quickstart.md       # Minimal working plugin in ~10 lines of code
    usage.md            # Full API: PluginHandler, PluginServer, TlsConfig
    example.md          # Echo plugin walkthrough (env vars table, Docker usage)
    versioning.md       # TRUSTEE_MAJOR.TRUSTEE_MINOR.SDK_PATCH scheme
  development/
    setup.md            # make dev / venv workflow
    testing.md          # Unit tests (make test) + e2e harness (make test, make test-tls)
    proto.md            # Proto stub regeneration — maintainers only
    release.md          # release.sh step-by-step walkthrough
```

---

## MkDocs Configuration

**Theme:** `readthedocs` (built-in, no extra theme dependency)

**mkdocs.yml key settings:**
- `site_name`: `kbs-plugin-sdk-python`
- `repo_url`: points to GitHub repository
- `edit_uri`: `edit/main/docs/` — enables "Edit on GitHub" link on every page
- `nav`: two top-level sections: `User Guide` and `Development`
- `theme.name`: `readthedocs`

**Dependencies** (added to `pyproject.toml` optional-dependencies `docs` extra):
- `mkdocs` — core tool

No third-party theme or mkdocstrings needed; API surface is small and documented inline.

---

## Navigation

```yaml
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

---

## GitHub Actions Workflow

**File:** `.github/workflows/docs.yml`

**Triggers:**
- `push` to `main`
- `pull_request` targeting `main`

**Jobs:**

### Job 1: `build`
- Runs on every trigger (PR + main push)
- Steps:
  1. `actions/checkout` (SHA-pinned)
  2. `actions/setup-python` with Python 3.12 (SHA-pinned)
  3. `pip install mkdocs`
  4. `mkdocs build --strict` — fails on warnings, catches broken links
  5. `actions/configure-pages` (SHA-pinned) — conditional on `main` push only
  6. `actions/upload-pages-artifact` (SHA-pinned) — uploads `site/`, conditional on `main` push only

### Job 2: `deploy`
- Runs only when: `github.event_name == 'push' && github.ref == 'refs/heads/main'`
- Needs: `build`
- Steps:
  1. `actions/deploy-pages` (SHA-pinned) — deploys the uploaded artifact
- Permissions: `pages: write`, `id-token: write` (scoped to this job only)

**Environment:** `github-pages` — required for `deploy-pages` action to work with OIDC.

**No third-party deploy actions** (e.g. `peaceiris/actions-gh-pages`) — uses only
official GitHub-owned actions for the deploy path.

---

## SHA Pinning Strategy

All `uses:` references are pinned to a full commit SHA, with the version tag noted
in a comment for human readability:

```yaml
uses: actions/checkout@<full-sha>  # v4.x.x
```

SHAs to resolve at implementation time for:
- `actions/checkout`
- `actions/setup-python`
- `actions/configure-pages`
- `actions/upload-pages-artifact`
- `actions/deploy-pages`

---

## Page Content Guidelines

### `index.md`
- One-sentence description of what KBS plugins are and why this SDK exists
- Minimal working example (inline code block)
- Installation command
- Links to Quick Start and GitHub repo

### `user/installation.md`
- Requirements: Python 3.9+
- Install command: `pip install kbs-plugin-sdk-python`
- Optional: editable install for development

### `user/quickstart.md`
- Minimal `PluginHandler` + `PluginServer` in ~10 lines
- How to run it
- What to expect (gRPC server listening)

### `user/usage.md`
- `PluginHandler` interface table (method, default, description) — mirrors README
- `PluginServer` fluent API
- `TlsConfig` — server-side TLS only, mTLS not supported
- Note on `validate_auth` vs attestation token behavior

### `user/example.md`
- Echo plugin: purpose, env vars table, Docker usage
- Walkthrough of `handle()`, `validate_auth()`, `needs_encryption()` implementation

### `user/versioning.md`
- `TRUSTEE_MAJOR.TRUSTEE_MINOR.SDK_PATCH` format
- Example: `0.10.1` → Trustee `v0.10.x`, second SDK patch
- Compatibility guarantee

### `development/setup.md`
- `make venv` then `make dev`
- What editable install means

### `development/testing.md`
- `make test` — unit tests
- e2e: prerequisites (Docker), `make test` and `make test-tls`
- e2e Makefile targets table

### `development/proto.md`
- Stubs are pre-committed; users do not need to run this
- Maintainers: `make proto TRUSTEE_VERSION=<ref>`
- What `release.sh` does with proto regeneration

### `development/release.md`
- `scripts/release.sh <trustee-tag> [sdk-patch]`
- What the script does step-by-step
- Publishing commands after the script

---

## GitHub Pages Settings

GitHub repository must be configured with:
- **Source:** GitHub Actions (not `gh-pages` branch)
- This is set in Settings → Pages → Build and deployment → Source: GitHub Actions

---

## Out of Scope

- Auto-generated API docs (mkdocstrings) — API surface is small; prose docs suffice
- Search customization — readthedocs theme includes built-in search
- Versioned docs — single version for now; can add later with `mike`
- Dark mode — not available in the readthedocs theme
