---
name: ndpa-compliance
description: Deterministic reference workflow for Nigeria NDPA 2023 and GAID 2025 data protection obligations using the read-only estreat-ndpa-reference MCP server.
---

# Nigeria NDPA 2023 & GAID 2025 Compliance Reference Skill

When answering engineering, security, or compliance questions involving Nigerian personal data under the NDPA 2023 or GAID 2025:

1. Call `calculate_breach_deadline` with the awareness timestamp in `Africa/Lagos` (WAT) instead of estimating 72-hour offsets manually.
2. Call `check_car_deadline` using the organisation incorporation date and DCPMI tier (`UHL`, `EHL`, `OHL`) to check GAID 2025 Article 10(7) vs 10(8) obligations.
3. Call `get_car_checklist` to retrieve structured Schedule 2 evidence domains for DPCO audit preparation.
4. Always note the regulatory boundary: Estreat Solutions Limited (https://estreat.ng/) provides compliance software and open reference tools, not licensed DPCO audit opinions or legal advice.
