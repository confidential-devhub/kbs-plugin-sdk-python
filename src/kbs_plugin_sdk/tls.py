from __future__ import annotations

from dataclasses import dataclass

import grpc


@dataclass(frozen=True)
class TlsConfig:
    """TLS configuration for a KBS plugin gRPC server.

    Use ``server_tls()`` to create instances. The KBS external plugin
    client supports server-side TLS only; mutual TLS is not supported.

    Attributes:
        server_cert: Path to the server certificate file (PEM).
        server_key: Path to the server private key file (PEM).
    """

    server_cert: str
    server_key: str

    @staticmethod
    def server_tls(server_cert: str, server_key: str) -> TlsConfig:
        return TlsConfig(server_cert=server_cert, server_key=server_key)

    def to_server_credentials(self) -> grpc.ServerCredentials:
        with open(self.server_key, "rb") as f:
            private_key = f.read()
        with open(self.server_cert, "rb") as f:
            cert_chain = f.read()
        return grpc.ssl_server_credentials([(private_key, cert_chain)])
