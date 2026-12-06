#!/usr/bin/env python3
"""登记面保鲜工具：重算单文件客户端的 SHA-256 与字节数，同步写入两面登记。

用法：tools/update-client-registry.py <三段版本号，如 6.1.48 或 v6.1.48>

两面登记：
  - 仓内登记文件 docs/client-registry.md（恰一个登记代码块，块内五行 key: value）
  - 接入站登记页 site/client-registry.html（五个 id 元素 + 页脚内 Skill 版本槽位）

纪律：
  - repo、file 两项为约定常量，两面都只断言等于常量、绝不改写；常量不符即报错；
  - 只改 version、sha256、bytes 三个值与页脚槽位，不动两面任何正文；重复运行结果
    一致（幂等）；
  - 整个读取→生成→落盘→回滚事务持进程间互斥锁（fcntl.flock，锁文件在系统临时
    目录按仓路径区分），并发运行串行化；
  - 替换按解析出的元素内容区间定位（不用正则扫全文），注释等非元素位置永不
    被命中、目标区间之外字节逐字不动；生成后对新内容整体重新解析复验，不符
    即不落盘；
  - 先在内存中完整生成两面新内容，再以临时文件（名字带进程号）＋改名逐面落盘；
    第二面落盘失败时回滚第一面。回滚本身再失败或进程被强杀于两次改名之间，仍可能
    留下不一致——该残余由收尾校验第 6 步（对发布提交）与关单前线上对账兜底拦截，
    不会带病发布完成。
"""
from __future__ import annotations

import fcntl
import hashlib
import os
import re
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

EXPECTED_REPO = "tony-apan/laifaxin-agent"
EXPECTED_FILE = "laifaxin/scripts/laifaxin.py"
KEYS = ("repo", "file", "version", "sha256", "bytes")
IDS = {
    "repo": "reg-repo",
    "file": "reg-file",
    "version": "reg-version",
    "sha256": "reg-sha256",
    "bytes": "reg-bytes",
}
KEY_LINE = re.compile(r"^(repo|file|version|sha256|bytes): (.*)$")


def fail(msg: str) -> "SystemExit":
    print(f"FAIL: {msg}")
    return SystemExit(1)


def _core(line: str) -> str:
    """去掉单个行尾 CR（CRLF 文件按 \\n 切分后行尾残留），供围栏/key 行匹配与取值。"""
    return line[:-1] if line.endswith("\r") else line


def _is_fence(text_line: str) -> bool:
    """围栏行判定：至多 3 个前导空格后以 ``` 起头（4+ 空格缩进是缩进代码块、不是围栏）。"""
    s = text_line.lstrip(" ")
    return len(text_line) - len(s) <= 3 and s.startswith("```")


def _visible_lines(lines: list[str]) -> list[str]:
    """逐行剥离 HTML 注释段，返回与原文同下标的可见文本行。

    注释态可跨行；围栏内不进入注释态（围栏内容按字面）。被注释整块包住的
    围栏与 key 行在可见文本中不存在，不会被认作登记块。
    """
    visible: list[str] = []
    in_fence = False
    in_comment = False
    for line in lines:
        core = _core(line)
        if in_fence:
            visible.append(core)
            if _is_fence(core):
                in_fence = False
            continue
        if not in_comment and _is_fence(core):
            # 只有原始行本身是围栏行才许开围栏（注释块所在行的行尾反引号不开围栏）
            visible.append(core)
            in_fence = True
            continue
        out: list[str] = []
        i = 0
        while i < len(core):
            if in_comment:
                j = core.find("-->", i)
                if j < 0:
                    i = len(core)
                else:
                    in_comment = False
                    i = j + 3
            else:
                j = core.find("<!--", i)
                if j < 0:
                    out.append(core[i:])
                    i = len(core)
                else:
                    out.append(core[i:j])
                    in_comment = True
                    i = j + 4
        vis = "".join(out)
        if _is_fence(vis):
            # 注释剥离拼出的伪围栏行：中和为缩进文本，不许开启围栏
            vis = "    " + vis
        visible.append(vis)
    return visible


def registry_block_lines(lines: list[str]) -> tuple[int, int]:
    """定位登记代码块：返回块内首末行下标（不含围栏行）。

    恰一个含 key 行的代码块才合法；块外不得出现 key 行。匹配一律在剥离
    HTML 注释后的可见文本上进行（下标与原文一致）。
    """
    vis = _visible_lines(lines)
    blocks: list[tuple[int, int]] = []
    in_fence = False
    start = 0
    for i, line in enumerate(vis):
        if _is_fence(line):
            if in_fence:
                blocks.append((start, i - 1))
                in_fence = False
            else:
                in_fence = True
                start = i + 1
    if in_fence:
        raise ValueError("登记文件存在未闭合的代码围栏")
    reg_blocks = [
        (a, b) for (a, b) in blocks
        if any(KEY_LINE.match(vis[j]) for j in range(a, b + 1))
    ]
    if len(reg_blocks) != 1:
        raise ValueError(f"登记文件含 key 行的代码块有 {len(reg_blocks)} 个（须恰 1 个）")
    a, b = reg_blocks[0]
    for i, line in enumerate(vis):
        if KEY_LINE.match(line) and not (a <= i <= b):
            raise ValueError(f"登记文件第 {i + 1} 行 key 行出现在登记块之外")
    return a, b


