"""Echo plugin — reference implementation for kbs-plugin-sdk.

Mirrors the Rust external_plugin_test_server used in trustee's own e2e suite.
Configure entirely via environment variables:

  PLUGIN_LISTEN_ADDR   gRPC bind address          (default: 127.0.0.1:50051)
  PLUGIN_TLS_CERT      Path to TLS certificate     (enables TLS when both set)
  PLUGIN_TLS_KEY       Path to TLS private key
  PLUGIN_STORE_DATA    "true" → POST stores, GET retrieves; else both echo
  PLUGIN_ENCRYPT_GET   "true" → GET responses require JWE encryption

POST always requires admin auth; GET never does.
"""

import asyncio
import logging
import os
from threading import Lock

from kbs_plugin_sdk import PluginHandler, PluginServer, TlsConfig
from kbs_plugin_sdk.plugin.plugin_pb2 import (
    NeedsEncryptionRequest,
    PluginRequest,
    PluginResponse,
    ValidateAuthRequest,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

_LISTEN_ADDR = os.environ.get("PLUGIN_LISTEN_ADDR", "127.0.0.1:50051")
_TLS_CERT = os.environ.get("PLUGIN_TLS_CERT")
_TLS_KEY = os.environ.get("PLUGIN_TLS_KEY")
_STORE_DATA = os.environ.get("PLUGIN_STORE_DATA", "false").lower() == "true"
_ENCRYPT_GET = os.environ.get("PLUGIN_ENCRYPT_GET", "false").lower() == "true"


class EchoPlugin(PluginHandler):
    def __init__(self, store_data: bool, encrypt_get: bool) -> None:
        self._store_data = store_data
        self._encrypt_get = encrypt_get
        self._store: dict[str, bytes] = {}
        self._lock = Lock()

    async def handle(self, request: PluginRequest) -> PluginResponse:
        key = "/".join(request.path)
        method = request.method

        if method == "POST":
            if self._store_data:
                with self._lock:
                    self._store[key] = bytes(request.body)
                logger.info("stored %d bytes at %s", len(request.body), key)
                return PluginResponse(body=b"", status_code=200, content_type="")
            body = self._echo(method, request)
            logger.info("echo POST %s", key)
            return PluginResponse(body=body, status_code=200, content_type="text/plain")

        if method == "GET":
            with self._lock:
                stored = self._store.get(key)
            if stored is not None:
                logger.info("returning %d bytes from %s", len(stored), key)
                return PluginResponse(
                    body=stored, status_code=200, content_type="application/octet-stream"
                )
            body = self._echo(method, request)
            logger.info("echo GET %s", key)
            return PluginResponse(body=body, status_code=200, content_type="text/plain")

        return PluginResponse(
            body=f"method not supported: {method}".encode(),
            status_code=400,
            content_type="text/plain",
        )

    async def validate_auth(self, request: ValidateAuthRequest) -> bool:
        requires = request.method == "POST"
        logger.info("validate_auth method=%s requires_admin_auth=%s", request.method, requires)
        return requires

    async def needs_encryption(self, request: NeedsEncryptionRequest) -> bool:
        encrypt = self._encrypt_get and request.method == "GET"
        logger.info("needs_encryption method=%s encrypt=%s", request.method, encrypt)
        return encrypt

    @staticmethod
    def _echo(method: str, request: PluginRequest) -> bytes:
        return (
            f"Echo: method={method}, path={list(request.path)}, "
            f"query={dict(request.query)}, body_len={len(request.body)}"
        ).encode()


async def main() -> None:
    tls: TlsConfig | None = None
    if _TLS_CERT and _TLS_KEY:
        tls = TlsConfig.server_tls(_TLS_CERT, _TLS_KEY)
        logger.info("TLS enabled cert=%s", _TLS_CERT)

    server = PluginServer(EchoPlugin(_STORE_DATA, _ENCRYPT_GET)).with_address(_LISTEN_ADDR)
    if tls:
        server = server.with_tls(tls)

    logger.info(
        "echo plugin starting addr=%s store_data=%s encrypt_get=%s",
        _LISTEN_ADDR, _STORE_DATA, _ENCRYPT_GET,
    )
    await server.serve()


if __name__ == "__main__":
    asyncio.run(main())
