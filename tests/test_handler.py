import asyncio
import pytest
from kbs_plugin_sdk.handler import PluginHandler
from kbs_plugin_sdk.plugin.plugin_pb2 import (
    NeedsEncryptionRequest,
    PluginRequest,
    PluginResponse,
    ValidateAuthRequest,
)


class _MinimalHandler(PluginHandler):
    async def handle(self, request: PluginRequest) -> PluginResponse:
        return PluginResponse(body=b"ok", status_code=200)


def test_validate_auth_defaults_false():
    handler = _MinimalHandler()
    result = asyncio.run(handler.validate_auth(ValidateAuthRequest()))
    assert result is False


def test_needs_encryption_defaults_true():
    handler = _MinimalHandler()
    result = asyncio.run(handler.needs_encryption(NeedsEncryptionRequest()))
    assert result is True


def test_handle_must_be_implemented():
    with pytest.raises(TypeError):
        PluginHandler()