def parse_registry_md(text: str) -> dict[str, tuple[str, int]]:
    """返回 {key: (value, line_index)}；块内每 key 恰一次、值无首尾空白。"""
    lines = text.split("\n")
    a, b = registry_block_lines(lines)
    vis = _visible_lines(lines)
    found: dict[str, tuple[str, int]] = {}
    for i in range(a, b + 1):
        m = KEY_LINE.match(vis[i])
        if m:
            key, value = m.group(1), m.group(2)
            if value != value.strip():
                raise ValueError(f"登记文件 key {key} 的值带首尾空白（须规范形）")
            if key in found:
                raise ValueError(f"登记文件 key {key} 在登记块内重复出现")
            found[key] = (value, i)
    missing = [k for k in KEYS if k not in found]
    if missing:
        raise ValueError(f"登记文件登记块缺少 key: {missing}")
    return found


def update_registry_md(text: str, values: dict[str, str]) -> str:
    found = parse_registry_md(text)
    if found["repo"][0] != EXPECTED_REPO:
        raise ValueError(f"登记文件 repo 常量不符: {found['repo'][0]!r}")
    if found["file"][0] != EXPECTED_FILE:
        raise ValueError(f"登记文件 file 常量不符: {found['file'][0]!r}")
    lines = text.split("\n")
    vis = _visible_lines(lines)
    for key in ("version", "sha256", "bytes"):
        idx = found[key][1]
        if _core(lines[idx]) != vis[idx]:
            raise ValueError(f"登记文件 key {key} 行含注释段，不支持整行替换")
        cr = "\r" if lines[idx].endswith("\r") else ""
        lines[idx] = f"{key}: {values[key]}{cr}"
    return "\n".join(lines)


SLOT_RE = re.compile(r"Skill v([0-9]+\.[0-9]+\.[0-9]+)(?![0-9.])")


class _RegHTMLParser(HTMLParser):
    """按 HTML 语法解析登记页：跟踪全部元素嵌套（同名内层元素不误闭外层），
    每个 id 属性出现都计数，并记录登记元素与 footer 的内容源码区间，
    供替换按解析位置精确定位（注释等非元素位置永不被替换命中）。"""

    def __init__(self, text: str) -> None:
        super().__init__(convert_charrefs=True)
        self._line_offsets = [0]
        for m in re.finditer("\n", text):
            self._line_offsets.append(m.end())
        self.id_counts: dict[str, int] = {}
        self.multi_id: list[str] = []
        # elem_id -> (tag, text, content_start, content_end)；自闭合时后两项为 None
        self.id_elems: dict[str, list[tuple[str, str, int | None, int | None]]] = {}
        self.footer_count = 0
        self.footer_spans: list[tuple[int, int]] = []
        self.footer_text: list[str] = []
        self.doc_text: list[str] = []
        # footer 内数据块：(解析文本, 源码起始偏移, 事件序号)；源码结束偏移由下一事件起始界定
        self.footer_chunks: list[tuple[str, int, int]] = []
        self.event_starts: list[int] = []
        # 元素帧: [tag, elem_id 或 None, 文本片段, 内容起始偏移]
        self._elems: list[list] = []

    def _offset(self) -> int:
        line, col = self.getpos()
        return self._line_offsets[line - 1] + col

    def _check_multi_id(self, attrs: list[tuple[str, str | None]]) -> None:
        id_attrs = [val for name, val in attrs if name == "id"]
        if len(id_attrs) > 1:
            for val in id_attrs:
                if val in IDS.values():
                    self.multi_id.append(val)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.event_starts.append(self._offset())
        self._check_multi_id(attrs)
        if tag == "footer":
            self.footer_count += 1
        eids: list[str] = []
        for name, val in attrs:
            if name == "id" and val in IDS.values():
                self.id_counts[val] = self.id_counts.get(val, 0) + 1
                eids.append(val)
        start_text = self.get_starttag_text() or ""
        content_start = self._offset() + len(start_text)
        self._elems.append([tag, eids[0] if eids else None, [], content_start])

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.event_starts.append(self._offset())
        self._check_multi_id(attrs)
        if tag == "footer":
            self.footer_count += 1
        for name, val in attrs:
            if name == "id" and val in IDS.values():
                self.id_counts[val] = self.id_counts.get(val, 0) + 1
                self.id_elems.setdefault(val, []).append((tag, "", None, None))

    def handle_endtag(self, tag: str) -> None:
        self.event_starts.append(self._offset())
        end_off = self._offset()
        for i in range(len(self._elems) - 1, -1, -1):
            if self._elems[i][0] == tag:
                popped = self._elems[i:]
                del self._elems[i:]
                for fr in popped:
                    if fr[0] == "footer":
                        self.footer_spans.append((fr[3], end_off))
                    if fr[1] is not None:
                        self.id_elems.setdefault(fr[1], []).append(
                            (fr[0], "".join(fr[2]), fr[3], end_off))
                break

    def handle_data(self, data: str) -> None:
        start = self._offset()
        idx = len(self.event_starts)
        self.event_starts.append(start)
        if any(fr[0] in ("script", "style", "template") for fr in self._elems):
            return
        self.doc_text.append(data)
        if any(fr[0] == "footer" for fr in self._elems):
            self.footer_text.append(data)
            self.footer_chunks.append((data, start, idx))
        for fr in self._elems:
            if fr[1] is not None:
                fr[2].append(data)

    def handle_comment(self, data: str) -> None:
        self.event_starts.append(self._offset())

    def handle_decl(self, decl: str) -> None:
        self.event_starts.append(self._offset())

    def handle_pi(self, data: str) -> None:
        self.event_starts.append(self._offset())


