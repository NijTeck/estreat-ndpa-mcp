"""Zero-dependency Model Context Protocol (MCP) server for NDPA 2023 and GAID 2025."""

from __future__ import annotations

import calendar
import json
import pathlib
import sys
from datetime import date, datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

SERVER_NAME = "estreat-ndpa-mcp"
SERVER_TITLE = "Estreat NDPA 2023 and GAID 2025 Reference"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2025-03-26"

MAX_STDIO_MESSAGE_BYTES = 1 * 1024 * 1024
MAX_HTTP_BODY_BYTES = 1 * 1024 * 1024
MAX_RPC_BATCH_ITEMS = 25

WAT = timezone(timedelta(hours=1), name="WAT")
NDPA_ASSENT_DATE = date(2023, 6, 12)
DATA_DIR = pathlib.Path(__file__).resolve().parent / "data"

SCHEDULE2: list[dict[str, Any]] = json.loads((DATA_DIR / "schedule2.json").read_text(encoding="utf-8"))
REFERENCE: dict[str, Any] = json.loads((DATA_DIR / "reference.json").read_text(encoding="utf-8"))

READ_ONLY_ANNOTATIONS = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": False,
}

TOOLS = [
    {
        "name": "get_ndpa_gaid_overview",
        "title": "Get NDPA 2023 and GAID 2025 Overview",
        "description": "Return a concise statutory overview of Nigeria's NDPA 2023, GAID 2025, DCPMI tiers, key deadlines, and Estreat's role alongside licensed DPCOs.",
        "annotations": READ_ONLY_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    },
    {
        "name": "calculate_ndpa_breach_deadline",
        "title": "Calculate 72-Hour NDPA Breach Deadline (WAT)",
        "description": "Calculate the 72-hour NDPC personal data breach notification deadline under NDPA 2023 Section 40 in West Africa Time (WAT, UTC+1).",
        "annotations": READ_ONLY_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "properties": {
                "awareDate": {"type": "string", "description": "Date awareness occurred in WAT (YYYY-MM-DD)."},
                "awareTime": {"type": "string", "description": "24-hour time awareness occurred in WAT (HH:MM)."},
            },
            "required": ["awareDate", "awareTime"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_gaid_schedule2_checklist",
        "title": "Get GAID 2025 Schedule 2 CAR Checklist",
        "description": "Return structured GAID 2025 Schedule 2 Compliance Audit Return (CAR) preparation domains, controls, and evidence expectations. Optionally filter by domain id.",
        "annotations": READ_ONLY_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "properties": {
                "domain": {
                    "type": "string",
                    "description": "Optional domain filter: scope, governance, ropa, processors, transfers, rights, dpia, breach, security, or dpco.",
                }
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "check_car_filing_deadline",
        "title": "Check NDPC CAR Filing Deadline",
        "description": "Determine NDPC Compliance Audit Return (CAR) filing rules under GAID 2025 Articles 10(7), 10(8), and 10(9) from an entity's incorporation date and DCPMI tier (UHL, EHL, OHL).",
        "annotations": READ_ONLY_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "properties": {
                "incorporatedDate": {"type": "string", "description": "Entity incorporation date (YYYY-MM-DD)."},
                "tier": {"type": "string", "enum": ["UHL", "EHL", "OHL"], "description": "NDPC Data Controller/Processor of Major Importance tier."},
            },
            "required": ["incorporatedDate", "tier"],
            "additionalProperties": False,
        },
    },
    {
        "name": "lookup_ndpa_rights_and_lawful_bases",
        "title": "Lookup NDPA Rights and Lawful Bases",
        "description": "Return NDPA 2023 Section 25 lawful bases for processing and Part IV (Sections 34 to 38) data subject rights, optionally filtered by keyword.",
        "annotations": READ_ONLY_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Optional keyword filter (e.g. consent, erasure, portability, contract)."}
            },
            "additionalProperties": False,
        },
    },
]


def _add_months(d: date, months: int) -> date:
    total = (d.year * 12 + (d.month - 1)) + months
    year, month_zero = divmod(total, 12)
    month = month_zero + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(d.day, last_day))


def tool_get_overview() -> dict[str, Any]:
    return {
        "framework": REFERENCE["framework"],
        "regulator": REFERENCE["regulator"],
        "keyDates": REFERENCE["keyDates"],
        "schedule2DomainIds": [d["id"] for d in SCHEDULE2],
        "publisher": REFERENCE["publisher"],
        "resources": REFERENCE["resources"],
    }


