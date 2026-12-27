#!/usr/bin/env python3
"""Portable Laifaxin Web API client. Python 3.10+, standard library only."""
import argparse
import base64
import datetime
import email.utils
import getpass
import gzip
import hashlib
import hmac
import http.client
import json
import mimetypes
import math
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zlib

SKILL = Path(__file__).resolve().parents[1]
DEFAULT_BASE_URL = "https://api.laifaxin.com/api"
LOOPBACK_HOSTS = {"localhost", "127.0.0.1", "::1"}
SECRET_KEYS = {"pwd", "pass", "mailpass", "accesskeyid", "bindingticket", "captcha", "authorization", "devicecode"}
MAX_RESPONSE = 32 * 1024 * 1024


class SkillError(Exception):
    def __init__(self, message, *, details=None, uncertain=False):
        super().__init__(message)
        self.details = details
        self.uncertain = uncertain


def secret_key(key):
    normalized = re.sub(r"[_-]", "", key).lower()
    return normalized in SECRET_KEYS or normalized.endswith(("password", "passwd", "passphrase", "secret", "token", "credential", "credentials", "apikey"))


def secrets_in(value):
    if isinstance(value, dict):
        return [secret for key, child in value.items() for secret in
                ([child] if secret_key(key) and isinstance(child, str) else secrets_in(child))]
    if isinstance(value, list):
        return [secret for child in value for secret in secrets_in(child)]
    return []


def redact(value, secrets=()):
    if isinstance(value, dict):
        return {k: "[redacted]" if secret_key(k)
                else redact(v, secrets) for k, v in value.items()}
    if isinstance(value, list):
        return [redact(v, secrets) for v in value]
    if isinstance(value, str):
        for secret in secrets:
            if secret:
                value = value.replace(secret, "[redacted]")
    return value


def emit(value, secrets=()):
    print(json.dumps(redact(value, secrets), ensure_ascii=False, indent=2))


def load_catalog():
    return json.loads((SKILL / "references/api-catalog.json").read_text(encoding="utf-8"))


def endpoint_spec(endpoint, method="POST"):
    for item in load_catalog()["endpoints"]:
        if item["path"] == endpoint and item["method"] == method:
            return item
    raise SkillError("接口不在随包提供的 Web 契约中；先更新接口目录，不猜测路径。")


