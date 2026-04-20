from __future__ import annotations

import asyncio
import logging
import signal

import grpc
from grpc_health.v1 import health as health_module
from grpc_health.v1 import health_pb2
from grpc_health.v1 import health_pb2_grpc
from grpc_reflection.v1alpha import reflection

from kbs_plugin_sdk.handler import PluginHandler
from kbs_plugin_sdk.plugin import plugin_pb2
from kbs_plugin_sdk.plugin.plugin_pb2 import (
    NeedsEncryptionRequest,
    NeedsEncryptionResponse,
    PluginRequest,
    PluginResponse,
    ValidateAuthRequest,
    ValidateAuthResponse,
)
from kbs_plugin_sdk.plugin.plugin_pb2_grpc import (
    KbsPluginServicer,
    add_KbsPluginServicer_to_server,
)
from kbs_plugin_sdk.tls import TlsConfig

logger = logging.getLogger(__name__)

_PLUGIN_SERVICE_NAME = "kbs.plugin.v1.KbsPlugin"


class _PluginHandlerAdapter(KbsPluginServicer):
    def __init__(self, handler: PluginHandler) -> None:
        self._handler = handler

    async def Handle(self, request: PluginRequest, context: grpc.aio.ServicerContext) -> PluginResponse:
        return await self._handler.handle(request)

    async def ValidateAuth(self, request: ValidateAuthRequest, context: grpc.aio.ServicerContext) -> ValidateAuthResponse:
        requires = await self._handler.validate_auth(request)
        return ValidateAuthResponse(requires_admin_auth=requires)

    async def NeedsEncryption(self, request: NeedsEncryptionRequest, context: grpc.aio.ServicerContext) -> NeedsEncryptionResponse:
        requires = await self._handler.needs_encryption(request)
        return NeedsEncryptionResponse(requires_payload_encryption=requires)


class PluginServer:
    """Async gRPC server for KBS plugins with fluent builder API.

    Example::

        server = (
            PluginServer(my_handler)
            .with_address("0.0.0.0:50051")
            .with_tls(TlsConfig.server_tls("server.crt", "server.key"))
        )
        await server.serve()
    """

    def __init__(self, handler: PluginHandler) -> None:
        self._handler = handler
        self._address = "127.0.0.1:50051"
        self._tls_config: TlsConfig | None = None
        self._health_enabled = True

    def with_address(self, address: str) -> PluginServer:
        self._address = address
        return self

    def with_tls(self, tls_config: TlsConfig) -> PluginServer:
        self._tls_config = tls_config
        return self

    def without_health(self) -> PluginServer:
        self._health_enabled = False
        return self

    async def serve(self) -> None:
        server = grpc.aio.server()

        adapter = _PluginHandlerAdapter(self._handler)
        add_KbsPluginServicer_to_server(adapter, server)

        if self._health_enabled:
            health_servicer = health_module.HealthServicer(experimental_non_blocking=True)
            health_pb2_grpc.add_HealthServicer_to_server(health_servicer, server)
            health_servicer.set(_PLUGIN_SERVICE_NAME, health_pb2.HealthCheckResponse.SERVING)

        service_names = [
            plugin_pb2.DESCRIPTOR.services_by_name["KbsPlugin"].full_name,
            reflection.SERVICE_NAME,
        ]
        if self._health_enabled:
            service_names.append(health_pb2.DESCRIPTOR.services_by_name["Health"].full_name)
        reflection.enable_server_reflection(service_names, server)

        if self._tls_config is not None:
            server.add_secure_port(self._address, self._tls_config.to_server_credentials())
        else:
            logger.warning("Starting plugin server WITHOUT TLS on %s — insecure, do not use in production", self._address)
            server.add_insecure_port(self._address)

        await server.start()
        logger.info("Plugin server started on %s", self._address)

        _shutting_down = False

        async def _shutdown() -> None:
            logger.info("Shutting down plugin server (5s grace period)...")
            await server.stop(grace=5.0)

        def _handle_signal() -> None:
            nonlocal _shutting_down
            if not _shutting_down:
                _shutting_down = True
                asyncio.create_task(_shutdown())

        loop = asyncio.get_running_loop()
        for sig in (signal.SIGTERM, signal.SIGINT):
            loop.add_signal_handler(sig, _handle_signal)

        await server.wait_for_termination()
