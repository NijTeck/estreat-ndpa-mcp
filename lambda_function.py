"""AWS Lambda entrypoint for Estreat NDPA 2023 and GAID 2025 Reference MCP Server."""

from estreat_ndpa_mcp.server import lambda_handler

__all__ = ["lambda_handler"]
