# Estreat NDPA 2023 and GAID 2025 Reference MCP Server

[![Glama MCP Server](https://glama.ai/mcp/servers/NijTeck/estreat-ndpa-mcp/badges/score.svg)](https://glama.ai/mcp/servers/NijTeck/estreat-ndpa-mcp)
[![Glama Remote Connector](https://glama.ai/mcp/connectors/ng.estreat/ndpa-reference/badges/score.svg)](https://glama.ai/mcp/connectors/ng.estreat/ndpa-reference)

A zero-dependency, read-only **Model Context Protocol (MCP)** server built by **[Estreat Solutions Limited](https://estreat.ng/)** (Lagos, Nigeria) that equips AI assistants (Claude, Cursor, VS Code Copilot, Windsurf, Cline, and ChatGPT MCP clients) with structured statutory references for the **Nigeria Data Protection Act (NDPA) 2023** and the **NDPC General Application and Implementation Directive (GAID) 2025**.

Listed in the **[Official MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers?search=estreat)** (`ng.estreat/ndpa-reference`), **[Anthropic Claude Connectors Directory](https://claude.ai/directory/connectors/estreat-ndpa-reference)**, **[Glama](https://glama.ai/mcp/connectors/ng.estreat/ndpa-reference)**, and **[PyPI](https://pypi.org/project/estreat-ndpa-mcp/)**.

## MCP Tools

| Tool | Read-Only | Purpose |
| --- | --- | --- |
| `get_ndpa_gaid_overview` | Yes | Returns NDPA 2023 and GAID 2025 overview, DCPMI tiers, key deadlines, and licensed DPCO boundaries |
| `calculate_ndpa_breach_deadline` | Yes | Computes the exact 72-hour NDPA Section 40 breach notification deadline in West Africa Time (WAT, UTC+1) |
| `get_gaid_schedule2_checklist` | Yes | Returns structured GAID 2025 Schedule 2 Compliance Audit Return (CAR) preparation domains and evidence expectations |
| `check_car_filing_deadline` | Yes | Evaluates GAID 2025 Articles 10(7), 10(8), and 10(9) CAR filing deadlines and DPCO handoff dates |
| `lookup_ndpa_rights_and_lawful_bases` | Yes | Looks up NDPA 2023 Section 25 lawful bases and Part IV (Sections 34 to 38) data subject rights |

## Remote Streamable HTTP Endpoint (Zero Install)

Connect any MCP client directly to the hosted read-only endpoint in AWS Africa (`af-south-1`):

```text
https://mcp.estreat.ng/mcp
```

## Quick Start (Local stdio)

```bash
pip install estreat-ndpa-mcp
estreat-ndpa-mcp --demo
```

Or run directly with `uvx`:

```bash
uvx estreat-ndpa-mcp --demo
```

Run in `stdio` mode (default for Claude Desktop, Cursor, VS Code, Cline):

```bash
estreat-ndpa-mcp
```

Run in Streamable HTTP mode locally:

```bash
estreat-ndpa-mcp --http --host 127.0.0.1 --port 8765
```

See [`llms-install.md`](./llms-install.md) for client JSON snippets and hardened non-root Docker instructions.

## Free Nigerian Compliance Tools from Estreat

- [Estreat Platform](https://estreat.ng/) (NDPA 2023 and GAID 2025 compliance workspace)
- [5-Question NDPA Readiness Check](https://estreat.ng/readiness/)
- [72-Hour NDPA Breach Notification Calculator](https://estreat.ng/tools/breach-clock/)
- [2027 NDPC Compliance Audit Return Checklist](https://estreat.ng/guides/ndpc-car-checklist-2027/)
- [Estreat for Licensed DPCOs](https://estreat.ng/dpco/)

## Official Estreat Channels

- Website: [estreat.ng](https://estreat.ng/)
- YouTube: [youtube.com/@EstreatNG](https://www.youtube.com/@EstreatNG)
- LinkedIn: [linkedin.com/company/estreat](https://www.linkedin.com/company/estreat/)
- X: [x.com/estreatng](https://x.com/estreatng)
- Substack: [estreatng.substack.com](https://estreatng.substack.com/)
- DEV Community: [dev.to/estreat](https://dev.to/estreat)
- Hugging Face Dataset: [estreatng/nigeria-ndpa-2023-gaid-2025](https://huggingface.co/datasets/estreatng/nigeria-ndpa-2023-gaid-2025)
- Crunchbase: [crunchbase.com/organization/estreat](https://www.crunchbase.com/organization/estreat)
- Crozdesk: [crozdesk.com/software/estreat](https://crozdesk.com/software/estreat)
- SaaSHub: [saashub.com/estreat](https://www.saashub.com/estreat)
- Claude Connectors Directory: [claude.ai/directory/connectors/estreat-ndpa-reference](https://claude.ai/directory/connectors/estreat-ndpa-reference)
- Glama Connector: [glama.ai/mcp/connectors/ng.estreat/ndpa-reference](https://glama.ai/mcp/connectors/ng.estreat/ndpa-reference)
- Glama Server: [glama.ai/mcp/servers/NijTeck/estreat-ndpa-mcp](https://glama.ai/mcp/servers/NijTeck/estreat-ndpa-mcp)
- PyPI: [pypi.org/project/estreat-ndpa-mcp](https://pypi.org/project/estreat-ndpa-mcp/)

## Security, Privacy, Support, and Regulatory Notice

- **Zero external dependencies:** Python 3.10+ standard library only; no outbound network calls; no secrets required.
- **Read-only tools:** All tools declare `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`, and `openWorldHint: false`.
- **Privacy Policy:** [https://estreat.ng/legal/privacy/](https://estreat.ng/legal/privacy/) (zero personal data collected or stored by this server).
- **Support Contact:** [https://estreat.ng/contact/](https://estreat.ng/contact/) | Email: `hello@estreat.ng` | Phone: `+1 (469) 546-5585`.
- **Regulatory boundary:** Estreat Solutions Limited is a software company in Lagos, Nigeria, not a licensed Data Protection Compliance Organisation (DPCO) or law firm. Confirm filing eligibility and statutory notices with a licensed DPCO.

## License

MIT License. Copyright (c) 2026 Estreat Solutions Limited.
