# Installing Estreat NDPA 2023 and GAID 2025 Reference MCP Server

Zero external dependencies (Python 3.10+ standard library only). Read-only, offline-safe, no API keys required.

## Install from GitHub

```bash
pip install git+https://github.com/NijTeck/estreat-ndpa-mcp.git
estreat-ndpa-mcp --demo
```

## Claude Desktop / Cursor / VS Code MCP Configuration

```json
{
  "mcpServers": {
    "estreat-ndpa": {
      "command": "estreat-ndpa-mcp",
      "args": []
    }
  }
}
```

## Docker (Non-Root, Read-Only)

```bash
docker build -t estreat-ndpa-mcp https://github.com/NijTeck/estreat-ndpa-mcp.git
docker run --rm -i estreat-ndpa-mcp
```
