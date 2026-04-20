from abc import ABC, abstractmethod

from kbs_plugin_sdk.plugin.plugin_pb2 import (
    NeedsEncryptionRequest,
    PluginRequest,
    PluginResponse,
    ValidateAuthRequest,
)


class PluginHandler(ABC):
    @abstractmethod
    async def handle(self, request: PluginRequest) -> PluginResponse:
        """Process the request and return a response."""

    async def validate_auth(self, request: ValidateAuthRequest) -> bool:
        """Return True if this request requires admin authentication."""
        return False

    async def needs_encryption(self, request: NeedsEncryptionRequest) -> bool:
        """Return True if the Handle response must be JWE-encrypted."""
        return True