def parse_registry_html_full(
    text: str,
) -> tuple[dict[str, str], str, dict[str, tuple[int, int]], tuple[int, int]]:
    """解析器校验登记页结构，返回 (五项值, 槽位版本串, 各 id 内容源码区间, 槽位源码区间)。"""
    parser = _RegHTMLParser(text)
    try:
        parser.feed(text)
        parser.close()
    except Exception as exc:
        raise ValueError(f"登记页 HTML 解析失败: {exc}")
    if parser.multi_id:
        raise ValueError(
            f"登记页元素带多个 id 属性且含登记 id: {parser.multi_id}（浏览器只认第一个 id）")
    values: dict[str, str] = {}
    spans: dict[str, tuple[int, int]] = {}
    for key, elem_id in IDS.items():
        if parser.id_counts.get(elem_id, 0) != 1:
            raise ValueError(
                f"登记页 id={elem_id} 出现 {parser.id_counts.get(elem_id, 0)} 次（须恰 1 次）")
        hits = parser.id_elems.get(elem_id, [])
        if len(hits) != 1:
            raise ValueError(f"登记页 id={elem_id} 的元素未正常闭合或无文本")
        tag_found, value, cs, ce = hits[0]
        if tag_found != "code":
            raise ValueError(f"登记页 id={elem_id} 由 {tag_found} 元素承载（须为 code 元素）")
        if value != value.strip():
            raise ValueError(f"登记页 id={elem_id} 的值带首尾空白（须规范形）")
        if cs is None or ce is None:
            raise ValueError(f"登记页 id={elem_id} 为自闭合元素，无可替换内容区间")
        if text[cs:ce] != value:
            raise ValueError(f"登记页 id={elem_id} 的源码区间与解析文本不一致")
        values[key] = value
        spans[elem_id] = (cs, ce)
    if parser.footer_count != 1 or len(parser.footer_spans) != 1:
        raise ValueError(f"登记页 footer 元素有 {parser.footer_count} 个（须恰 1 个）")
    parsed_slots = SLOT_RE.findall("".join(parser.footer_text))
    if len(parsed_slots) != 1:
        raise ValueError(f"登记页 footer 内 Skill 版本槽位有 {len(parsed_slots)} 处（须恰 1 处）")
    if len(SLOT_RE.findall("".join(parser.doc_text))) != 1:
        raise ValueError("登记页 footer 之外出现 Skill 版本字样")
    # 槽位替换区间只认 footer 数据块的原始源码（注释与标签源码不算）：
    # 解析文本命中但源码无明文命中（如实体编码）时拒绝自动替换。
    raw_hits: list[tuple[int, int, str]] = []
    for _data, cstart, cidx in parser.footer_chunks:
        cend = (parser.event_starts[cidx + 1]
                if cidx + 1 < len(parser.event_starts) else len(text))
        for m in SLOT_RE.finditer(text[cstart:cend]):
            raw_hits.append((cstart + m.start(), cstart + m.end(), m.group(1)))
    if len(raw_hits) != 1:
        raise ValueError(
            f"登记页 footer 数据块源码内槽位明文命中 {len(raw_hits)} 处（须恰 1 处明文）")
    s0, e0, ver = raw_hits[0]
    if f"v{ver}" != f"v{parsed_slots[0]}":
        raise ValueError("登记页 footer 槽位源码明文与解析文本不一致")
    return values, f"v{ver}", spans, (s0, e0)


