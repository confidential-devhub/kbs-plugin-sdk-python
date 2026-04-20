# kbs-plugin-sdk

Python SDK for building external
[KBS](https://github.com/confidential-containers/trustee) plugins over gRPC.

KBS supports external plugins that receive HTTP requests forwarded from the Key
Broker Service, process them, and return HTTP responses. This SDK handles the
gRPC plumbing so you only need to implement your plugin logic.

## Requirements

- Python 3.9+
- `curl` (for `make proto`)

## Setup

```bash
make dev
```

This fetches `plugin.proto` from the trustee repository, generates gRPC stubs, and installs the package in editable mode with dev dependencies.

By default the proto is fetched from the `main` branch (the plugin interface is not yet in a release). To pin to a specific ref:

```bash
make proto TRUSTEE_VERSION=v0.18.0
make dev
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
from kbs_plugin_sdk import TlsConfig

# Server-side TLS (recommended for production)
server = PluginServer(handler).with_tls(
    TlsConfig.server_tls("server.crt", "server.key")
)

# Insecure — development only, emits a warning at startup
server = PluginServer(handler).with_address("127.0.0.1:50051")
```

### PluginHandler interface

| Method | Default | Description |
|--------|---------|-------------|
| `handle(request)` | *required* | Process the HTTP request and return a response |
| `validate_auth(request)` | `False` | Return `True` to require KBS admin authentication |
| `needs_encryption(request)` | `True` | Return `True` to JWE-encrypt the response with the TEE public key |

## Makefile targets

| Target | Description |
|--------|-------------|
| `make proto` | Fetch `plugin.proto` from trustee and regenerate gRPC stubs |
| `make dev` | `make proto` + install package in editable mode with dev deps |
| `make install` | `make proto` + install package |
| `make test` | Run tests |
| `make clean` | Remove generated proto and stub files |
| `make venv` | Create a local virtual environment at `venv/` |

## License

Apache-2.0
