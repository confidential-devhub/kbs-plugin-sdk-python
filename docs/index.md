# kbs-plugin-sdk-python

Python SDK for building external [KBS](https://github.com/confidential-containers/trustee)
plugins over gRPC.

KBS (Key Broker Service) supports external plugins that receive HTTP requests forwarded
from the Key Broker Service, process them, and return HTTP responses. This SDK handles
the gRPC plumbing so you only implement your plugin logic.

## Install

```
pip install kbs-plugin-sdk-python
```

## 30-second example

```python
import asyncio
from kbs_plugin_sdk import PluginHandler, PluginServer, PluginRequest, PluginResponse

class MyPlugin(PluginHandler):
    async def handle(self, request: PluginRequest) -> PluginResponse:
        return PluginResponse(body=b'{"status": "ok"}', status_code=200)

async def main():
    await PluginServer(MyPlugin()).with_address("0.0.0.0:50051").serve()

asyncio.run(main())
```

See [Quick Start](user/quickstart.md) for the next steps, or [Usage](user/usage.md)
for the full API reference.

## Links

- [GitHub repository](https://github.com/confidential-devhub/kbs-plugin-sdk-python)
- [KBS / Trustee project](https://github.com/confidential-containers/trustee)
- [PyPI package](https://pypi.org/project/kbs-plugin-sdk-python/)
