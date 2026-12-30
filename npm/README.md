# estreat-ndpa-mcp (npm launcher)

Zero-dependency stdio MCP launcher for **[Estreat Solutions Limited](https://estreat.ng/)**'s read-only **Nigeria Data Protection Act (NDPA) 2023** and **GAID 2025** reference server (`https://mcp.estreat.ng/mcp`).

## Usage

```json
{
  "mcpServers": {
    "estreat-ndpa": {
      "command": "npx",
      "args": ["-y", "estreat-ndpa-mcp"]
    }
  }
}
```

Or run the Python package directly from [PyPI](https://pypi.org/project/estreat-ndpa-mcp/): `uvx estreat-ndpa-mcp`.

## Included Read-Only Tools

- `get_ndpa_gaid_overview`
- `calculate_ndpa_breach_deadline`
- `get_gaid_schedule2_checklist`
- `check_car_filing_deadline`
- `lookup_ndpa_rights_and_lawful_bases`

## Regulatory Notice

Estreat Solutions Limited (Lagos, Nigeria) is a software company, not a licensed Data Protection Compliance Organisation (DPCO) or law firm.
