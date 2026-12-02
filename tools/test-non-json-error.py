#!/usr/bin/env python3
"""Unit and mock-HTTP tests for non-JSON response classification and error formatting."""
import http.server
import importlib.util
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAIFAXIN_PY = ROOT / "laifaxin" / "scripts" / "laifaxin.py"

spec = importlib.util.spec_from_file_location("laifaxin_cli", LAIFAXIN_PY)
lfx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lfx)

FORBIDDEN_AFFIRMATIVE_PHRASES = (
    "非账号问题",
    "属于平台瞬时异常",
    "这类形态通常是平台瞬时异常",
    "通常是平台瞬时异常",
    "网关/上游异常回页",
    "肯定不是账号",
)

HTTP_200_ATTRIBUTION_TEXT = (
    "响应可能为网关或上游异常所致，暂不能确定原因，不排除账号、参数或配置问题。"
)

ADVICE_TEXT = (
    "操作建议：可按 1→5→10 分钟退避重试，最多等 30 分钟；"
    "重试期间不要重走授权、不要更换关键词乱试。"
)
EXIT_TEXT = (
    "若多次重试仍如此，再按账号／参数／配置方向排查，"
    "并附原始响应特征走反馈通道。"
)


def assert_four_segment_order(tc: unittest.TestCase, message: str, *,
                              fact: str, attribution: str,
                              advice: str = ADVICE_TEXT,
                              exit_seg: str = EXIT_TEXT) -> None:
    for forbidden in FORBIDDEN_AFFIRMATIVE_PHRASES:
        tc.assertNotIn(forbidden, message, f"不得出现肯定式表述: {forbidden!r}")
    i_fact = message.find(fact)
    i_attr = message.find(attribution)
    i_adv = message.find(advice)
    i_exit = message.find(exit_seg)
    tc.assertEqual(i_fact, 0, f"事实段必须位于开头: {message!r}")
    tc.assertGreater(i_attr, i_fact, f"归因段必须紧跟事实段: {message!r}")
    tc.assertGreater(i_adv, i_attr, f"建议段必须位于归因段之后: {message!r}")
    tc.assertGreater(i_exit, i_adv, f"出口段必须位于建议段之后: {message!r}")
    expected_prefix = f"{fact}{attribution}{advice}{exit_seg}"
    tc.assertTrue(message.startswith(expected_prefix), f"四段顺序不匹配:\nactual:   {message!r}\nexpected: {expected_prefix!r}")


class ClassifyNonJsonBodyTests(unittest.TestCase):
    def test_empty_variants(self):
        for raw in (b"", b"   \t\r\n", b"\xef\xbb\xbf", b"\xef\xbb\xbf \n\t "):
            self.assertEqual(lfx.classify_non_json_body(raw), ("empty", "空响应"), raw)

    def test_html_variants(self):
        samples = [
            b"<!DOCTYPE html><html><body>502 Bad Gateway</body></html>",
            b"<html><head><title>Error</title></head></html>",
            b"<!-- proxy --><html><body>oops</body></html>",
            b"\xef\xbb\xbf  <div>Service Unavailable</div>",
            b"<!DOCTYPE html><html><head><title>\xe7\x99\xbb\xe5\xbd\x95 - \xe6\x9d\xa5\xe5\x8f\x91\xe4\xbf\xa1</title></head>"
            b"<body><form action='/login'><input name='user'><input type='password'></form></body></html>",
        ]
        for raw in samples:
            self.assertEqual(lfx.classify_non_json_body(raw), ("html", "HTML 页"), raw)

    def test_truncated_json_valid_prefixes(self):
        samples = [
            b"{",
            b"[",
            b'{"success": true, "data": [1, 2',
            b'{"a": "<html><body>502',
            b'[1, 1.',
            b'[1, 1e',
            b'[1, 1E+',
            b'[1, -',
            b'{"a": "\\u12',
            b'{"a": tru',
            b'{"a": fal',
            b'{"a": nul',
            b'{"a":"\xe4\xb8',
            b'{"\xe4\xb8',
            b'{"a":"foo\\"\xe4\xb8',
            b'{"a":"foo\\\\\xe4\xb8',
            b'\xef\xbb\xbf  {"key": [1, "val',
        ]
        for raw in samples:
            self.assertEqual(lfx.classify_non_json_body(raw), ("truncated_json", "半截 JSON"), raw)

    def test_non_truncated_other_anti_examples(self):
        samples = [
            b"Bad Gateway",
            b"Unauthorized",
            b"<?xml version='1.0'?><err/>",
            b"[1, e",
            b'{"a":"\\uZ',
            b"[1, .5",
            b"[1, +1",
            b"[1, 01",
            b"[1, 1.e",
            b"[1, 1. ",
            b"[1, - ",
            b"[1, tru ",
            b"[1, trux",
            b"[1, NaN",
            b"{bad\xe4\xb8",
            b'{bad: "ok\xe4\xb8',
            b'[1, e, "\xe4\xb8',
            b'{"a":"\\uZ\xe4\xb8',
            b'{"a": "line1\nline2\xe4\xb8',
            b'{"a": \xe4\xb8',
            b'{"a": 1\xe4\xb8',
            b'{"a": "foo\\\xe4\xb8',
            b'{"a": "\\u12\xe4\xb8',
            b'{"a": 1} \xe4\xb8',
            b'{"a": 1} trailing',
            b"{not json}",
            b"\xff\xfe\xfd",
        ]
        for raw in samples:
            self.assertEqual(lfx.classify_non_json_body(raw), ("other", "其他"), raw)