def parse_registry_html(text: str) -> tuple[dict[str, str], str]:
    """解析器校验登记页结构，返回 (五项值, footer 内槽位版本串)。"""
    values, slot, _spans, _slot_span = parse_registry_html_full(text)
    return values, slot


def update_registry_html(text: str, values: dict[str, str], version_tag: str) -> str:
    """只按解析出的内容区间替换三个登记值与页脚槽位，其余字节逐字不动。"""
    current, _slot, spans, slot_span = parse_registry_html_full(text)
    if current["repo"] != EXPECTED_REPO:
        raise ValueError(f"登记页 repo 常量不符: {current['repo']!r}")
    if current["file"] != EXPECTED_FILE:
        raise ValueError(f"登记页 file 常量不符: {current['file']!r}")
    edits: list[tuple[int, int, str]] = []
    for key in ("version", "sha256", "bytes"):
        s, e = spans[IDS[key]]
        edits.append((s, e, values[key]))
    edits.append((slot_span[0], slot_span[1], f"Skill {version_tag}"))
    out = text
    for s, e, rep in sorted(edits, key=lambda t: t[0], reverse=True):
        out = out[:s] + rep + out[e:]
    return out


def atomic_write(path: Path, content: str) -> None:
    """以字节写出（utf-8 编码、无换行转换），目标区间之外逐字节保留。"""
    tmp = path.with_name(f"{path.name}.tmp-registry-{os.getpid()}")
    tmp.write_bytes(content.encode("utf-8"))
    os.replace(tmp, path)


def main() -> int:
    if len(sys.argv) != 2:
        print("用法: update-client-registry.py <三段版本号，如 6.1.48 或 v6.1.48>")
        return 2
    raw = sys.argv[1]
    v = raw[1:] if raw.startswith("v") else raw
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", v):
        print(f"FAIL: 非法版本号参数: {raw}（必须为严格三段号）")
        return 2
    version_tag = f"v{v}"

    root = Path(__file__).resolve().parent.parent
    client = root / EXPECTED_FILE
    md_path = root / "docs" / "client-registry.md"
    html_path = root / "site" / "client-registry.html"
    for p, label in ((client, "客户端文件"), (md_path, "仓内登记文件"), (html_path, "接入站登记页")):
        if not p.is_file():
            raise fail(f"{label}不存在: {p}")

    # 事务互斥锁：读取→生成→落盘→回滚全程持锁，并发运行串行化。
    lock_key = hashlib.sha256(str(root).encode("utf-8")).hexdigest()[:16]
    lock_path = Path(tempfile.gettempdir()) / f"laifaxin-client-registry-{lock_key}.lock"
    lock_fh = open(lock_path, "w")
    fcntl.flock(lock_fh, fcntl.LOCK_EX)
    try:
        return _run_locked(root, client, md_path, html_path, version_tag)
    finally:
        lock_fh.close()


def _run_locked(root: Path, client: Path, md_path: Path, html_path: Path, version_tag: str) -> int:
    data = client.read_bytes()
    values = {
        "repo": EXPECTED_REPO,
        "file": EXPECTED_FILE,
        "version": version_tag,
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": str(len(data)),
    }

    md_orig = md_path.read_bytes().decode("utf-8")
    html_orig = html_path.read_bytes().decode("utf-8")
    try:
        md_new = update_registry_md(md_orig, values)
        html_new = update_registry_html(html_orig, values, version_tag)
        # 生成后复验：新内容重新解析，五项与槽位须恰为目标值，否则不落盘
        #（防文本替换命中注释等非元素位置这类错位）。
        chk_md = parse_registry_md(md_new)
        if {k: chk_md[k][0] for k in KEYS} != values:
            raise ValueError("登记文件生成后复验不符（替换错位）")
        chk_html, chk_slot = parse_registry_html(html_new)
        if chk_html != values or chk_slot != version_tag:
            raise ValueError("登记页生成后复验不符（替换错位）")
    except ValueError as exc:
        raise fail(str(exc))

    # 两面新内容均已在内存生成完毕，再逐面落盘；第二面失败回滚第一面。
    atomic_write(md_path, md_new)
    try:
        atomic_write(html_path, html_new)
    except OSError as exc:
        try:
            atomic_write(md_path, md_orig)
        except OSError as rb_exc:
            raise fail(
                f"登记页落盘失败且登记文件回滚亦失败，两面可能不一致（收尾校验第 6 步将拦截）: {exc} / {rb_exc}"
            )
        raise fail(f"登记页落盘失败，已回滚登记文件: {exc}")

    print(
        f"OK: 登记两面已更新为 {version_tag}（sha256={values['sha256']}, bytes={values['bytes']}）"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