def profile_path(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", name):
        raise SkillError("配置名称只能包含字母、数字、下划线和短横线。")
    return Path(os.environ.get("LAIFAXIN_CONFIG_DIR", str(Path.home() / ".config/laifaxin-skill"))) / f"{name}.json"


def load_profile(name):
    p = profile_path(name)
    if not p.exists():
        raise SkillError("尚未配置连接。请先运行 configure，再由用户在本机运行 login 或 import-session。")
    if p.is_symlink() or (os.name == "posix" and stat.S_IMODE(p.stat().st_mode) & 0o077):
        raise SkillError("凭据文件必须是本机普通文件，且仅当前用户可读写（权限 600）。")
    config = json.loads(p.read_text(encoding="utf-8"))
    validate_connection(config)
    return config


def save_profile(name, config):
    validate_connection(config)
    p = profile_path(name)
    p.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if p.parent.is_symlink() or p.is_symlink():
        raise SkillError("不向符号链接写入凭据。")
    fd, temporary = tempfile.mkstemp(prefix=".session-", dir=p.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(config, file, ensure_ascii=False)
            file.write("\n")
        os.replace(temporary, p)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def web_origin(config):
    if "web_origin" in config:
        return config["web_origin"]
    return f"{urllib.parse.urlsplit(config['base_url']).scheme}://{config['host']}"


def validate_connection(config):
    base = config.get("base_url", "")
    parsed = urllib.parse.urlsplit(base)
    local = parsed.hostname in LOOPBACK_HOSTS
    if (parsed.scheme != "https" and not (parsed.scheme == "http" and local)) or not parsed.hostname:
        raise SkillError("接口地址需要 HTTPS；HTTP 仅用于本机 localhost 测试。")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise SkillError("接口地址不能包含凭据、查询参数或片段。")
    if not re.fullmatch(r"[A-Za-z0-9.\-\[\]:]+", config.get("host", "")):
        raise SkillError("host 应是用户登录的 Web 主机名，可含端口，不包含协议和路径。")
    if "web_origin" in config:
        origin = config["web_origin"]
        valid_origins = {f"https://{config['host']}"}
        if urllib.parse.urlsplit("//" + config["host"]).hostname in LOOPBACK_HOSTS:
            valid_origins.add(f"http://{config['host']}")
        if origin not in valid_origins:
            raise SkillError("网页来源需要与 host 匹配，只包含协议和主机（可含端口）；HTTP 仅用于本机。")
    for key in ("token", "org_id"):
        value = config.get(key, "")
        if not isinstance(value, str) or any(c in value for c in "\r\n"):
            raise SkillError("会话字段格式无效。")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def transport(url, payload, headers, method="POST", timeout=30, response_headers=None):
    request = urllib.request.Request(url, data=payload, headers=headers, method=method)
    handlers = [NoRedirect()]
    if urllib.parse.urlsplit(url).hostname in LOOPBACK_HOSTS:
        handlers.append(urllib.request.ProxyHandler({}))
    resp_hdrs = {}
    try:
        try:
            response = urllib.request.build_opener(*handlers).open(request, timeout=timeout)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            resp_hdrs = {key.lower(): value for key, value in response.headers.items()}
            if response_headers is not None:
                response_headers.update(resp_hdrs)
            status_code = response.code
            chunks = []
            total_read = 0
            while True:
                chunk = response.read(65536)
                if not chunk:
                    break
                total_read += len(chunk)
                if total_read > MAX_RESPONSE:
                    raise SkillError("响应超过 32MB，请缩小查询范围。", uncertain=method != "GET")
                chunks.append(chunk)
            data = b"".join(chunks)
    except SkillError:
        raise
    except http.client.IncompleteRead as error:
        raise SkillError(
            "响应流提前中断（chunked 流未接收完整）；若本次为写操作请先只读核对，勿直接重发。",
            details={
                "code": "incomplete_read",
                "partial_bytes": len(getattr(error, "partial", b"") or b""),
                "expected_bytes": getattr(error, "expected", None),
            },
            uncertain=True,
        ) from error
    except (urllib.error.URLError, http.client.HTTPException, TimeoutError, OSError) as error:
        raise SkillError("网络请求未能确认结果；写操作可能已到达服务器，请查询结果后再决定是否重试。",
                         details={"code": "network_error"}, uncertain=True) from error
    if method != "HEAD" and "chunked" not in resp_hdrs.get("transfer-encoding", "").lower():
        cl_raw = resp_hdrs.get("content-length")
        if isinstance(cl_raw, str) and cl_raw.strip().isdigit():
            expected_cl = int(cl_raw.strip())
            if len(data) < expected_cl:
                raise SkillError(
                    "响应流提前中断（实际字节少于 Content-Length）；若本次为写操作请先只读核对，勿直接重发。",
                    details={
                        "code": "incomplete_read",
                        "http_status": status_code,
                        "declared_content_length": expected_cl,
                        "body_bytes": len(data),
                    },
                    uncertain=True,
                )
    if data and "gzip" in resp_hdrs.get("content-encoding", "").lower():
        try:
            remaining = data
            out_parts = []
            decompressed_total = 0
            while remaining:
                decomp = zlib.decompressobj(16 + zlib.MAX_WBITS)
                pos = 0
                while pos < len(remaining) and not decomp.eof:
                    piece = remaining[pos : pos + 65536]
                    pos += len(piece)
                    chunk = decomp.decompress(piece, MAX_RESPONSE + 1 - decompressed_total)
                    if chunk:
                        decompressed_total += len(chunk)
                        out_parts.append(chunk)
                    if decompressed_total > MAX_RESPONSE or decomp.unconsumed_tail:
                        raise SkillError("响应超过 32MB，请缩小查询范围。", uncertain=method != "GET")
                tail = decomp.flush()
                if tail:
                    decompressed_total += len(tail)
                    out_parts.append(tail)
                if decompressed_total > MAX_RESPONSE:
                    raise SkillError("响应超过 32MB，请缩小查询范围。", uncertain=method != "GET")
                if not decomp.eof:
                    raise zlib.error("truncated gzip stream")
                remaining = decomp.unused_data + remaining[pos:]
            data = b"".join(out_parts)
        except SkillError:
            raise
        except (OSError, EOFError, zlib.error) as error:
            raise SkillError(
                "响应解压失败（gzip 流可能截断或损坏）；若本次为写操作请先只读核对，勿直接重发。",
                details={"code": "incomplete_read", "http_status": status_code, "body_bytes": len(data)},
                uncertain=True,
            ) from error
    return status_code, data


HTML_PREFIX_RE = re.compile(
    r"^(?:<!doctype\s+html\b|<html\b|<head\b|<body\b|<title\b|<meta\b|<script\b|<style\b|<div\b|<center\b|<h[1-6]\b|<p\b|<pre\b|<table\b)",
    re.IGNORECASE,
)
HTML_MARKER_RE = re.compile(
    r"<(?:!doctype\s+html\b|html\b|/html>|head\b|/head>|body\b|/body>|title\b|/title>)",
    re.IGNORECASE,
)
JSON_WS_RE = re.compile(r"[ \t\r\n]*")
JSON_STR_CHUNK_RE = re.compile(r'[^"\\\x00-\x1f]*')
JSON_DIGITS_RE = re.compile(r"[0-9]+")
JSON_HEX_CHARS = frozenset("0123456789abcdefABCDEF")
JSON_LITERALS = {"t": "true", "f": "false", "n": "null"}
TRANSIENT_NON_JSON_STATUSES = frozenset({200, 502, 503, 504})
HTTP_STATUS_SEMANTICS = {
    400: "HTTP 400 通常表示请求参数或格式错误",
    401: "HTTP 401 通常表示未认证或凭据失效",
    403: "HTTP 403 通常表示无权限或访问被拒",
    404: "HTTP 404 通常表示接口或资源不存在",
    405: "HTTP 405 通常表示请求方法不被允许",
    429: "HTTP 429 通常表示请求频率受限",
}


def _scan_json_string_prefix(text, pos):
    """Scan a JSON string starting at text[pos] == '\"'."""
    n = len(text)
    i = pos + 1
    while i < n:
        i = JSON_STR_CHUNK_RE.match(text, i).end()
        if i == n:
            return "in_string", n
        ch = text[i]
        if ch == '"':
            return "complete", i + 1
        if ch == "\\":
            i += 1
            if i == n:
                return "in_escape", n
            esc = text[i]
            if esc in '"\\/bfnrt':
                i += 1
                continue
            if esc == "u":
                i += 1
                for _ in range(4):
                    if i == n:
                        return "in_escape", n
                    if text[i] not in JSON_HEX_CHARS:
                        return "invalid", i
                    i += 1
                continue
            return "invalid", i
        return "invalid", i
    return "in_string", n


def _scan_json_number_prefix(text, pos):
    """Scan a JSON number starting at text[pos] ('-' or '0'..'9')."""
    n = len(text)
    i = pos
    if text[i] == "-":
        i += 1
        if i == n:
            return "truncated", n
    if text[i] == "0":
        i += 1
    elif "1" <= text[i] <= "9":
        i = JSON_DIGITS_RE.match(text, i).end()
    else:
        return "invalid", i
    if i < n and text[i] == ".":
        i += 1
        if i == n:
            return "truncated", n
        m = JSON_DIGITS_RE.match(text, i)
        if not m:
            return "invalid", i
        i = m.end()
    if i < n and text[i] in "eE":
        i += 1
        if i == n:
            return "truncated", n
        if text[i] in "+-":
            i += 1
            if i == n:
                return "truncated", n
        m = JSON_DIGITS_RE.match(text, i)
        if not m:
            return "invalid", i
        i = m.end()
    return "complete", i


def _is_truncated_json_prefix(text, *, trailing_utf8=False):
    """Return True iff text (with optional trailing incomplete UTF-8 sequence)
    is a strict, non-complete, valid RFC 8259 JSON object/array prefix that
    can be completed into valid JSON solely by appending bytes.
    """
    n = len(text)
    i = JSON_WS_RE.match(text, 0).end()
    if i == n or text[i] not in "{[":
        return False
    stack = []
    expect = "root"
    while True:
        i = JSON_WS_RE.match(text, i).end()
        if i == n:
            if trailing_utf8:
                return False
            return bool(stack)
        ch = text[i]
        if expect == "done":
            return False
        if expect == "root":
            if ch == "{":
                stack.append("{")
                expect = "obj_key_or_end"
            elif ch == "[":
                stack.append("[")
                expect = "arr_val_or_end"
            else:
                return False
            i += 1
            continue
        if expect in ("obj_key_or_end", "obj_key"):
            if expect == "obj_key_or_end" and ch == "}":
                stack.pop()
                expect = "after_val" if stack else "done"
                i += 1
                continue
            if ch != '"':
                return False
            status, i = _scan_json_string_prefix(text, i)
            if status == "invalid":
                return False
            if status == "in_string":
                return True
            if status == "in_escape":
                return not trailing_utf8
            expect = "colon"
            continue
        if expect == "colon":
            if ch != ":":
                return False
            expect = "value"
            i += 1
            continue
        if expect == "after_val":
            if stack[-1] == "{":
                if ch == ",":
                    expect = "obj_key"
                    i += 1
                    continue
                if ch == "}":
                    stack.pop()
                    expect = "after_val" if stack else "done"
                    i += 1
                    continue
                return False
            if ch == ",":
                expect = "value"
                i += 1
                continue
            if ch == "]":
                stack.pop()
                expect = "after_val" if stack else "done"
                i += 1
                continue
            return False
        if expect == "arr_val_or_end" and ch == "]":
            stack.pop()
            expect = "after_val" if stack else "done"
            i += 1
            continue
        if ch == "{":
            stack.append("{")
            expect = "obj_key_or_end"
            i += 1
        elif ch == "[":
            stack.append("[")
            expect = "arr_val_or_end"
            i += 1
        elif ch == '"':
            status, i = _scan_json_string_prefix(text, i)
            if status == "invalid":
                return False
            if status == "in_string":
                return True
            if status == "in_escape":
                return not trailing_utf8
            expect = "after_val"
        elif ch == "-" or "0" <= ch <= "9":
            status, i = _scan_json_number_prefix(text, i)
            if status == "invalid":
                return False
            if status == "truncated":
                return not trailing_utf8
            expect = "after_val"
        elif ch in JSON_LITERALS:
            lit = JSON_LITERALS[ch]
            if text.startswith(lit, i):
                i += len(lit)
                expect = "after_val"
            elif lit.startswith(text[i:]):
                return not trailing_utf8
            else:
                return False
        else:
            return False


def classify_non_json_body(raw):
    """Classify a non-JSON HTTP response body into (kind, label).

    Categories and criteria (evaluated in order):
      1. empty (空响应): zero bytes or whitespace-only after optional UTF-8 BOM.
      2. html (HTML 页): after BOM/leading whitespace, does not start with '{'/'[',
         and either starts with a common HTML tag or contains an HTML document
         structure tag (<!doctype html>, <html, <head, <body, <title) in the first 1024 chars.
      3. truncated_json (半截 JSON): starts with '{' or '[' after optional BOM and
         RFC 8259 whitespace, and every consumed byte is a strict, non-complete,
         valid RFC 8259 JSON prefix that can be completed by appending bytes
         (trailing incomplete UTF-8 is accepted only inside an unescaped string
         with no prior syntax error).
      4. other (其他): all remaining non-JSON payloads.
    """
    if not raw:
        return "empty", "空响应"
    body = raw[3:] if raw.startswith(b"\xef\xbb\xbf") else raw
    if not body.strip():
        return "empty", "空响应"

    utf8_truncated_tail = False
    utf8_invalid = False
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError as err:
        if err.reason == "unexpected end of data" and err.end == len(body):
            utf8_truncated_tail = True
            text = body[:err.start].decode("utf-8")
        else:
            utf8_invalid = True
            text = body.decode("utf-8", errors="replace")

    stripped = text.lstrip()
    if not stripped:
        if not utf8_truncated_tail and not utf8_invalid:
            return "empty", "空响应"
        return "other", "其他"

    if stripped[0] not in "{[":
        head = stripped[:1024]
        if HTML_PREFIX_RE.match(head) or HTML_MARKER_RE.search(head):
            return "html", "HTML 页"
        return "other", "其他"

    if not utf8_invalid and _is_truncated_json_prefix(text, trailing_utf8=utf8_truncated_tail):
        return "truncated_json", "半截 JSON"
    return "other", "其他"


def format_non_json_error(status_code, raw, *, prefix="接口返回非 JSON 响应", extra_hint=""):
    kind, label = classify_non_json_body(raw)
    fact_segment = f"{prefix}（HTTP {status_code}，响应体特征：{label}）。"
    is_retry_candidate = status_code in TRANSIENT_NON_JSON_STATUSES
    if is_retry_candidate:
        if status_code == 200:
            attribution_segment = "响应可能为网关或上游异常所致，暂不能确定原因，不排除账号、参数或配置问题。"
            attribution = "non_json_http_200"
        else:
            attribution_segment = "可能为网关或上游异常。"
            attribution = "possible_gateway_or_upstream"
        advice_segment = (
            "操作建议：可按 1→5→10 分钟退避重试，最多等 30 分钟；"
            "重试期间不要重走授权、不要更换关键词乱试。"
        )
        exit_segment = (
            "若多次重试仍如此，再按账号／参数／配置方向排查，"
            "并附原始响应特征走反馈通道。"
        )
        body_msg = f"{attribution_segment}{advice_segment}{exit_segment}"
        attribution_certainty = "conditional"
    else:
        status_hint = HTTP_STATUS_SEMANTICS.get(status_code)
        if status_hint:
            body_msg = f"{status_hint}；因响应非 JSON，暂不能判断原因、不排除账号或参数问题。"
        else:
            body_msg = f"HTTP {status_code} 响应非 JSON，暂不能判断原因、不排除账号或参数问题。"
        attribution = "undetermined"
        attribution_certainty = "undetermined"

    message = f"{fact_segment}{body_msg}"
    if extra_hint:
        message += extra_hint
    details = {
        "http_status": status_code,
        "body_kind": kind,
        "body_kind_label": label,
        "body_bytes": len(raw),
        "attribution": attribution,
        "attribution_certainty": attribution_certainty,
        "retry_recommended": is_retry_candidate,
    }
    return message, details


class Client:
    def __init__(self, config, timeout=30):
        validate_connection(config)
        self.config = dict(config)
        self.timeout = timeout

    def prepare(self, endpoint, body, method="POST", authenticated=True):
        spec = endpoint_spec(endpoint, method)
        if not isinstance(body, dict):
            raise SkillError("请求体必须是 JSON 对象。")
        if authenticated and not self.config.get("token"):
            raise SkillError("未登录；请在用户本机完成登录。")
        headers = {"Content-Type": "application/json", "Accept": "application/json", "Accept-Encoding": "gzip"}
        if authenticated:
            if self.config.get("auth_method") == "browser":
                if time.time() >= self.config.get("expires_at", 0):
                    raise SkillError("网页授权已过期，请重新运行 login 完成授权。")
                if self.config.get("org_id") != self.config.get("authorized_workspace"):
                    raise SkillError("此凭据仅允许访问已授权工作区；切换工作区需重新网页授权。")
                headers["Authorization"] = "Bearer " + self.config["token"]
            else:
                headers["accesstoken"] = self.config["token"]
            if self.config.get("org_id"):
                headers["uid"] = self.config["org_id"]
        body = dict(body)
        # Mirror Web: postEnvelope adds host, fetchJson's raw callers own their body.
        inject_host = any(c["transport"] != "fetchJson" for c in spec["calls"])
        if inject_host:
            body["host"] = self.config["host"]
        elif "host" in body:
            body["host"] = self.config["host"]
        if method == "GET" and body:
            raise SkillError("此 GET 接口不接受 JSON 请求体。")
        if endpoint == "/refine/company-list" and "current" in body:
            current = body["current"]
            if type(current) is not int or not 1 <= current <= 10000:
                raise SkillError(f"{endpoint} 的 current 需要是 1–10000 的整数。")
        if "pageSize" in body:
            maximum = (10 if endpoint == "/refine/company-list"
                       else 50 if endpoint == "/mails-v2/stats/team-access-logs"
                       else 100)
            size = body["pageSize"]
            if type(size) is not int or not 1 <= size <= maximum:
                raise SkillError(f"{endpoint} 的 pageSize 需要是 1–{maximum} 的整数。")
        validate_sensitive_body(endpoint, body)
        url = self.config["base_url"].rstrip("/") + endpoint
        return url, body, headers

    def request(self, endpoint, body, method="POST", authenticated=True):
        url, body, headers = self.prepare(endpoint, body, method, authenticated)
        payload = json.dumps(body, ensure_ascii=False).encode() if method != "GET" else None
        status_code, raw = transport(url, payload, headers, method, self.timeout)
        try:
            envelope = json.loads(raw)
        except (ValueError, UnicodeError):
            extra = "若本次为写操作，请先查状态或读回核实后再决定是否重发，勿自动重放。" if method != "GET" else ""
            message, non_json_details = format_non_json_error(status_code, raw, extra_hint=extra)
            raise SkillError(message, details=non_json_details, uncertain=method != "GET")
        if not isinstance(envelope, dict):
            raise SkillError("响应不是 Web API 信封。", details=envelope, uncertain=method != "GET")
        secret_values = [self.config.get("token", ""), *secrets_in(body)]
        message = redact(str(envelope.get("message") or "请求失败"), secret_values)
        error_details = redact({"http_status": status_code, "response": envelope}, secret_values)
        if status_code in (401, 403) or (status_code == 203 and envelope.get("success") is False):
            raise SkillError(message, details=error_details)
        if type(envelope.get("success")) is not bool:
            raise SkillError("响应缺少明确的业务成功状态；请读回结果，不要重复提交。",
                             details=error_details, uncertain=method != "GET")
        if not 200 <= status_code < 300 or envelope.get("success") is not True:
            raise SkillError(message, details=error_details,
                             uncertain=status_code >= 500 and method != "GET")
        return envelope


STRICT_EMAIL_LOCAL = re.compile(r"[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+")
STRICT_DOMAIN_LABEL = re.compile(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?")


def is_strict_email_address(address):
    if not isinstance(address, str) or not address or len(address) > 254 or re.search(r"[\r\n\0\s]", address):
        return False
    parts = address.split("@")
    if len(parts) != 2:
        return False
    local, domain = parts
    if (not local or len(local) > 64 or local.startswith(".") or local.endswith(".")
            or ".." in local or not STRICT_EMAIL_LOCAL.fullmatch(local)):
        return False
    if not domain or len(domain) > 253:
        return False
    labels = domain.split(".")
    if len(labels) < 2 or any(not STRICT_DOMAIN_LABEL.fullmatch(label) for label in labels):
        return False
    tld = labels[-1]
    return len(tld) >= 2 and (bool(re.fullmatch(r"[a-zA-Z]+", tld)) or tld.lower().startswith("xn--"))


def valid_single_mail_address(raw):
    if not isinstance(raw, str):
        return False
    trimmed = raw.strip()
    if not trimmed or len(trimmed) > 320 or re.search(r"[\r\n\0]", trimmed):
        return False
    if "<" not in trimmed and ">" not in trimmed:
        return is_strict_email_address(trimmed)
    if not trimmed.endswith(">"):
        return False
    lt_index = trimmed.rfind("<")
    if lt_index < 0:
        return False
    address = trimmed[lt_index + 1:-1].strip()
    if not is_strict_email_address(address):
        return False
    raw_name = trimmed[:lt_index].strip()
    if not raw_name:
        return True
    if raw_name.startswith('"') and raw_name.endswith('"') and len(raw_name) >= 2:
        inner = raw_name[1:-1]
        unescaped = []
        i = 0
        while i < len(inner):
            ch = inner[i]
            if ch == "\\":
                if i + 1 >= len(inner):
                    return False
                i += 1
                unescaped.append(inner[i])
            elif ch == '"':
                return False
            else:
                unescaped.append(ch)
            i += 1
        name = "".join(unescaped).strip()
    elif re.search(r'[<>",;:]', raw_name):
        return False
    else:
        name = raw_name
    return len(name) <= 128


def validate_sensitive_body(endpoint, body):
    filters = body.get("filters")
    if isinstance(filters, list):
        for item in filters:
            if isinstance(item, dict) and "field" in item:
                raise SkillError("filters 条件严禁使用 field（应改用 property；即使与 property 混传也会被拦截），传 field 会被服务端静默忽略导致筛选失效。")
    if endpoint == "/refine/company-list":
        if isinstance(filters, list):
            for item in filters:
                if isinstance(item, dict) and item.get("property") == "company_code":
                    raise SkillError(
                        "/refine/company-list 不支持筛选字段 company_code，请改用 country_code（按国家/地区筛选）；"
                        "若需按领英公司码筛选请使用领英接口。"
                    )
    if endpoint == "/profile/inference-product-save":
        for req_key in ("product_zh", "product_en", "product_desc_zh"):
            val = body.get(req_key)
            if not isinstance(val, str) or not val.strip():
                raise SkillError(
                    "/profile/inference-product-save 服务端强制要求非空 product_zh、product_en 与 product_desc_zh，"
                    "可先调 /profile/inference-product-details 读取后再保存。"
                )
    if endpoint in {"/contacts/black/domains-update", "/contacts/black/domains-delete"}:
        select_keys = body.get("selectKeys")
        if isinstance(select_keys, list):
            for key in select_keys:
                if isinstance(key, str) and ("." in key or "@" in key):
                    raise SkillError(
                        "黑名单批量改删的 selectKeys 必须传记录 _id（从 /contacts/black/domains-list 获取），"
                        "传域名或邮箱字符串会触发服务端 500。"
                    )
    if endpoint == "/contacts/black/domain-save":
        rec_id = body.get("_id")
        if not isinstance(rec_id, str) or not rec_id.strip():
            raise SkillError(
                "/contacts/black/domain-save 仅用于按 _id 修改既有黑名单记录（缺 _id 会静默返回 success=true 但不建行）；"
                "新增域名/邮箱黑名单请改用 /contacts/black/domains-save（传 domains 数组）。"
            )
    if endpoint == "/mails/mails-address-black":
        bad_keys = [k for k in ("front", "selectAll", "selectTotal") if k in body]
        if bad_keys:
            raise SkillError(
                f"/mails/mails-address-black 必须使用 MailScope（ids/filter/owners/selectOption + blackAction/blackTypes/blackComment），"
                f"不得传入非契约字段 {', '.join(bad_keys)}。"
            )
        if body.get("blackAction") not in {"add", "delete"}:
            raise SkillError("/mails/mails-address-black 的 blackAction 必须为 'add' 或 'delete'。")
        ids = body.get("ids")
        if not isinstance(ids, list) or not ids or any(not isinstance(x, str) or not x.strip() for x in ids):
            raise SkillError("/mails/mails-address-black 必须传入非空字符串列表 ids（来自 /mails/mails-list）。")
    if endpoint == "/tasks/mass-count":
        if "mode" in body and not isinstance(body["mode"], str):
            raise SkillError("/tasks/mass-count 的 mode 必须是字符串（如 'view' 或 'filter'），不能传数字。")
    if endpoint == "/sequences/sequence-create":
        if "channel" in body and not isinstance(body["channel"], str):
            raise SkillError("/sequences/sequence-create 的 channel 必须是字符串（'system' 或 'self'），不能传数字。")
    if endpoint == "/sequences/contacts-status-change":
        cur, psize = body.get("current"), body.get("pageSize")
        if type(cur) is not int or cur < 1 or type(psize) is not int or not 1 <= psize <= 100:
            raise SkillError("/sequences/contacts-status-change 必须包含整数分页参数 current（>=1）与 pageSize（1–100），否则服务端返回 422。")
    if endpoint == "/tasks/mass/add":
        if not isinstance(body.get("sendAtOnce"), bool):
            raise SkillError("/tasks/mass/add 需要显式布尔值 sendAtOnce，区分立即群发和定时群发。")
        if body["sendAtOnce"] is False:
            start = body.get("timeStart")
            now = time.time() * 1000
            if isinstance(start, bool) or not isinstance(start, int) or not now + 1000 < start <= now + 90 * 86400000:
                raise SkillError(
                    "/tasks/mass/add 定时群发需要未来 90 天内的整数毫秒时间戳 timeStart"
                    "（严禁传 0 或过期时间，否则服务端会立即开始发送）。"
                )
        elif "timeStart" in body:
            start = body["timeStart"]
            if (isinstance(start, bool) or not isinstance(start, (int, float))
                    or (isinstance(start, float) and not math.isfinite(start)) or start != 0):
                raise SkillError("/tasks/mass/add 立即群发（sendAtOnce=true）时，不得传入 null、非零或无效的 timeStart（请传 0 或省略）。")
    if endpoint.startswith("/mails/mails-") and body.get("selectOption") == "all":
        filters = body.get("filter", {})
        if not isinstance(filters, dict) or not any(filters.get(k) for k in ("boxName", "tagsId", "keyword")):
            raise SkillError("邮件全选操作需要明确目录、标签或关键词范围。")
        if not body.get("ids"):
            raise SkillError("邮件全选仍需要当前页非空 ids；后端以 filter 和 owners 决定范围。")
    if endpoint == "/mails/sendmail-add":
        if any(not isinstance(body.get(k), str) or not body[k].strip() for k in ("maid", "sender", "to", "subject", "html")):
            raise SkillError("发送需要 maid、sender、逗号分隔的 to、主题和 HTML 正文。")
        if "data:image/" in body["html"] or "blob:" in body["html"]:
            raise SkillError("正文图片需要先上传成功，并替换为服务端返回的 URL。")
        if not re.sub(r"<[^>]*>|&nbsp;", "", body["html"]).strip() and not re.search(r"<img\b", body["html"], re.I):
            raise SkillError("邮件正文不能为空。")
        if "senderName" in body:
            sender_name = body["senderName"]
            if not isinstance(sender_name, str) or re.search(r"[\r\n\0]", sender_name) or len(sender_name.strip()) > 64:
                raise SkillError("senderName 需为不超过 64 字符的单行字符串，不能包含换行或空字符。")
        if "replyTo" in body:
            reply_to = body["replyTo"]
            if (not isinstance(reply_to, str) or re.search(r"[\r\n\0]", reply_to)
                    or (reply_to.strip() and not valid_single_mail_address(reply_to))):
                raise SkillError("replyTo 格式错误：需为单个回信邮箱（支持纯邮箱、<邮箱> 或「显示名 <邮箱>」），trim 后不超过 320 字符且不含换行或空字符。")
        if not isinstance(body.get("sendAtOnce"), bool):
            raise SkillError("需要明确 sendAtOnce，区分立即发送和定时发送。")
        if body["sendAtOnce"] is False:
            start = body.get("timeStart")
            now = time.time() * 1000
            if isinstance(start, bool) or not isinstance(start, (int, float)) or not now + 1000 < start <= now + 90 * 86400000:
                raise SkillError("定时发送需要未来 90 天内的毫秒时间戳 timeStart。")
    if endpoint.startswith("/mails-v2/") and "current" in body:
        raise SkillError(f"{endpoint} 使用 page（从 1 开始，/mails-v2/list 亦支持 cursor）分页，不得传旧版 current（否则会被服务端忽略并始终返回第 1 页）。")
    if endpoint == "/mails-v2/send":
        validate_mail_v2_send(body)
    if endpoint == "/mails-v2/action":
        validate_mail_v2_action(body)
    if endpoint == "/mails-v2/batch-job":
        validate_mail_v2_batch_job(body)


MAIL_V2_SEND_SOURCES = frozenset({"web_compose", "ai_api", "openapi_mcp", "ai_own", "campaign", "sequence"})
MAIL_V2_ACTIONS = frozenset({
    "mark_seen", "mark_unseen", "move", "move_to_trash", "delete_local",
    "tags", "set_tags", "add_tags", "remove_tags",
})
MAIL_V2_BATCH_ACTIONS = frozenset({
    "mark_seen", "mark_unseen", "move", "move_to_trash", "delete_local",
    "set_tags", "add_tags", "remove_tags",
})
MAIL_V2_SEND_JOB_ACTIVE = frozenset({"queued", "dispatching", "sending"})
MAIL_V2_SEND_JOB_TERMINAL = frozenset({"sent", "failed", "uncertain", "cancelled"})


def _non_empty_recipient_field(value):
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, list):
        return any(isinstance(x, str) and x.strip() for x in value)
    return False


def _parse_mail_v2_scheduled_at_ms(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        if value <= 0 or value > 10**15:
            return None
        return float(value)
    if isinstance(value, str):
        raw = value.strip()
        if not raw or len(raw) > 64:
            return None
        iso = raw[:-1] + "+00:00" if raw.endswith(("Z", "z")) else raw
        try:
            dt = datetime.datetime.fromisoformat(iso)
        except ValueError:
            return None
        return dt.timestamp() * 1000.0
    return None


def validate_mail_v2_send(body):
    maid = body.get("maid")
    if not isinstance(maid, str) or not maid.strip():
        raise SkillError("/mails-v2/send 需要非空字符串 maid（系统邮箱传 'system'，自有邮箱取 /mails-v2/accounts）。")
    to = body.get("to")
    if isinstance(to, str):
        if not to.strip():
            raise SkillError("/mails-v2/send 的 to 不能为空。")
    elif isinstance(to, list):
        if not to or any(not isinstance(x, str) or not x.strip() for x in to):
            raise SkillError("/mails-v2/send 的 to 数组必须为非空邮箱字符串列表。")
    else:
        raise SkillError("/mails-v2/send 的 to 必须为非空字符串或非空字符串数组。")
    if not isinstance(body.get("subject"), str) or not isinstance(body.get("html"), str):
        raise SkillError("/mails-v2/send 需要字符串类型 subject 与 html。")
    html = body["html"]
    if "data:image/" in html or "blob:" in html:
        raise SkillError("正文图片需要先上传成功，并替换为服务端返回的 URL。")
    overrides = body.get("separateOverrides")
    if isinstance(overrides, dict):
        for entry in overrides.values():
            if isinstance(entry, dict) and isinstance(entry.get("html"), str):
                if "data:image/" in entry["html"] or "blob:" in entry["html"]:
                    raise SkillError("separateOverrides 正文图片需要先上传成功，并替换为服务端返回的 URL。")
    has_html = bool(re.sub(r"<[^>]*>|&nbsp;", "", html).strip() or re.search(r"<img\b", html, re.I))
    has_text = isinstance(body.get("text"), str) and bool(body["text"].strip())
    if not has_html and not has_text and not (isinstance(overrides, dict) and overrides):
        raise SkillError("邮件正文不能为空。")
    if "senderName" in body:
        sender_name = body["senderName"]
        if not isinstance(sender_name, str) or re.search(r"[\r\n\0]", sender_name) or len(sender_name.strip()) > 128:
            raise SkillError("/mails-v2/send 的 senderName 需为不超过 128 字符的单行字符串，不能包含换行或空字符。")
    if "replyTo" in body:
        reply_to = body["replyTo"]
        if (not isinstance(reply_to, str) or re.search(r"[\r\n\0]", reply_to)
                or (reply_to.strip() and not valid_single_mail_address(reply_to))):
            raise SkillError("/mails-v2/send 的 replyTo 格式错误：需为单个回信邮箱（支持纯邮箱、<邮箱> 或「显示名 <邮箱>」），trim 后不超过 320 字符且不含换行或空字符。")
    if "sendSource" in body and body["sendSource"] not in MAIL_V2_SEND_SOURCES:
        raise SkillError(f"/mails-v2/send 的 sendSource 仅支持 {', '.join(sorted(MAIL_V2_SEND_SOURCES))}（AI 调用推荐 'ai_api'）。")
    if body.get("separate") is True:
        if _non_empty_recipient_field(body.get("cc")) or _non_empty_recipient_field(body.get("bcc")):
            raise SkillError("/mails-v2/send 分别发送（separate=true）与抄送 cc、密送 bcc 互斥，请先清空 cc 与 bcc。")
        if isinstance(to, list) and len(to) > 50:
            raise SkillError("/mails-v2/send 分别发送单次最多支持 50 位收件人，大批量发信请使用邮件营销任务。")
    if maid.strip() == "system" and isinstance(body.get("attachments"), list) and len(body["attachments"]) > 0:
        raise SkillError("系统邮箱在 /mails-v2/send 下暂不支持发送附件，请切换已绑定的自有邮箱发送。")
    if "scheduledAt" in body and body["scheduledAt"] != "":
        sched_ms = _parse_mail_v2_scheduled_at_ms(body["scheduledAt"])
        now_ms = time.time() * 1000.0
        if sched_ms is None or not math.isfinite(sched_ms) or sched_ms - now_ms < 60_000 or sched_ms - now_ms > 30 * 86_400_000:
            raise SkillError("/mails-v2/send 的 scheduledAt 需为未来 1 分钟至 30 天内的 ISO 8601 字符串或正整数毫秒时间戳。")


def validate_mail_v2_action(body):
    legacy_keys = [k for k in ("ids", "selectOption", "selectAll", "selectTotal") if k in body]
    if legacy_keys:
        raise SkillError(
            f"/mails-v2/action 使用 mailIds 数组（1–500 封），不得传入旧版 MailScope 字段 {', '.join(legacy_keys)}；"
            "按筛选条件大批量操作请使用 /mails-v2/batch-job。"
        )
    mail_ids = body.get("mailIds")
    if not isinstance(mail_ids, list) or not 1 <= len(mail_ids) <= 500 or any(not isinstance(x, str) or not x.strip() for x in mail_ids):
        raise SkillError("/mails-v2/action 必须传入 1–500 项非空字符串列表 mailIds。")
    action = body.get("action")
    if action not in MAIL_V2_ACTIONS:
        raise SkillError(f"/mails-v2/action 的 action 无效，支持：{', '.join(sorted(MAIL_V2_ACTIONS))}。")
    if action == "move" and (not isinstance(body.get("targetFolderId"), str) or not body["targetFolderId"].strip()):
        raise SkillError("/mails-v2/action 在 action='move' 时必须指定非空 targetFolderId。")


def validate_mail_v2_batch_job(body):
    legacy_keys = [k for k in ("ids", "selectOption", "selectAll", "selectTotal") if k in body]
    if legacy_keys:
        raise SkillError(
            f"/mails-v2/batch-job 按筛选字段（maid/folderId/boxName/tag/status/hasAttach）生效，不得传入旧版字段 {', '.join(legacy_keys)}。"
        )
    action = body.get("action")
    if action not in MAIL_V2_BATCH_ACTIONS:
        raise SkillError(f"/mails-v2/batch-job 的 action 无效，支持：{', '.join(sorted(MAIL_V2_BATCH_ACTIONS))}。")
    if action == "move" and (not isinstance(body.get("targetFolderId"), str) or not body["targetFolderId"].strip()):
        raise SkillError("/mails-v2/batch-job 在 action='move' 时必须指定非空 targetFolderId。")


def read_json(filename):
    return json.load(sys.stdin) if filename == "-" else json.loads(Path(filename).read_text(encoding="utf-8"))


def session_config(config, session):
    if not isinstance(session, dict):
        raise SkillError("会话必须是 JSON 对象。")
    # Accept Web auth response or an explicitly exported lfx.auth state.
    session = session.get("state", session.get("data", session))
    if not isinstance(session, dict):
        raise SkillError("会话内容无效。")
    token = session.get("accesstoken", session.get("token"))
    uid = session.get("orgId") or session.get("uid")
    if not isinstance(token, str) or not token.strip() or not isinstance(uid, str) or not uid.strip():
        raise SkillError("会话缺少 accesstoken/token 或 orgId/uid；不能猜测工作区。")
    updated = {k: v for k, v in config.items() if k not in {"auth_method", "authorized_workspace", "expires_at", "pending_authorization"}}
    return {**updated, "token": token, "org_id": uid}


OAUTH_CLIENT = "laifaxin"
OAUTH_PATHS = {"/oauth/device/code", "/oauth/token", "/oauth/device/cancel", "/oauth/revoke"}


def retry_after_seconds(value):
    if not isinstance(value, str):
        return 0
    try:
        seconds = int(value) if value.strip().isdigit() else email.utils.parsedate_to_datetime(value).timestamp() - time.time()
        return max(0, math.ceil(seconds))
    except (ValueError, TypeError, OverflowError):
        return 0


def temporary_authorization_error(error):
    details = error.details if isinstance(error.details, dict) else {}
    return (details.get("code") in {"temporarily_unavailable", "network_error", "rate_limited", "slow_down"}
            or details.get("http_status") == 429 or details.get("http_status", 0) >= 500)


def oauth_request(config, endpoint, body, timeout=30):
    if endpoint not in OAUTH_PATHS:
        raise SkillError("未知的授权接口。")
    payload = urllib.parse.urlencode({**body, "client_id": OAUTH_CLIENT}).encode()
    headers = {}
    status, raw = transport(config["base_url"].rstrip("/") + endpoint, payload,
                            {"Content-Type": "application/x-www-form-urlencoded", "Accept": "application/json"},
                            timeout=timeout, response_headers=headers)
    details = {"http_status": status, "retry_after": retry_after_seconds(headers.get("retry-after"))}
    if status == 404:
        raise SkillError("此站点尚未部署应用网页授权接口，请联系管理员部署后再连接。")
    try:
        result = json.loads(raw)
    except (ValueError, UnicodeError):
        message, non_json_details = format_non_json_error(
            status, raw, prefix="授权接口返回非 JSON 响应",
            extra_hint="请在网页核对已授权应用后再继续或重新连接。",
        )
        raise SkillError(message, details={**details, **non_json_details}, uncertain=True)
    if not isinstance(result, dict):
        raise SkillError("授权接口响应无效。", details=details, uncertain=True)
    if not 200 <= status < 300 or "error" in result or result.get("success") is False:
        code = result.get("error") or result.get("code")
        if not code:
            code = "rate_limited" if status == 429 or (status == 200 and result.get("success") is False) else "server_error"
        message = redact(str(result.get("error_description") or result.get("message") or "网页授权失败"), secrets_in(body))
        raise SkillError(message, details={**details, "code": code}, uncertain=status >= 500)
    if endpoint in {"/oauth/revoke", "/oauth/device/cancel"} and result != {}:
        raise SkillError("服务器未明确确认撤销或取消结果，本机凭据已保留，请稍后核对。", uncertain=True)
    return result


def retry_authorization_cleanup(config, endpoint, body, timeout=30):
    # Only cancellation/revocation are idempotent here. Never retry device creation or business writes.
    if endpoint not in {"/oauth/device/cancel", "/oauth/revoke"}:
        raise SkillError("此授权操作不能自动重试。")
    deadline, delay = time.monotonic() + 30, 5
    while True:
        try:
            return oauth_request(config, endpoint, body, min(timeout, max(0.1, deadline - time.monotonic())))
        except SkillError as error:
            if not temporary_authorization_error(error):
                raise
            wait = max(delay, (error.details or {}).get("retry_after", 0))
            if time.monotonic() + wait >= deadline:
                raise
            time.sleep(wait)
            delay = min(delay * 2, 60)


def clear_pending(args, config):
    updated = dict(config)
    updated.pop("pending_authorization", None)
    save_profile(args.profile, updated)
    return updated


def browser_login(args, config):
    if args.no_wait and args.resume:
        raise SkillError("--no-wait 与 --resume 不能同时使用。")
    pending = config.get("pending_authorization")
    if pending and pending.get("client_id") != OAUTH_CLIENT:
        config = clear_pending(args, config)
        pending = None
        if args.resume:
            raise SkillError("来发信开放服务已升级，请运行 login 重新授权；旧请求不能继续，请在网页撤销旧授权记录。")
    if not args.resume:
        if pending and pending.get("expires_at", 0) > time.time():
            try:
                retry_authorization_cleanup(config, "/oauth/device/cancel", {"device_code": pending["device_code"]}, args.timeout)
            except SkillError as error:
                if not isinstance(error.details, dict) or error.details.get("code") not in {"expired_token", "invalid_grant", "access_denied"}:
                    raise
        result = oauth_request(config, "/oauth/device/code", {"scope": "laifaxin.web"}, args.timeout)
        code, device = result.get("user_code"), result.get("device_code")
        lifetime, interval = result.get("expires_in"), result.get("interval", 5)
        if (not isinstance(code, str) or not re.fullmatch(r"[BCDFGHJKLMNPQRSTVWXZ]{5}-[BCDFGHJKLMNPQRSTVWXZ]{5}", code)
                or not isinstance(device, str) or not re.fullmatch(r"[a-f0-9]{64}", device)
                or type(lifetime) is not int or not 0 < lifetime <= 1800
                or type(interval) is not int or not 1 <= interval <= 60):
            raise SkillError("授权接口返回的凭据或有效期无效。")
        expected_uri = f"{web_origin(config)}/authorize"
        uri = result.get("verification_uri")
        if uri != expected_uri:
            raise SkillError("授权页面与配置的来发信站点不一致，请核对连接设置。")
        url = result.get("verification_uri_complete")
        if url is None:
            url = uri  # Older servers may only supply the manual entry page.
        else:
            try:
                if not isinstance(url, str) or any(char.isspace() or ord(char) < 32 for char in url):
                    raise ValueError()
                parsed = urllib.parse.urlsplit(url)
                if (urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "", "")) != uri
                        or parsed.fragment
                        or urllib.parse.parse_qs(parsed.query, keep_blank_values=True, strict_parsing=True) != {"user_code": [code]}):
                    raise ValueError()
            except ValueError:
                raise SkillError("一键授权链接与配置站点或本次授权码不一致，请重新连接。")
        pending = {"client_id": OAUTH_CLIENT, "device_code": device, "user_code": code, "url": url, "verification_uri": uri,
                   "expires_at": time.time() + lifetime,
                   "interval": interval, "next_poll_at": time.time() + interval}
        config = {**config, "pending_authorization": pending}
        save_profile(args.profile, config)
        if args.no_wait:
            if not args.no_browser:
                import webbrowser
                webbrowser.open(url)
            return {
                "state": "pending",
                "url": url,
                "user_code": code,
                "verification_uri": uri,
                "application": "来发信开放服务",
                "retry_in": interval,
                "expires_at": pending["expires_at"],
                "message": "已发起网页授权（未等待轮询），当前处于待确认状态、尚未连接。需在网页打开授权链接，核对网页与此处授权码一致，选择工作区并确认；网页确认完成后，凭据领取由 --resume 选项继续处理。",
            }
        emit({"state": "authorization_required", "url": url, "user_code": code, "verification_uri": uri,
              "application": "来发信开放服务",
              "message": "请打开授权链接，核对网页与此处授权码一致，再选择工作区并确认。链接无法使用时，打开 verification_uri 手动输入授权码。"})
        sys.stdout.flush()
        if not args.no_browser:
            import webbrowser
            webbrowser.open(url)
    if not isinstance(pending, dict):
        raise SkillError("没有等待确认的授权请求，请先运行 login。")
    deadline = time.monotonic() + args.wait
    while True:
        if time.time() >= pending["expires_at"]:
            clear_pending(args, config)
            raise SkillError("授权请求已过期，请重新运行 login。")
        delay = max(0, pending["next_poll_at"] - time.time())
        remaining = deadline - time.monotonic()
        if remaining <= delay:
            return {"state": "pending", "url": pending["url"], "user_code": pending["user_code"],
                    "verification_uri": pending.get("verification_uri", f"{web_origin(config)}/authorize"),
                    "retry_in": math.ceil(delay), **pending.get("notice", {}),
                    "message": pending.get("notice", {}).get("message", "仍在等待网页授权。确认后运行 login --resume 继续；尚未连接。")}
        time.sleep(min(delay, max(0, pending["expires_at"] - time.time())))
        if time.time() >= pending["expires_at"]:
            continue
        try:
            result = oauth_request(config, "/oauth/token", {"device_code": pending["device_code"],
                "grant_type": "urn:ietf:params:oauth:grant-type:device_code"},
                min(args.timeout, max(0.1, deadline - time.monotonic()), max(0.1, pending["expires_at"] - time.time())))
        except SkillError as error:
            code = error.details.get("code") if isinstance(error.details, dict) else None
            if code in {"authorization_pending", "slow_down", "grant_limit_reached"} or temporary_authorization_error(error):
                if code == "slow_down":
                    pending["interval"] += 5
                if code in {"authorization_pending", "slow_down", "grant_limit_reached"}:
                    pending.pop("backoff", None)
                else:
                    pending["backoff"] = min(60, max(pending["interval"], pending.get("backoff", 0)) * 2)
                wait = max(pending["interval"], pending.get("backoff", 0), (error.details or {}).get("retry_after", 0))
                pending["next_poll_at"] = time.time() + wait
                if code == "authorization_pending":
                    pending.pop("notice", None)
                else:
                    notice = {"error_code": code or "temporarily_unavailable",
                              "message": f"{error}；正在等待重试，尚未连接。可运行 login --resume 继续。"}
                    if code == "grant_limit_reached":
                        notice["manage_url"] = f"{web_origin(config)}/account/authorized-apps"
                        notice["message"] = f"{error}。请在授权所属站点撤销旧授权，释放名额后运行 login --resume 继续；尚未连接。"
                    if pending.get("notice") != notice:
                        emit({"state": "pending", "retry_in": math.ceil(wait), **notice})
                        sys.stdout.flush()
                    pending["notice"] = notice
                save_profile(args.profile, config)
                continue
            if code in {"access_denied", "expired_token", "invalid_grant", "invalid_client", "invalid_scope", "invalid_request", "unsupported_grant_type"}:
                clear_pending(args, config)
            raise
        token, workspace = result.get("access_token"), result.get("workspace_id")
        lifetime = result.get("expires_in")
        # Treat access tokens as opaque header-safe strings, not a particular prefix/length.
        if (not isinstance(token, str) or not re.fullmatch(r"[\x21-\x7e]{1,4096}", token)
                or result.get("token_type") != "Bearer" or result.get("scope") != "laifaxin.web"
                or not isinstance(workspace, str) or not workspace.strip()
                or type(lifetime) is not int or not 0 < lifetime <= 30 * 86400):
            raise SkillError("授权结果缺少有效凭据、工作区或有效期；请在网页检查授权记录。", uncertain=True)
        updated = {**config, "token": token, "org_id": workspace, "auth_method": "browser", "oauth_client_id": OAUTH_CLIENT,
                   "authorized_workspace": workspace, "expires_at": time.time() + lifetime}
        updated.pop("pending_authorization", None)
        # Verify that the business API accepts this grant before reporting connected.
        try:
            Client(updated, args.timeout).request("/account/current", {})
        except SkillError:
            try:
                retry_authorization_cleanup(config, "/oauth/revoke", {"token": token}, args.timeout)
            except SkillError:
                pass
            clear_pending(args, config)
            raise
        save_profile(args.profile, updated)
        return {"success": True, "profile": args.profile, "workspace": workspace,
                "expires_at": updated["expires_at"], "message": "已通过网页授权连接来发信开放服务。"}


def disconnect(args, config):
    if config.get("auth_method") == "browser" and config.get("token"):
        retry_authorization_cleanup(config, "/oauth/revoke", {"token": config["token"]}, args.timeout)
    pending = config.get("pending_authorization")
    if pending and pending.get("expires_at", 0) > time.time():
        try:
            retry_authorization_cleanup(config, "/oauth/device/cancel", {"device_code": pending["device_code"]}, args.timeout)
        except SkillError as error:
            if not isinstance(error.details, dict) or error.details.get("code") not in {"expired_token", "invalid_grant", "access_denied"}:
                raise
    updated = {k: v for k, v in config.items() if k not in {"pending_authorization", "auth_method", "authorized_workspace", "expires_at"}}
    save_profile(args.profile, {**updated, "token": "", "org_id": ""})
    return {"success": True, "message": "已断开连接并清除本机会话；网页授权凭据已撤销。" if config.get("auth_method") == "browser" else "已清除本机会话。"}


def login(args, config):
    if args.method == "browser":
        return browser_login(args, config)
    if not sys.stdin.isatty():
        raise SkillError("登录需要用户在本机交互式终端输入；不要将密码或验证码写入聊天或命令参数。")
    if args.method == "password":
        body = {"username": input("账号：").strip(), "password": getpass.getpass("密码：")}
        endpoint = "/user/login"
    else:
        body = {"email": input("邮箱：").strip().lower()}
        client = Client(config)
        client.request("/user/login/email-captcha", body, authenticated=False)
        body["captcha"] = getpass.getpass("邮箱验证码：").strip()
        endpoint = "/user/login/by-email"
    response = Client(config).request(endpoint, body, authenticated=False)
    updated = session_config(config, response)
    Client(updated).request("/account/current", {})
    save_profile(args.profile, updated)
    return {"success": True, "profile": args.profile, "workspace": updated["org_id"]}


def valid_send_status(data):
    if not isinstance(data, dict) or data.get("status") not in ("", "running", "finished"):
        return False
    values = [data.get(key) for key in ("total", "finished", "success", "failed")]
    if any(type(n) is not int or n < 0 for n in values):
        return False
    total, finished, succeeded, failed = values
    results = data.get("results")
    return (total > 0 and finished == succeeded + failed and finished <= total
            and (data["status"] != "finished" or finished == total)
            and isinstance(results, list) and len(results) == finished
            and all(isinstance(r, dict) and isinstance(r.get("to"), str)
                    and type(r.get("success")) is bool
                    and (r.get("message") is None or isinstance(r["message"], str)) for r in results)
            and sum(r["success"] for r in results) == succeeded)


def wait_send(client, send_id, wait, interval):
    deadline = time.monotonic() + wait
    while True:
        response = client.request("/mails/sendmail-status", {"sendId": send_id})
        data = response.get("data")
        if not valid_send_status(data):
            raise SkillError("发送状态缺失或不完整，不能确认发送成功；保留 sendId，勿重新发送。",
                             details={"sendId": send_id, "response": response}, uncertain=True)
        if data["status"] == "finished":
            return {"success": data["failed"] == 0, "sendId": send_id,
                    "state": "finished", "data": data}
        if time.monotonic() >= deadline:
            return {"success": True, "sendId": send_id, "state": "pending", "data": data}
        time.sleep(min(interval, max(0, deadline - time.monotonic())))


def wait_send_job(client, job_id, wait, interval):
    deadline = time.monotonic() + wait
    while True:
        response = client.request("/mails-v2/send-job-status", {"jobId": job_id})
        data = response.get("data")
        status = data.get("status") if isinstance(data, dict) else None
        if status not in MAIL_V2_SEND_JOB_ACTIVE and status not in MAIL_V2_SEND_JOB_TERMINAL:
            raise SkillError("新邮件发信任务状态缺失或不完整，不能确认发送结果；保留 jobId，勿重新发送。",
                             details={"jobId": job_id, "response": response}, uncertain=True)
        if status in MAIL_V2_SEND_JOB_TERMINAL:
            out = {"success": status == "sent", "jobId": job_id, "state": status, "data": data}
            if status == "uncertain":
                out["outcome_unknown"] = True
            return out
        if time.monotonic() >= deadline:
            return {"success": True, "jobId": job_id, "state": "pending", "data": data}
        time.sleep(min(interval, max(0, deadline - time.monotonic())))


def upload_file(client, filename, kind):
    file = Path(filename)
    size = file.stat().st_size
    if not file.is_file() or size >= 10 * 1024 * 1024:
        raise SkillError("文件必须小于 10MB。")
    extension = file.name.rsplit(".", 1)[-1].lower()
    if extension in {"exe", "bat", "cmd", "com", "scr", "msi", "dll", "sh"}:
        raise SkillError("此文件类型不允许上传。")
    auth = client.request("/file/get-auth", {"type": kind}).get("data")
    required = ("SecurityToken", "AccessKeyId", "AccessKeySecret", "bucket", "region", "dirName", "id", "uid")
    if not isinstance(auth, dict) or any(not isinstance(auth.get(k), str) or not auth[k] for k in required):
        raise SkillError("后端未返回完整上传凭证。")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,61}[a-z0-9]", auth["bucket"]):
        raise SkillError("上传存储桶格式无效。")
    if any("\n" in auth[k] or "\r" in auth[k] for k in required):
        raise SkillError("上传凭证字段格式无效。")
    if any(".." in auth[k].split("/") for k in ("dirName", "id")):
        raise SkillError("上传路径无效。")
    key = (f"{kind}/{auth['dirName']}/{auth['id']}/{file.name}" if kind == "att" else
           f"{kind}/{auth['dirName']}/{auth['id']}_{int(time.time() * 1000)}.{extension}")
    mime = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
    date = email.utils.formatdate(usegmt=True)
    canonical_headers = f"x-oss-date:{date}\nx-oss-security-token:{auth['SecurityToken']}\n"
    to_sign = f"PUT\n\n{mime}\n{date}\n{canonical_headers}/{auth['bucket']}/{key}"
    signature = base64.b64encode(hmac.new(auth["AccessKeySecret"].encode(), to_sign.encode(), hashlib.sha1).digest()).decode()
    headers = {"Content-Type": mime, "x-oss-date": date, "x-oss-security-token": auth["SecurityToken"],
               "Authorization": f"OSS {auth['AccessKeyId']}:{signature}"}
    if kind == "att":
        headers.update({"Content-Disposition": "attachment", "Cache-Control": "no-cache"})
    origin = f"https://{auth['bucket']}.oss-accelerate.aliyuncs.com"
    encoded = urllib.parse.quote(key, safe="/")
    status_code, raw = transport(origin + "/" + encoded, file.read_bytes(), headers, "PUT", client.timeout)
    if not 200 <= status_code < 300:
        try:
            message = ET.fromstring(raw).findtext("Message") or "文件上传失败"
        except ET.ParseError:
            message = f"文件上传失败（HTTP {status_code}）"
        raise SkillError(redact(message, secrets_in(auth)))
    base = auth.get("webSite") or origin
    parsed = urllib.parse.urlsplit(base)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise SkillError("文件已上传，但下载域名无效，尚未登记；不要将它附加到邮件。")
    result = client.request("/file/save-log", {
        "iid": auth["id"], "id": auth["id"], "name": file.name,
        "url": base.rstrip("/") + "/" + encoded, "filePath": key,
        "bucket": auth["bucket"], "region": auth["region"],
        "filename": f"{auth['id']}.{extension}", "dirName": auth["dirName"],
        "uid": auth["uid"], "fileType": mime, "type": kind, "size": size,
    })
    if (not isinstance(result.get("data"), dict) or not isinstance(result["data"].get("url"), str)
            or not result["data"]["url"].strip()):
        raise SkillError("文件上传后登记结果不完整，不可用于发送。")
    return result


