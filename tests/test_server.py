import json
import unittest
from datetime import date, datetime, timezone

from estreat_ndpa_mcp import server


class TestEstreatNdpaMcp(unittest.TestCase):
    def test_initialize_and_list_tools(self):
        init = server.handle_rpc_message({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init["result"]["serverInfo"]["name"], "estreat-ndpa-mcp")
        listed = server.handle_rpc_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        names = [t["name"] for t in listed["result"]["tools"]]
        self.assertEqual(len(names), 5)
        self.assertIn("calculate_ndpa_breach_deadline", names)

    def test_breach_deadline_wat(self):
        now = datetime(2026, 12, 7, 8, 30, tzinfo=timezone.utc)
        res = server.tool_calculate_breach_deadline("2026-12-06", "09:30", now_utc=now)
        self.assertEqual(res["deadlineWat"], "Wed, 09 Dec 2026 at 09:30 WAT")
        self.assertEqual(res["hoursRemaining"], 48.0)

    def test_tools_call_rpc(self):
        resp = server.handle_rpc_message({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "get_gaid_schedule2_checklist", "arguments": {"domain": "dpco"}},
        })
        self.assertFalse(resp["result"]["isError"])
        self.assertEqual(resp["result"]["structuredContent"]["count"], 1)

    def test_car_deadline_articles(self):
        pre = server.tool_check_car_deadline("2019-03-10", "UHL", as_of=date(2026, 12, 6))
        self.assertEqual(pre["nextCarDeadline"], "2027-03-31")
        ohl = server.tool_check_car_deadline("2019-03-10", "OHL", as_of=date(2026, 12, 6))
        self.assertFalse(ohl["requiresCarFiling"])

    def test_no_em_or_en_dashes(self):
        payload = json.dumps(server.SCHEDULE2) + json.dumps(server.REFERENCE) + json.dumps(server.TOOLS)
        self.assertNotIn("\u2014", payload)
        self.assertNotIn("\u2013", payload)


if __name__ == "__main__":
    unittest.main()
