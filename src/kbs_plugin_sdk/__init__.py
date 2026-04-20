"""KBS Plugin SDK for Python.

Implement PluginHandler, configure PluginServer, and the SDK handles
the gRPC plumbing.
"""

from kbs_plugin_sdk.handler import PluginHandler
from kbs_plugin_sdk.plugin.plugin_pb2 import (
    NeedsEncryptionRequest,
    NeedsEncryptionResponse,
    PluginRequest,
    PluginResponse,
    ValidateAuthRequest,
    ValidateAuthResponse,
)
from kbs_plugin_sdk.server import PluginServer
from kbs_plugin_sdk.tls import TlsConfig

__version__ = "0.1.0"

__all__ = [
    "PluginHandler",
    "PluginServer",
    "TlsConfig",
    "PluginRequest",
    "PluginResponse",
    "ValidateAuthRequest",
    "ValidateAuthResponse",
    "NeedsEncryptionRequest",
    "NeedsEncryptionResponse",
]
