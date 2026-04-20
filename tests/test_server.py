import asyncio
import logging
import signal
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from kbs_plugin_sdk.handler import PluginHandler
from kbs_plugin_sdk.plugin.plugin_pb2 import PluginRequest, PluginResponse
from kbs_plugin_sdk.server import PluginServer
from kbs_plugin_sdk.tls import TlsConfig


class _StubHandler(PluginHandler):
    async def handle(self, request: PluginRequest) -> PluginResponse:
        return PluginResponse(body=b"stub", status_code=200)


def test_default_address():
    server = PluginServer(_StubHandler())
    assert server._address == "127.0.0.1:50051"


def test_with_address_returns_self():
    server = PluginServer(_StubHandler())
    result = server.with_address("0.0.0.0:9000")
    assert result is server
    assert server._address == "0.0.0.0:9000"


def test_with_tls_returns_self():
    server = PluginServer(_StubHandler())
    cfg = TlsConfig.server_tls("cert.pem", "key.pem")
    result = server.with_tls(cfg)
    assert result is server
    assert server._tls_config is cfg


def test_without_health_returns_self():
    server = PluginServer(_StubHandler())
    result = server.without_health()
    assert result is server
    assert server._health_enabled is False


def test_health_enabled_by_default():
    server = PluginServer(_StubHandler())
    assert server._health_enabled is True


def test_tls_none_by_default():
    server = PluginServer(_StubHandler())
    assert server._tls_config is None


def _make_mock_grpc_server():
    mock_server = MagicMock()
    mock_server.start = AsyncMock()
    mock_server.stop = AsyncMock()
    mock_server.wait_for_termination = AsyncMock()
    return mock_server


def test_serve_insecure_emits_warning(caplog):
    mock_server = _make_mock_grpc_server()

    with patch("grpc.aio.server", return_value=mock_server), \
         patch("kbs_plugin_sdk.server.reflection.enable_server_reflection"), \
         patch("kbs_plugin_sdk.server.health_module.HealthServicer"), \
         caplog.at_level(logging.WARNING, logger="kbs_plugin_sdk.server"):
        asyncio.run(PluginServer(_StubHandler()).serve())

    assert any("insecure" in r.message.lower() or "without tls" in r.message.lower()
               for r in caplog.records)


def test_serve_second_signal_does_not_call_stop_twice():
    mock_server = _make_mock_grpc_server()
    signal_handlers = {}

    def fake_add_signal_handler(sig, cb):
        signal_handlers[sig] = cb

    mock_loop = MagicMock()
    mock_loop.add_signal_handler = fake_add_signal_handler

    async def run():
        with patch("grpc.aio.server", return_value=mock_server), \
             patch("kbs_plugin_sdk.server.reflection.enable_server_reflection"), \
             patch("kbs_plugin_sdk.server.health_module.HealthServicer"), \
             patch("asyncio.get_running_loop", return_value=mock_loop):
            serve_task = asyncio.create_task(PluginServer(_StubHandler()).serve())
            await asyncio.sleep(0)
            # Fire SIGTERM twice
            signal_handlers[signal.SIGTERM]()
            signal_handlers[signal.SIGTERM]()
            await asyncio.sleep(0)
            serve_task.cancel()
            try:
                await serve_task
            except (asyncio.CancelledError, Exception):
                pass

    asyncio.run(run())
    assert mock_server.stop.call_count <= 1
