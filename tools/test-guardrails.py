#!/usr/bin/env python3
"""Offline table-driven unit tests for laifaxin.py endpoint-scoped guardrails."""
import importlib.util
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAIFAXIN_PY = ROOT / "laifaxin" / "scripts" / "laifaxin.py"

spec = importlib.util.spec_from_file_location("laifaxin_cli", LAIFAXIN_PY)
lfx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lfx)


def _forbid_network(*args, **kwargs):
    raise AssertionError("network call forbidden in offline test")


lfx.transport = _forbid_network


def make_client():
    return lfx.Client(
        {
            "base_url": "https://api.laifaxin.com/api",
            "host": "api.laifaxin.com",
            "token": "tok_test",
            "org_id": "org_test",
        }
    )


class GuardrailsOfflineTests(unittest.TestCase):
    def setUp(self):
        self.client = make_client()
        self.now_ms = int(time.time() * 1000)

    def test_mass_add_rejects_invalid_send_intent(self):
        invalid_cases = [
            ("false + timeStart=0", {"sendAtOnce": False, "timeStart": 0}, "timeStart"),
            ("false + past", {"sendAtOnce": False, "timeStart": self.now_ms - 60_000}, "timeStart"),
            ("false + missing timeStart", {"sendAtOnce": False}, "timeStart"),
            ("false + bool timeStart", {"sendAtOnce": False, "timeStart": True}, "timeStart"),
            ("false + float timeStart", {"sendAtOnce": False, "timeStart": float(self.now_ms + 3_600_000) + 0.5}, "整数毫秒"),
            ("false + nan timeStart", {"sendAtOnce": False, "timeStart": float("nan")}, "timeStart"),
            ("false + str timeStart", {"sendAtOnce": False, "timeStart": "123"}, "timeStart"),
            ("false + beyond 90d", {"sendAtOnce": False, "timeStart": self.now_ms + 100 * 86_400_000}, "timeStart"),
            ("false + huge int", {"sendAtOnce": False, "timeStart": 10**400}, "timeStart"),
            ("str sendAtOnce", {"sendAtOnce": "false", "timeStart": self.now_ms + 3_600_000}, "sendAtOnce"),
            ("missing sendAtOnce", {"timeStart": self.now_ms + 3_600_000}, "sendAtOnce"),
            ("true + bool timeStart", {"sendAtOnce": True, "timeStart": True}, "无效"),
            ("true + null timeStart", {"sendAtOnce": True, "timeStart": None}, "null"),
            ("true + huge int", {"sendAtOnce": True, "timeStart": 10**400}, "非零或无效"),
            ("true + future timeStart", {"sendAtOnce": True, "timeStart": self.now_ms + 3_600_000}, "非零或无效"),
            ("true + nan timeStart", {"sendAtOnce": True, "timeStart": float("nan")}, "非零或无效"),
            ("true + inf timeStart", {"sendAtOnce": True, "timeStart": float("inf")}, "非零或无效"),
        ]
        for name, body, expected_substr in invalid_cases:
            with self.subTest(case=name):
                with self.assertRaises(lfx.SkillError) as ctx:
                    self.client.prepare("/tasks/mass/add", body)
                self.assertIn(expected_substr, str(ctx.exception))

    def test_mass_add_accepts_valid_send_intent(self):
        future = self.now_ms + 3_600_000
        url, prepared, _ = self.client.prepare("/tasks/mass/add", {"sendAtOnce": False, "timeStart": future})
        self.assertTrue(url.endswith("/tasks/mass/add"))
        self.assertIs(prepared["sendAtOnce"], False)
        self.assertEqual(prepared["timeStart"], future)

        for body in ({"sendAtOnce": True, "timeStart": 0}, {"sendAtOnce": True}):
            with self.subTest(case=body):
                url, prepared, _ = self.client.prepare("/tasks/mass/add", body)
                self.assertTrue(url.endswith("/tasks/mass/add"))
                self.assertIs(prepared["sendAtOnce"], True)

    def test_refine_company_list_company_code_guardrail(self):
        with self.assertRaises(lfx.SkillError):
            self.client.prepare(
                "/refine/company-list",
                {"filters": [{"property": "company_code", "operator": "include", "values": ["US"]}]},
            )
        url, prepared, _ = self.client.prepare(
            "/refine/company-list",
            {"filters": [{"property": "country_code", "operator": "include", "values": ["US"]}]},
        )
        self.assertTrue(url.endswith("/refine/company-list"))
        self.assertEqual(prepared["filters"][0]["property"], "country_code")

    def test_linkedin_company_list_allows_company_code(self):
        url, prepared, _ = self.client.prepare(
            "/search/linkedin-company-v2-list",
            {"filters": [{"property": "company_code", "operator": "include", "values": ["123"]}]},
        )
        self.assertTrue(url.endswith("/search/linkedin-company-v2-list"))
        self.assertEqual(prepared["filters"][0]["property"], "company_code")

    def test_existing_sendmail_and_pagination_guardrails(self):
        with self.assertRaises(lfx.SkillError):
            self.client.prepare(
                "/mails/sendmail-add",
                {
                    "maid": "m1",
                    "sender": "a@example.com",
                    "to": "b@example.com",
                    "subject": "hi",
                    "html": "<p>hello</p>",
                    "sendAtOnce": False,
                    "timeStart": 0,
                },
            )
        with self.assertRaises(lfx.SkillError):
            self.client.prepare("/refine/company-list", {"pageSize": 500})


if __name__ == "__main__":
    unittest.main()
