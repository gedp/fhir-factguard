from mcp.server import Server
from mcp.server.models import InitializationOptions
import json

app = Server("test")
opts = app.create_initialization_options()
print(opts)
