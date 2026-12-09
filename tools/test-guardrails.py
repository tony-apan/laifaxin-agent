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
            ("false + timeStart=0", {"sendAtOnce": False, "timeStart": 0}),
            ("false + past", {"sendAtOnce": False, "timeStart": self.now_ms - 60_000}),
            ("false + missing timeStart", {"sendAtOnce": False}),
            ("false + bool timeStart", {"sendAtOnce": False, "timeStart": True}),
            ("false + str timeStart", {"sendAtOnce": False, "timeStart": "123"}),
            ("false + beyond 90d", {"sendAtOnce": False, "timeStart": self.now_ms + 100 * 86_400_000}),
            ("str sendAtOnce", {"sendAtOnce": "false", "timeStart": self.now_ms + 3_600_000}),
            ("missing sendAtOnce", {"timeStart": self.now_ms + 3_600_000}),
            ("true + bool timeStart", {"sendAtOnce": True, "timeStart": True}),
        ]
        for name, body in invalid_cases:
            with self.subTest(case=name):
                with self.assertRaises(lfx.SkillError):
                    self.client.prepare("/tasks/mass/add", body)

    def test_mass_add_accepts_valid_send_intent(self):
        valid_cases = [
            ("scheduled future", {"sendAtOnce": False, "timeStart": self.now_ms + 3_600_000}),
            ("send at once with 0", {"sendAtOnce": True, "timeStart": 0}),
        ]
        for name, body in valid_cases:
            with self.subTest(case=name):
                url, prepared, _ = self.client.prepare("/tasks/mass/add", body)
                self.assertTrue(url.endswith("/tasks/mass/add"))
                self.assertIn("sendAtOnce", prepared)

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