class FormatNonJsonErrorTests(unittest.TestCase):
    def test_http_200_four_segments_all_body_kinds(self):
        cases = [
            (b"<html><body>502</body></html>", "html", "HTML 页"),
            (b"", "empty", "空响应"),
            (b'{"success": true, "data": [1', "truncated_json", "半截 JSON"),
            (b"plain text error body", "other", "其他"),
        ]
        for raw, kind, label in cases:
            msg, details = lfx.format_non_json_error(200, raw)
            assert_four_segment_order(
                self,
                msg,
                fact=f"接口返回非 JSON 响应（HTTP 200，响应体特征：{label}）。",
                attribution=HTTP_200_ATTRIBUTION_TEXT,
            )
            self.assertEqual(details["http_status"], 200)
            self.assertEqual(details["body_kind"], kind)
            self.assertEqual(details["body_kind_label"], label)
            self.assertEqual(details["body_bytes"], len(raw))
            self.assertEqual(details["attribution"], "non_json_http_200")
            self.assertEqual(details["attribution_certainty"], "conditional")
            self.assertTrue(details["retry_recommended"])
            self.assertNotIn("transient", details)

    def test_http_200_login_page_html_anti_example(self):
        """HTTP 200 返回登录页 HTML（如会话失效被网关/前端 200 回登录页）：
        无可核验标记时只许给条件式不确定归因（含三要素），
        不许断言「非账号问题」「属于平台瞬时异常」或「这类形态通常是平台瞬时异常」，
        结构化 attribution 字段保持无概率倾向的中性命名，
        且须给出账号／参数／配置方向排查出口。
        """
        login_html = (
            "<!DOCTYPE html><html lang='zh-CN'><head><title>登录 - 来发信</title></head>"
            "<body><h1>账号登录</h1><form method='post' action='/login'>"
            "<input name='email' /><input type='password' name='pwd' />"
            "<button type='submit'>登录</button></form></body></html>"
        ).encode("utf-8")
        msg, details = lfx.format_non_json_error(200, login_html)
        assert_four_segment_order(
            self,
            msg,
            fact="接口返回非 JSON 响应（HTTP 200，响应体特征：HTML 页）。",
            attribution=HTTP_200_ATTRIBUTION_TEXT,
        )
        self.assertIn("可能为网关或上游异常", msg)
        self.assertIn("暂不能确定原因", msg)
        self.assertIn("不排除账号、参数或配置问题", msg)
        self.assertEqual(details["body_kind"], "html")
        self.assertEqual(details["attribution"], "non_json_http_200")
        self.assertEqual(details["attribution_certainty"], "conditional")
        self.assertTrue(details["retry_recommended"])
        self.assertNotIn("transient", details)
        self.assertIn("账号／参数／配置", msg)

    def test_http_502_503_504_conditional_gateway_attribution(self):
        for status in (502, 503, 504):
            raw = f"<html><title>{status}</title><body>Gateway Error</body></html>".encode("utf-8")
            msg, details = lfx.format_non_json_error(status, raw)
            assert_four_segment_order(
                self,
                msg,
                fact=f"接口返回非 JSON 响应（HTTP {status}，响应体特征：HTML 页）。",
                attribution="可能为网关或上游异常。",
            )
            self.assertNotIn("这类形态通常是平台瞬时异常", msg)
            self.assertEqual(details["attribution"], "possible_gateway_or_upstream")
            self.assertEqual(details["attribution_certainty"], "conditional")
            self.assertTrue(details["retry_recommended"])
            self.assertNotIn("transient", details)

    def test_other_http_statuses_keep_semantics_no_attribution_no_retry_advice(self):
        cases = [
            (400, b"Bad Request", "other", "HTTP 400 通常表示请求参数或格式错误"),
            (401, b"Unauthorized", "other", "HTTP 401 通常表示未认证或凭据失效"),
            (403, b"<html><body>403 Forbidden</body></html>", "html", "HTTP 403 通常表示无权限或访问被拒"),
            (404, b"<html><body>404 Not Found</body></html>", "html", "HTTP 404 通常表示接口或资源不存在"),
            (405, b"Method Not Allowed", "other", "HTTP 405 通常表示请求方法不被允许"),
            (429, b"Too Many Requests", "other", "HTTP 429 通常表示请求频率受限"),
            (500, b"<html><body>Internal Server Error</body></html>", "html", "HTTP 500 响应非 JSON"),
            (302, b"", "empty", "HTTP 302 响应非 JSON"),
        ]
        for status, raw, kind, expected_semantic in cases:
            msg, details = lfx.format_non_json_error(status, raw)
            self.assertIn(f"HTTP {status}", msg)
            self.assertIn(expected_semantic, msg)
            self.assertIn("暂不能判断原因、不排除账号或参数问题。", msg)
            self.assertNotIn("退避重试", msg)
            self.assertNotIn("可能为网关或上游异常", msg)
            self.assertNotIn("这类形态通常是平台瞬时异常", msg)
            for forbidden in FORBIDDEN_AFFIRMATIVE_PHRASES:
                self.assertNotIn(forbidden, msg)
            self.assertEqual(details["body_kind"], kind)
            self.assertEqual(details["attribution"], "undetermined")
            self.assertEqual(details["attribution_certainty"], "undetermined")
            self.assertFalse(details["retry_recommended"])
            self.assertNotIn("transient", details)

    def test_extra_hint_appended_after_four_segments(self):
        extra = "若本次为写操作，请先查状态或读回核实后再决定是否重发，勿自动重放。"
        msg, _ = lfx.format_non_json_error(200, b"<html></html>", extra_hint=extra)
        assert_four_segment_order(
            self,
            msg,
            fact="接口返回非 JSON 响应（HTTP 200，响应体特征：HTML 页）。",
            attribution=HTTP_200_ATTRIBUTION_TEXT,
        )
        self.assertTrue(msg.endswith(extra))


