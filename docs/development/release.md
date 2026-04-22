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