def tool_calculate_breach_deadline(aware_date: str, aware_time: str, now_utc: datetime | None = None) -> dict[str, Any]:
    try:
        aware_naive = datetime.strptime(f"{aware_date.strip()} {aware_time.strip()}", "%Y-%m-%d %H:%M")
    except ValueError as exc:
        raise ValueError("Use awareDate as YYYY-MM-DD and awareTime as HH:MM (24-hour WAT).") from exc
    aware_wat = aware_naive.replace(tzinfo=WAT)
    deadline_wat = aware_wat + timedelta(hours=72)
    ref_now = (now_utc or datetime.now(timezone.utc)).astimezone(WAT)
    hours_remaining = round((deadline_wat - ref_now).total_seconds() / 3600.0, 1)
    is_elapsed = deadline_wat <= ref_now
    if is_elapsed:
        urgency = "The 72-hour window has passed: document reasons for delay immediately."
    elif hours_remaining <= 24:
        urgency = "Less than 24 hours left: prioritise NDPC notice preparation."
    else:
        urgency = "Within the 72-hour statutory window."
    return {
        "statutoryBasis": "NDPA 2023 Section 40",
        "awareWat": aware_wat.strftime("%a, %d %b %Y at %H:%M WAT"),
        "deadlineWat": deadline_wat.strftime("%a, %d %b %Y at %H:%M WAT"),
        "hoursRemaining": hours_remaining,
        "isElapsed": is_elapsed,
        "urgency": urgency,
        "recommendedActions": [
            "Record the exact awareness timestamp in WAT.",
            "Contain affected systems and preserve forensic logs.",
            "Assess likelihood and severity of risk to data subjects under NDPA s.40.",
            "Brief your DPO and management immediately.",
            "Submit NDPC notification (or phased updates without undue delay) and retain delivery receipts.",
        ],
        "interactiveTool": "https://estreat.ng/tools/breach-clock/",
    }


def tool_get_schedule2_checklist(domain: str | None = None) -> dict[str, Any]:
    domains = SCHEDULE2
    if domain:
        key = domain.strip().lower()
        domains = [d for d in SCHEDULE2 if d["id"] == key]
        if not domains:
            valid = ", ".join(d["id"] for d in SCHEDULE2)
            raise ValueError(f"Unknown domain '{domain}'. Valid domains: {valid}.")
    return {
        "count": len(domains),
        "domains": domains,
        "disclaimer": REFERENCE["publisher"]["disclaimer"],
        "fullGuide": "https://estreat.ng/guides/ndpc-car-checklist-2027/",
    }


def tool_check_car_deadline(incorporated_date: str, tier: str, as_of: date | None = None) -> dict[str, Any]:
    try:
        inc = date.fromisoformat(incorporated_date.strip())
    except ValueError as exc:
        raise ValueError("Use incorporatedDate in YYYY-MM-DD format.") from exc
    t = tier.strip().upper()
    if t not in ("UHL", "EHL", "OHL"):
        raise ValueError("tier must be one of UHL, EHL, or OHL.")
    today = as_of or date.today()
    if t == "OHL":
        return {
            "tier": "OHL",
            "requiresCarFiling": False,
            "rule": "Ordinary-High Level (OHL) entities renew NDPC registration annually instead of filing a full Compliance Audit Return.",
            "confirmWithLicensedDpco": True,
            "guideUrl": "https://estreat.ng/guides/data-controller-of-major-importance/",
        }
    if inc < NDPA_ASSENT_DATE:
        due = date(today.year if (today.month, today.day) <= (3, 31) else today.year + 1, 3, 31)
        article = "GAID 2025 Article 10(7)"
    else:
        first_due = _add_months(inc, 15)
        if today <= first_due:
            due = first_due
            article = "GAID 2025 Article 10(8) (First CAR within 15 months of establishment)"
        else:
            due = date(today.year if (today.month, today.day) <= (3, 31) else today.year + 1, 3, 31)
            article = "GAID 2025 Article 10(8) -> subsequent annual 31 March cycle"
    return {
        "tier": t,
        "incorporatedDate": inc.isoformat(),
        "requiresCarFiling": True,
        "statutoryArticle": article,
        "nextCarDeadline": due.isoformat(),
        "recommendedDpcoHandoffDate": (due - timedelta(days=42)).isoformat(),
        "latePenalty": REFERENCE["keyDates"]["lateFilingPenalty"],
        "disclaimer": REFERENCE["publisher"]["disclaimer"],
        "guideUrl": "https://estreat.ng/guides/ndpc-car-checklist-2027/",
    }