class MockHttpEndToEndTests(unittest.TestCase):
    def setUp(self):
        self.response_plan = (200, b"<html></html>")
        self.hits = 0
        test_case = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def _handle(self):
                length = int(self.headers.get("Content-Length", "0"))
                if length:
                    self.rfile.read(length)
                test_case.hits += 1
                code, body = test_case.response_plan
                self.send_response(code)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            do_GET = _handle
            do_POST = _handle

            def log_message(self, format, *args):
                pass

        self.server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.config = {
            "base_url": f"http://127.0.0.1:{self.port}/api",
            "host": f"127.0.0.1:{self.port}",
            "token": "tok_test_123",
            "org_id": "org_1",
        }
        self.client = lfx.Client(self.config, timeout=5)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    def test_client_request_200_login_html_single_hit(self):
        self.hits = 0
        self.response_plan = (
            200,
            b"<!DOCTYPE html><html><head><title>Login</title></head><body><form action='/login'></form></body></html>",
        )
        with self.assertRaises(lfx.SkillError) as ctx:
            self.client.request("/domain/similar-list", {"domain": "example.com"}, method="POST")
        self.assertEqual(self.hits, 1, "Client.request 不得自动重试")
        err = ctx.exception
        self.assertTrue(err.uncertain)
        assert_four_segment_order(
            self,
            str(err),
            fact="接口返回非 JSON 响应（HTTP 200，响应体特征：HTML 页）。",
            attribution=HTTP_200_ATTRIBUTION_TEXT,
        )
        self.assertTrue(str(err).endswith("若本次为写操作，请先查状态或读回核实后再决定是否重发，勿自动重放。"))
        self.assertEqual(err.details["attribution"], "non_json_http_200")
        self.assertEqual(err.details["attribution_certainty"], "conditional")
        self.assertTrue(err.details["retry_recommended"])

    def test_client_request_502_and_401_single_hit(self):
        self.hits = 0
        self.response_plan = (502, b"<html><body>502 Bad Gateway</body></html>")
        with self.assertRaises(lfx.SkillError) as ctx:
            self.client.request("/domain/similar-list", {"domain": "example.com"}, method="POST")
        self.assertEqual(self.hits, 1)
        assert_four_segment_order(
            self,
            str(ctx.exception),
            fact="接口返回非 JSON 响应（HTTP 502，响应体特征：HTML 页）。",
            attribution="可能为网关或上游异常。",
        )

        self.hits = 0
        self.response_plan = (401, b"Unauthorized")
        with self.assertRaises(lfx.SkillError) as ctx:
            self.client.request("/domain/similar-list", {"domain": "example.com"}, method="POST")
        self.assertEqual(self.hits, 1)
        self.assertIn("HTTP 401 通常表示未认证或凭据失效", str(ctx.exception))
        self.assertNotIn("退避重试", str(ctx.exception))
        self.assertFalse(ctx.exception.details["retry_recommended"])

    def test_oauth_request_200_html_single_hit_no_retry_code(self):
        self.hits = 0
        self.response_plan = (200, b"<html><title>Login</title><body>Please sign in</body></html>")
        with self.assertRaises(lfx.SkillError) as ctx:
            lfx.oauth_request(self.config, "/oauth/device/code", {"scope": "laifaxin.web"}, timeout=5)
        self.assertEqual(self.hits, 1)
        err = ctx.exception
        self.assertTrue(err.uncertain)
        self.assertNotIn("code", err.details)
        self.assertFalse(lfx.temporary_authorization_error(err))
        assert_four_segment_order(
            self,
            str(err),
            fact="授权接口返回非 JSON 响应（HTTP 200，响应体特征：HTML 页）。",
            attribution=HTTP_200_ATTRIBUTION_TEXT,
        )
        self.assertEqual(err.details["attribution"], "non_json_http_200")
        self.assertTrue(str(err).endswith("请在网页核对已授权应用后再继续或重新连接。"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
