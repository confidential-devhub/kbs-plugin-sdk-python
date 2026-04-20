# kbs-plugin-sdk-python

Python SDK for building external
[KBS](https://github.com/confidential-containers/trustee) plugins over gRPC.

KBS supports external plugins that receive HTTP requests forwarded from the Key
Broker Service, process them, and return HTTP responses. This SDK handles the
gRPC plumbing so you only need to implement your plugin logic.

## Versioning

SDK versions follow `TRUSTEE_MAJOR.TRUSTEE_MINOR.SDK_PATCH`. For example,
SDK `0.10.1` is compatible with Trustee `v0.10.x` and is the second SDK patch
release for that Trustee minor. The supported Trustee version is recorded in
`TRUSTEE_VERSION` at the repo root.

## Requirements

- Python 3.9+

## Setup

```bash
make dev
```

The gRPC stubs are pre-generated and committed to this repository — no proto
compilation step is needed to use the SDK.

To regenerate stubs from a specific Trustee ref (maintainers only):

```bash
make proto TRUSTEE_VERSION=<tag-or-commit>
```

## Usage

Implement `PluginHandler` and serve it with `PluginServer`:

```python
import asyncio
from kbs_plugin_sdk import PluginHandler, PluginServer, PluginRequest, PluginResponse

class MyPlugin(PluginHandler):
    async def handle(self, request: PluginRequest) -> PluginResponse:
        return PluginResponse(body=b'{"status": "ok"}', status_code=200)

    async def needs_encryption(self, request) -> bool:
        return True  # JWE-encrypt the response with the TEE public key

async def main():
    server = PluginServer(MyPlugin()).with_address("0.0.0.0:50051")
    await server.serve()

asyncio.run(main())
```

### TLS

The KBS external plugin client supports server-side TLS and insecure (plaintext)
connections. Mutual TLS is not supported by KBS.

```python
import asyncio
from kbs_plugin_sdk import TlsConfig

# Server-side TLS (recommended for production)
async def main():
    server = (
        PluginServer(handler)
        .with_address("0.0.0.0:50051")
        .with_tls(TlsConfig.server_tls("server.crt", "server.key"))
    )
    await server.serve()

asyncio.run(main())
```

Starting without TLS emits a warning at startup and should only be used for
local development.

### PluginHandler interface

| Method | Default | Description |
|--------|---------|-------------|
| `handle(request)` | *required* | Process the HTTP request and return a response |
| `validate_auth(request)` | `False` | Return `True` to require KBS admin authentication for this request |
| `needs_encryption(request)` | `True` | Return `True` to JWE-encrypt the response with the TEE public key |

**Note on client authentication:** `validate_auth` controls whether KBS admin
credentials are required (POST/write operations). GET requests on the external
plugin path always require a valid client attestation token from the caller,
regardless of what `validate_auth` returns. In development with
`InsecureAllowAll` admin mode, POST requests work without credentials; GET
requests still require real TEE attestation.

## Example plugin

`examples/echo_plugin/main.py` is a reference implementation that mirrors the
Rust test server used in the trustee project's own e2e suite. It is configured
entirely via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `PLUGIN_LISTEN_ADDR` | `127.0.0.1:50051` | gRPC bind address |
| `PLUGIN_TLS_CERT` / `PLUGIN_TLS_KEY` | unset | Paths to TLS cert and key (enables TLS when both set) |
| `PLUGIN_STORE_DATA` | `false` | `true` → POST stores body, GET retrieves it; otherwise both echo |
| `PLUGIN_ENCRYPT_GET` | `false` | `true` → GET responses require JWE encryption |

POST always requires admin auth; GET never does.

## End-to-end testing

The `e2e/` directory contains a self-contained test harness:

```bash
cd e2e

make test      # insecure: KBS + echo-plugin, 5 tests
make test-tls  # TLS: KBS verifies echo-plugin cert, same 5 tests
```

`make test` builds a KBS image from the trustee source (first run takes several
minutes) and brings up two containers: the echo plugin and KBS with the
builtin attestation service. `make test-tls` additionally generates a CA +
leaf certificate pair and configures KBS to connect to the plugin over TLS.

### e2e Makefile targets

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

## Makefile targets

| Target | Description |
|--------|-------------|
| `make dev` | Install package in editable mode with dev deps |
| `make install` | Install package |
| `make proto` | Fetch `plugin.proto` from trustee and regenerate gRPC stubs (maintainers) |
| `make test` | Run unit tests |
| `make clean` | Remove generated proto and stub files |
| `make venv` | Create a local virtual environment at `venv/` |

## License

Apache-2.0