def run(args):
    if args.command == "catalog":
        catalog = load_catalog()
        matches = [e for e in catalog["endpoints"] if args.query.lower() in
                   (e["path"] + " " + " ".join(c["name"] + " " + c["file"] for c in e["calls"])).lower()]
        return {"count": len(matches), "endpoints": [
            {"path": e["path"], "method": e["method"], "operations": sorted({c["name"] for c in e["calls"]})} for e in matches]}
    if args.command == "describe":
        return endpoint_spec(args.endpoint, args.method)
    if args.command == "source":
        if args.file not in load_catalog()["sources"]:
            raise SkillError("请选择接口描述中的随包契约文件。")
        source = (SKILL / "references/contracts" / args.file).read_text(encoding="utf-8")
        return {"file": args.file, "source": source}
    if args.command == "configure":
        base_url = args.base_url.rstrip("/")
        origin = args.web_origin
        host = args.host if args.host is not None else urllib.parse.urlsplit(origin or base_url).netloc
        config = {"base_url": base_url, "host": host, "token": "", "org_id": ""}
        if origin is not None:
            config["web_origin"] = origin.removesuffix("/")
        p = profile_path(args.profile)
        if p.exists():
            raise SkillError("该连接已存在。请使用新 profile，或先 logout 后由用户移除旧配置。")
        save_profile(args.profile, config)
        return {"success": True, "profile": args.profile, "base_url": base_url, "host": host, "web_origin": web_origin(config)}
    config = load_profile(args.profile)
    client = Client(config, args.timeout)
    if args.command == "login":
        return login(args, config)
    if args.command == "import-session":
        updated = session_config(config, read_json(args.file))
        Client(updated).request("/account/current", {})
        save_profile(args.profile, updated)
        return {"success": True, "profile": args.profile, "workspace": updated["org_id"]}
    if args.command == "logout":
        return disconnect(args, config)
    if args.command == "status":
        status_out = {
            "profile": args.profile,
            "base_url": config["base_url"],
            "host": config["host"],
            "workspace": config.get("org_id"),
            "auth_method": config.get("auth_method"),
            "account": client.request("/account/current", {}).get("data"),
        }
        if config.get("authorized_workspace") is not None:
            status_out["authorized_workspace"] = config.get("authorized_workspace")
        if config.get("expires_at") is not None:
            status_out["expires_at"] = config.get("expires_at")
        return status_out
    if args.command == "workspaces":
        return client.request("/enterprise/my-organies", {})
    if args.command == "workspace":
        if config.get("auth_method") == "browser" and args.uid != config.get("authorized_workspace"):
            raise SkillError("此授权绑定一个工作区。请重新运行 login，并在网页选择目标工作区。")
        rows = client.request("/enterprise/my-organies", {}).get("data")
        item = next((r for r in rows if isinstance(r, dict) and r.get("uid") == args.uid), None) if isinstance(rows, list) else None
        if not item or item.get("status", "ok") != "ok":
            raise SkillError("工作区不存在或当前成员状态不允许使用。")
        updated = {**config, "org_id": args.uid}
        account = Client(updated).request("/account/current", {}).get("data")
        save_profile(args.profile, updated)
        return {"success": True, "workspace": args.uid, "account": account,
                "message": "仅切换本 Skill 工作区，未改网页默认工作区。"}
    if args.command == "request":
        body = read_json(args.body_file) if args.body_file else {}
        url, prepared, headers = client.prepare(args.endpoint, body, args.method)
        if not args.execute:
            return {"dry_run": True, "url": url, "method": args.method,
                    "workspace": config.get("org_id"), "body": prepared}
        return redact(client.request(args.endpoint, body, args.method), secrets_in(body))
    if args.command == "send-status":
        return wait_send(client, args.send_id, args.wait, args.interval)
    if args.command == "send-job-status":
        return wait_send_job(client, args.job_id, args.wait, args.interval)
    if args.command == "upload":
        return upload_file(client, args.file, args.kind)
    raise SkillError("未知命令")