def tool_lookup_rights_and_bases(query: str | None = None) -> dict[str, Any]:
    bases = REFERENCE["lawfulBasesSection25"]
    rights = REFERENCE["dataSubjectRightsPartIV"]
    if query and query.strip():
        q = query.strip().lower()
        bases = [b for b in bases if q in json.dumps(b).lower()]
        rights = [r for r in rights if q in json.dumps(r).lower()]
    return {
        "query": query or "",
        "lawfulBasesSection25": bases,
        "dataSubjectRightsPartIV": rights,
        "dsarGuide": "https://estreat.ng/guides/dsar-response-nigeria/",
    }


def dispatch_tool(name: str, arguments: dict[str, Any] | None) -> dict[str, Any]:
    args = arguments or {}
    if name == "get_ndpa_gaid_overview":
        return tool_get_overview()
    if name == "calculate_ndpa_breach_deadline":
        return tool_calculate_breach_deadline(str(args.get("awareDate", "")), str(args.get("awareTime", "")))
    if name == "get_gaid_schedule2_checklist":
        return tool_get_schedule2_checklist(args.get("domain"))
    if name == "check_car_filing_deadline":
        return tool_check_car_deadline(str(args.get("incorporatedDate", "")), str(args.get("tier", "")))
    if name == "lookup_ndpa_rights_and_lawful_bases":
        return tool_lookup_rights_and_bases(args.get("query"))
    raise KeyError(f"Unknown tool: {name}")


