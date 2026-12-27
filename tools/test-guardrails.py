#!/usr/bin/env python3
"""Offline table-driven unit tests for laifaxin.py endpoint-scoped guardrails."""
import gzip
import http.server
import importlib.util
import threading
import time
import types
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

    def test_filters_field_key_rejected_globally(self):
        for ep in ("/refine/company-list", "/contacts/contacts/show", "/search/linkedin-company-v2-list"):
            for cond in (
                {"field": "country_code", "operator": "exclude", "values": ["CN"]},
                {"field": "country_code", "property": "country_code", "operator": "exclude", "values": ["CN"], "valueType": "select"},
            ):
                with self.subTest(endpoint=ep, mixed=("property" in cond)):
                    with self.assertRaises(lfx.SkillError) as ctx:
                        self.client.prepare(ep, {"filters": [cond]})
                    self.assertIn("property", str(ctx.exception))

    def test_inference_product_save_requires_zh_en_and_desc(self):
        with self.assertRaises(lfx.SkillError):
            self.client.prepare("/profile/inference-product-save", {"product_id": "p1", "product_exclusions": "retail"})
        with self.assertRaises(lfx.SkillError):
            self.client.prepare("/profile/inference-product-save", {"product_id": "p1", "product_zh": "杯", "product_en": "Cup", "product_desc_zh": "  "})
        with self.assertRaises(lfx.SkillError) as ctx_en:
            self.client.prepare("/profile/inference-product-save", {"product_id": "p1", "product_zh": "杯", "product_desc_zh": "双层真空不锈钢保温杯"})
        self.assertIn("product_en", str(ctx_en.exception))
        _, prepared, _ = self.client.prepare(
            "/profile/inference-product-save",
            {"product_id": "p1", "product_zh": "保温杯", "product_en": "Insulated Tumbler", "product_desc_zh": "双层真空不锈钢保温杯"},
        )
        self.assertEqual(prepared["product_zh"], "保温杯")
        self.assertEqual(prepared["product_en"], "Insulated Tumbler")

    def test_blacklist_domains_rejects_domain_or_email_string(self):
        for ep in ("/contacts/black/domains-update", "/contacts/black/domains-delete"):
            with self.subTest(endpoint=ep):
                with self.assertRaises(lfx.SkillError) as ctx:
                    self.client.prepare(ep, {"selectKeys": ["example.com"]})
                self.assertIn("_id", str(ctx.exception))
        _, prepared, _ = self.client.prepare(
            "/contacts/black/domains-update",
            {"selectKeys": ["6b1b95f64ce9af02c516836a"], "selectOption": "current", "selectTotal": 1, "types": ["send"]},
        )
        self.assertEqual(prepared["selectKeys"], ["6b1b95f64ce9af02c516836a"])

    def test_string_types_and_seq_status_pagination(self):
        with self.assertRaises(lfx.SkillError):
            self.client.prepare("/tasks/mass-count", {"mode": 1})
        with self.assertRaises(lfx.SkillError):
            self.client.prepare("/sequences/sequence-create", {"name": "s1", "channel": 1})
        with self.assertRaises(lfx.SkillError):
            self.client.prepare("/sequences/contacts-status-change", {"seqId": "s1", "status": "paused"})
        _, prepared, hdrs = self.client.prepare(
            "/sequences/contacts-status-change",
            {"seqId": "s1", "current": 1, "pageSize": 10, "selectKeys": ["c1"], "selectOption": "current", "selectTotal": 1, "status": "paused"},
        )
        self.assertEqual(prepared["current"], 1)
        self.assertEqual(hdrs.get("Accept-Encoding"), "gzip")

    def test_transport_gzip_and_incomplete_content_length_and_status_expiry(self):
        orig_transport = lfx.transport
        try:
            real_transport = spec.loader
            # Re-bind original transport from freshly loaded module copy to avoid monkeypatch recursion
            mod2 = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod2)

            mode = {"kind": "gzip"}

            class Handler(http.server.BaseHTTPRequestHandler):
                def _handle(self):
                    length = int(self.headers.get("Content-Length", "0"))
                    if length:
                        self.rfile.read(length)
                    if mode["kind"] == "gzip":
                        body = gzip.compress(b'{"success":true,"data":{"ok":1}}')
                        self.send_response(200)
                        self.send_header("Content-Encoding", "gzip")
                        self.send_header("Content-Length", str(len(body)))
                        self.end_headers()
                        self.wfile.write(body)
                    elif mode["kind"] == "short":
                        part = b'{"success":true,"data":{"list":['
                        self.send_response(200)
                        self.send_header("Content-Length", "8668")
                        self.end_headers()
                        self.wfile.write(part)
                        self.wfile.flush()
                    elif mode["kind"] == "chunked_short":
                        # Deliberately announce a 50-byte chunk but close after 12 bytes without terminator
                        self.wfile.write(b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\nContent-Type: application/json\r\n\r\n32\r\n{\"success\":t")
                        self.wfile.flush()
                    elif mode["kind"] == "gzip_big":
                        big = gzip.compress(b'{"data":"' + (b"x" * 4096) + b'"}')
                        self.send_response(200)
                        self.send_header("Content-Encoding", "gzip")
                        self.send_header("Content-Length", str(len(big)))
                        self.end_headers()
                        self.wfile.write(big)
                        self.wfile.flush()
                    elif mode["kind"] == "gzip_pair_big":
                        pair = gzip.compress(b"{}") + gzip.compress(b" " * 4096)
                        self.send_response(200)
                        self.send_header("Content-Encoding", "gzip")
                        self.send_header("Content-Length", str(len(pair)))
                        self.end_headers()
                        self.wfile.write(pair)
                        self.wfile.flush()
                    elif mode["kind"] == "gzip_pair_ok":
                        pair = gzip.compress(b'{"success":true,') + gzip.compress(b'"data":{"ok":2}}')
                        self.send_response(200)
                        self.send_header("Content-Encoding", "gzip")
                        self.send_header("Content-Length", str(len(pair)))
                        self.end_headers()
                        self.wfile.write(pair)
                        self.wfile.flush()

                do_POST = _handle
                do_GET = _handle

                def log_message(self, format, *args):
                    pass

            srv = http.server.HTTPServer(("127.0.0.1", 0), Handler)
            t = threading.Thread(target=srv.serve_forever, daemon=True)
            t.start()
            try:
                port = srv.server_address[1]
                cfg = {
                    "base_url": f"http://127.0.0.1:{port}/api",
                    "host": f"127.0.0.1:{port}",
                    "token": "tok_test",
                    "org_id": "org_1",
                    "auth_method": "browser",
                    "authorized_workspace": "org_1",
                    "expires_at": time.time() + 3600,
                }
                c = mod2.Client(cfg, timeout=5)
                resp = c.request("/account/current", {})
                self.assertEqual(resp["data"]["ok"], 1)

                orig_load = mod2.load_profile
                mod2.load_profile = lambda name: cfg
                try:
                    st_out = mod2.run(types.SimpleNamespace(command="status", profile="default", timeout=5))
                    self.assertEqual(st_out["authorized_workspace"], "org_1")
                    self.assertEqual(st_out["expires_at"], cfg["expires_at"])
                finally:
                    mod2.load_profile = orig_load

                mode["kind"] = "short"
                with self.assertRaises(mod2.SkillError) as ctx:
                    c.request("/refine/company-list", {})
                self.assertEqual(ctx.exception.details["code"], "incomplete_read")
                self.assertEqual(ctx.exception.details["declared_content_length"], 8668)
                self.assertTrue(ctx.exception.uncertain)

                mode["kind"] = "chunked_short"
                with self.assertRaises(mod2.SkillError) as ctx2:
                    c.request("/refine/company-list", {})
                self.assertEqual(ctx2.exception.details["code"], "incomplete_read")
                self.assertTrue(ctx2.exception.uncertain)

                mode["kind"] = "gzip_big"
                orig_max = mod2.MAX_RESPONSE
                mod2.MAX_RESPONSE = 1024
                try:
                    with self.assertRaises(mod2.SkillError) as ctx3:
                        c.request("/refine/company-list", {})
                    self.assertIn("32MB", str(ctx3.exception))
                    mode["kind"] = "gzip_pair_big"
                    with self.assertRaises(mod2.SkillError) as ctx4:
                        c.request("/refine/company-list", {})
                    self.assertIn("32MB", str(ctx4.exception))
                finally:
                    mod2.MAX_RESPONSE = orig_max

                mode["kind"] = "gzip_pair_ok"
                resp2 = c.request("/account/current", {})
                self.assertEqual(resp2["data"]["ok"], 2)
            finally:
                srv.shutdown()
                srv.server_close()
        finally:
            lfx.transport = orig_transport

    def test_black_domain_save_requires_id(self):
        for bad in (
            {"domain": "example.com", "types": ["send"], "comment": ""},
            {"_id": "", "domain": "example.com", "types": ["send"], "comment": ""},
            {"_id": "   ", "domain": "example.com", "types": ["send"], "comment": ""},
            {"_id": 123, "domain": "example.com", "types": ["send"], "comment": ""},
        ):
            with self.subTest(body=bad):
                with self.assertRaises(lfx.SkillError) as ctx:
                    self.client.prepare("/contacts/black/domain-save", bad)
                self.assertIn("_id", str(ctx.exception))
        _, prepared, _ = self.client.prepare(
            "/contacts/black/domain-save",
            {"_id": "68b674def1c8640602cdb076", "domain": "example.com", "types": ["send"], "comment": ""},
        )
        self.assertEqual(prepared["_id"], "68b674def1c8640602cdb076")

    def test_mails_address_black_mailscope_guardrail(self):
        base = {
            "ids": ["m1"],
            "filter": {"maid": "system", "parent": "", "boxName": "INBOX"},
            "owners": [],
            "selectOption": "current",
            "blackAction": "add",
            "blackTypes": ["send"],
            "blackComment": "",
        }
        for bad_key in ("front", "selectAll", "selectTotal"):
            bad = {**base, bad_key: True if bad_key == "selectAll" else 1}
            with self.subTest(bad_key=bad_key):
                with self.assertRaises(lfx.SkillError) as ctx:
                    self.client.prepare("/mails/mails-address-black", bad)
                self.assertIn("MailScope", str(ctx.exception))
        with self.assertRaises(lfx.SkillError):
            self.client.prepare("/mails/mails-address-black", {**base, "blackAction": "remove"})
        with self.assertRaises(lfx.SkillError):
            self.client.prepare("/mails/mails-address-black", {**base, "ids": []})
        _, prepared, _ = self.client.prepare("/mails/mails-address-black", base)
        self.assertEqual(prepared["blackAction"], "add")
        self.assertEqual(prepared["ids"], ["m1"])

    def test_mail_v2_send_guardrails(self):
        base = {
            "maid": "ma_own_1",
            "to": ["customer@example.org"],
            "subject": "Hello",
            "html": "<p>Hello</p>",
            "sendSource": "ai_api",
        }
        url, prepared, _ = self.client.prepare("/mails-v2/send", base)
        self.assertTrue(url.endswith("/mails-v2/send"))
        self.assertEqual(prepared["sendSource"], "ai_api")

        # Valid scheduledAt (ms int and ISO 8601 string within 1m..30d)
        future_ms = self.now_ms + 3_600_000
        _, p_ms, _ = self.client.prepare("/mails-v2/send", {**base, "scheduledAt": future_ms})
        self.assertEqual(p_ms["scheduledAt"], future_ms)
        iso_future = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 7200))
        _, p_iso, _ = self.client.prepare("/mails-v2/send", {**base, "scheduledAt": iso_future})
        self.assertEqual(p_iso["scheduledAt"], iso_future)

        invalid_cases = [
            ("empty maid", {**base, "maid": ""}, "maid"),
            ("empty to list", {**base, "to": []}, "to"),
            ("inline data image", {**base, "html": '<img src="data:image/png;base64,AAA">'}, "上传"),
            ("empty body", {**base, "html": "   "}, "正文不能为空"),
            ("bad senderName newline", {**base, "senderName": "A\nB"}, "senderName"),
            ("bad senderName too long", {**base, "senderName": "x" * 129}, "senderName"),
            ("bad replyTo multi", {**base, "replyTo": "a@b.com, c@d.com"}, "replyTo"),
            ("bad sendSource", {**base, "sendSource": "unknown_src"}, "sendSource"),
            ("separate with cc", {**base, "separate": True, "cc": ["c@example.org"]}, "互斥"),
            ("separate > 50", {**base, "separate": True, "to": [f"u{i}@example.org" for i in range(51)]}, "50"),
            ("system mailbox with attachments", {**base, "maid": "system", "attachments": [{"userAttId": "att_1"}]}, "暂不支持发送附件"),
            ("scheduledAt too soon", {**base, "scheduledAt": self.now_ms + 10_000}, "scheduledAt"),
            ("scheduledAt beyond 30d", {**base, "scheduledAt": self.now_ms + 31 * 86_400_000}, "scheduledAt"),
            ("scheduledAt bool", {**base, "scheduledAt": True}, "scheduledAt"),
            ("scheduledAt invalid iso", {**base, "scheduledAt": "not-a-date"}, "scheduledAt"),
        ]
        for name, body, expected_substr in invalid_cases:
            with self.subTest(case=name):
                with self.assertRaises(lfx.SkillError) as ctx:
                    self.client.prepare("/mails-v2/send", body)
                self.assertIn(expected_substr, str(ctx.exception))

    def test_mail_v2_action_batch_and_team_logs_guardrails(self):
        # /mails-v2/action rejects legacy MailScope keys & missing targetFolderId on move
        with self.assertRaises(lfx.SkillError) as ctx:
            self.client.prepare("/mails-v2/action", {"ids": ["ml_1"], "selectOption": "current", "action": "mark_seen"})
        self.assertIn("mailIds", str(ctx.exception))
        with self.assertRaises(lfx.SkillError):
            self.client.prepare("/mails-v2/action", {"mailIds": ["ml_1"], "action": "move"})
        _, prepared, _ = self.client.prepare(
            "/mails-v2/action",
            {"mailIds": ["ml_1"], "action": "move", "targetFolderId": "fld_1"},
        )
        self.assertEqual(prepared["targetFolderId"], "fld_1")

        # /mails-v2/batch-job rejects legacy keys & missing targetFolderId on move
        with self.assertRaises(lfx.SkillError):
            self.client.prepare("/mails-v2/batch-job", {"action": "mark_seen", "selectOption": "all"})
        with self.assertRaises(lfx.SkillError):
            self.client.prepare("/mails-v2/batch-job", {"action": "move", "maid": "ma_1"})
        _, bp, _ = self.client.prepare("/mails-v2/batch-job", {"action": "mark_seen", "maid": "ma_1"})
        self.assertEqual(bp["action"], "mark_seen")

        # /mails-v2/stats/team-access-logs pageSize capped at 50
        with self.assertRaises(lfx.SkillError):
            self.client.prepare("/mails-v2/stats/team-access-logs", {"pageSize": 51})
        _, lp, _ = self.client.prepare("/mails-v2/stats/team-access-logs", {"pageSize": 50})
        self.assertEqual(lp["pageSize"], 50)

        # /mails-v2/* rejects legacy pagination key `current` (must use `page` / `cursor`)
        for ep in ("/mails-v2/list", "/mails-v2/drafts", "/mails-v2/send-jobs", "/mails-v2/attachments"):
            with self.subTest(endpoint=ep):
                with self.assertRaises(lfx.SkillError) as ctx:
                    self.client.prepare(ep, {"current": 2, "pageSize": 20})
                self.assertIn("page", str(ctx.exception))
        _, list_p, _ = self.client.prepare("/mails-v2/list", {"page": 2, "pageSize": 20})
        self.assertEqual(list_p["page"], 2)

        # mailPass on /mails-v2/account-* is redacted
        self.assertTrue(lfx.secret_key("mailPass"))
        self.assertEqual(lfx.redact({"mailPass": "s3cr3t", "mailAddr": "a@b.com"})["mailPass"], "[redacted]")

    def test_wait_send_job_terminal_and_uncertain(self):
        class FakeClient:
            def __init__(self, statuses):
                self._statuses = list(statuses)

            def request(self, endpoint, body):
                assert endpoint == "/mails-v2/send-job-status"
                st = self._statuses.pop(0)
                return {"success": True, "data": {"jobId": body["jobId"], "status": st}}

        res_sent = lfx.wait_send_job(FakeClient(["queued", "sent"]), "job_1", 5, 0.01)
        self.assertTrue(res_sent["success"])
        self.assertEqual(res_sent["state"], "sent")

        res_unc = lfx.wait_send_job(FakeClient(["uncertain"]), "job_2", 5, 0.01)
        self.assertFalse(res_unc["success"])
        self.assertEqual(res_unc["state"], "uncertain")
        self.assertTrue(res_unc.get("outcome_unknown"))


if __name__ == "__main__":
    unittest.main()