def positive_timeout(value):
    n = float(value)
    if not 0 < n <= 60:
        raise argparse.ArgumentTypeError("值需要大于 0 且不超过 60 秒")
    return n


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profile", default="default")
    p.add_argument("--timeout", type=positive_timeout, default=30)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("catalog").add_argument("query", nargs="?", default="")
    describe = sub.add_parser("describe")
    describe.add_argument("endpoint")
    describe.add_argument("--method", choices=["POST", "GET"], default="POST")
    sub.add_parser("source").add_argument("file")
    conf = sub.add_parser("configure")
    conf.add_argument("--base-url", default=DEFAULT_BASE_URL, help=f"API base URL (default: {DEFAULT_BASE_URL})")
    conf.add_argument("--host", help="Web host, including port if present")
    conf.add_argument("--web-origin", help="Origin of the Web authorization page, including scheme and port")
    auth = sub.add_parser("login")
    auth.add_argument("--method", choices=["browser", "password", "email"], default="browser")
    auth.add_argument("--resume", action="store_true", help="Continue the pending browser authorization")
    auth.add_argument("--no-browser", action="store_true", help="Print the authorization URL without opening a browser")
    auth.add_argument("--no-wait", action="store_true", help="Initiate browser authorization and return pending without polling")
    auth.add_argument("--wait", type=positive_timeout, default=30)
    sub.add_parser("import-session").add_argument("--file", required=True)
    for name in ("logout", "status", "workspaces"):
        sub.add_parser(name)
    sub.add_parser("workspace").add_argument("uid")
    req = sub.add_parser("request")
    req.add_argument("endpoint")
    req.add_argument("--method", choices=["POST", "GET"], default="POST")
    req.add_argument("--body-file", help="UTF-8 JSON file, or - for stdin")
    req.add_argument("--execute", action="store_true", help="Actually call the API; otherwise preview only")
    poll = sub.add_parser("send-status")
    poll.add_argument("send_id")
    poll.add_argument("--wait", type=positive_timeout, default=30)
    poll.add_argument("--interval", type=positive_timeout, default=2)
    poll_v2 = sub.add_parser("send-job-status")
    poll_v2.add_argument("job_id")
    poll_v2.add_argument("--wait", type=positive_timeout, default=30)
    poll_v2.add_argument("--interval", type=positive_timeout, default=2)
    upload = sub.add_parser("upload")
    upload.add_argument("file")
    upload.add_argument("--kind", choices=["store", "att", "img", "avatar", "id"], required=True)
    return p


def main():
    args = parser().parse_args()
    secrets = []
    try:
        if args.command not in {"configure", "catalog", "describe", "source"}:
            secrets.extend(secrets_in(load_profile(args.profile)))
        result = run(args)
        emit(result, secrets)
        return 2 if isinstance(result, dict) and result.get("success") is False else 0
    except SkillError as error:
        emit({"success": False, "message": str(error), "details": error.details,
              "outcome_unknown": error.uncertain}, secrets)
        return 2
    except (OSError, ValueError, KeyError) as error:
        # Do not include raw parse errors: they can contain credential input.
        emit({"success": False, "message": f"本机配置或输入文件无效（{type(error).__name__}）。"})
        return 2
    except KeyboardInterrupt:
        emit({"success": False, "message": "已停止；若写请求已经提交，请先核对其结果。"})
        return 130


if __name__ == "__main__":
    sys.exit(main())