def handle_rpc_message(msg: Any) -> dict[str, Any] | None:
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or "method" not in msg:
        return {"jsonrpc": "2.0", "id": msg.get("id") if isinstance(msg, dict) else None, "error": {"code": -32600, "message": "Invalid Request"}}
    method = msg["method"]
    req_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "notifications/initialized" or (method.startswith("notifications/") and req_id is None):
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "title": SERVER_TITLE, "version": SERVER_VERSION},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        tool_name = params.get("name", "")
        tool_args = params.get("arguments") or {}
        try:
            payload = dispatch_tool(tool_name, tool_args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload, indent=2)}],
                    "structuredContent": payload,
                    "isError": False,
                },
            }
        except KeyError as exc:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": str(exc)}}
        except ValueError as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": str(exc)}], "isError": True},
            }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def run_stdio() -> None:
    stdin_buf = sys.stdin.buffer
    stdout_buf = sys.stdout.buffer
    while True:
        raw_line = stdin_buf.readline(MAX_STDIO_MESSAGE_BYTES + 1)
        if not raw_line:
            break
        if len(raw_line) > MAX_STDIO_MESSAGE_BYTES:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Frame too large"}}
            stdout_buf.write((json.dumps(err) + "\n").encode("utf-8"))
            stdout_buf.flush()
            continue
        stripped = raw_line.strip()
        if not stripped:
            continue
        use_lsp = False
        payload_bytes = stripped
        if stripped.lower().startswith(b"content-length:"):
            use_lsp = True
            try:
                content_len = int(stripped.split(b":", 1)[1].strip())
            except ValueError:
                continue
            if content_len < 0 or content_len > MAX_STDIO_MESSAGE_BYTES:
                continue
            while True:
                hdr = stdin_buf.readline(4096)
                if not hdr or hdr in (b"\r\n", b"\n"):
                    break
            payload_bytes = stdin_buf.read(content_len)
        try:
            msg = json.loads(payload_bytes.decode("utf-8"))
            if isinstance(msg, list):
                if not msg or len(msg) > MAX_RPC_BATCH_ITEMS:
                    resp: Any = {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid batch size"}}
                else:
                    out = [r for item in msg if (r := handle_rpc_message(item)) is not None]
                    resp = out if out else None
            else:
                resp = handle_rpc_message(msg)
            if resp is not None:
                encoded = json.dumps(resp).encode("utf-8")
                if use_lsp:
                    stdout_buf.write(f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii") + encoded)
                else:
                    stdout_buf.write(encoded + b"\n")
                stdout_buf.flush()
        except Exception:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
            stdout_buf.write((json.dumps(err) + "\n").encode("utf-8"))
            stdout_buf.flush()


def run_http(host: str = "127.0.0.1", port: int = 8765) -> None:
    class Handler(BaseHTTPRequestHandler):
        def _send_json(self, code: int, obj: Any) -> None:
            raw = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, Accept, Mcp-Session-Id")
            self.end_headers()
            self.wfile.write(raw)

        def do_OPTIONS(self) -> None:
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, Accept, Mcp-Session-Id")
            self.end_headers()

        def do_GET(self) -> None:
            self._send_json(200, {"name": SERVER_NAME, "version": SERVER_VERSION, "status": "ok", "website": "https://estreat.ng"})

        def do_POST(self) -> None:
            try:
                length = int(self.headers.get("Content-Length", "0") or "0")
            except ValueError:
                self._send_json(400, {"error": "Invalid Content-Length"})
                return
            if length < 0 or length > MAX_HTTP_BODY_BYTES:
                self._send_json(413, {"error": "Payload too large"})
                return
            raw = self.rfile.read(length).decode("utf-8", errors="replace") if length > 0 else ""
            try:
                msg = json.loads(raw)
            except Exception:
                self._send_json(400, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
                return
            resp = handle_rpc_message(msg)
            if resp is None:
                self.send_response(202)
                self.end_headers()
                return
            self._send_json(200, resp)

        def log_message(self, *_args: Any) -> None:
            return

    HTTPServer((host, port), Handler).serve_forever()


def run_demo() -> int:
    print(f"{SERVER_TITLE} ({SERVER_NAME} v{SERVER_VERSION})")
    print("Tools verified:")
    print("  1. get_ndpa_gaid_overview:", len(tool_get_overview()["schedule2DomainIds"]), "Schedule 2 domains")
    print("  2. calculate_ndpa_breach_deadline:", tool_calculate_breach_deadline("2026-12-06", "09:30")["deadlineWat"])
    print("  3. get_gaid_schedule2_checklist(breach):", tool_get_schedule2_checklist("breach")["count"], "domain")
    print("  4. check_car_filing_deadline(2020-01-01, EHL):", tool_check_car_deadline("2020-01-01", "EHL")["nextCarDeadline"])
    print("  5. lookup_ndpa_rights_and_lawful_bases(erasure):", len(tool_lookup_rights_and_bases("erasure")["dataSubjectRightsPartIV"]), "match")
    print("ALL 5 MCP TOOLS VERIFIED HEALTHY.")
    return 0


CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "POST, GET, DELETE, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Accept, Mcp-Session-Id, MCP-Protocol-Version",
}


def lambda_handler(event: dict[str, Any], _context: Any = None) -> dict[str, Any]:
    """AWS Lambda + API Gateway HTTP API (v2) / REST API (v1) Streamable HTTP MCP handler."""
    method = (
        event.get("httpMethod")
        or event.get("requestContext", {}).get("http", {}).get("method")
        or "GET"
    ).upper()
    path = event.get("rawPath") or event.get("path") or "/"

    base_headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
        **CORS_HEADERS,
    }

    if method == "OPTIONS":
        return {"statusCode": 204, "headers": CORS_HEADERS, "body": ""}

    if method == "DELETE":
        return {"statusCode": 200, "headers": base_headers, "body": json.dumps({"ok": True})}

    if method == "GET":
        return {
            "statusCode": 200,
            "headers": base_headers,
            "body": json.dumps({
                "name": "ng.estreat/ndpa-reference",
                "title": SERVER_TITLE,
                "version": SERVER_VERSION,
                "protocolVersion": PROTOCOL_VERSION,
                "endpoint": "https://mcp.estreat.ng/mcp",
                "website": "https://estreat.ng",
                "tools": [t["name"] for t in TOOLS],
                "status": "ok",
                "path": path,
            }),
        }

    if method != "POST":
        return {"statusCode": 405, "headers": base_headers, "body": json.dumps({"error": "Method not allowed"})}

    raw_body = event.get("body") or ""
    if event.get("isBase64Encoded"):
        import base64
        raw_body = base64.b64decode(raw_body).decode("utf-8", errors="replace")
    if len(raw_body.encode("utf-8")) > MAX_HTTP_BODY_BYTES:
        return {"statusCode": 413, "headers": base_headers, "body": json.dumps({"error": "Payload too large"})}

    try:
        msg = json.loads(raw_body)
    except Exception:
        return {
            "statusCode": 400,
            "headers": base_headers,
            "body": json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}),
        }

    if isinstance(msg, list):
        if not msg or len(msg) > MAX_RPC_BATCH_ITEMS:
            return {
                "statusCode": 400,
                "headers": base_headers,
                "body": json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid batch size"}}),
            }
        out = [r for item in msg if (r := handle_rpc_message(item)) is not None]
        if not out:
            return {"statusCode": 202, "headers": CORS_HEADERS, "body": ""}
        return {"statusCode": 200, "headers": base_headers, "body": json.dumps(out)}

    resp = handle_rpc_message(msg)
    if resp is None:
        return {"statusCode": 202, "headers": CORS_HEADERS, "body": ""}
    return {"statusCode": 200, "headers": base_headers, "body": json.dumps(resp)}
