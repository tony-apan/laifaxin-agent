#!/usr/bin/env python3
"""公布面本地文件扫描器（tools/verify-release.sh 步骤 2 实现）。

边界声明：
  本脚本仅扫描本地仓库内的公布面文件（site/versions.html、site/index.html、
  site/features.html、site/doc/skill-setup.md、README.md）与本地 laifaxin/ 源码树，
  不请求线上站点，不代表线上页面已同步。

核心判定规则：
  - 规则 2A（已下线路径禁令）：
      所有受检文件中不得出现 releases/*.zip（含 .zip.sha256）下载链接，
      不得出现指向已删发现目录的 .well-known/ 路径字样。
  - 规则 2B（归属感知的双套版本号判定 + HTML/Markdown 结构判定）：
      1) 本包（laifaxin-agent）当前发布号语境（本包版本声明、以本包为对象的自查指引、
         site/versions.html 当前分发卡片、meta description、页脚、README 顶部版本徽章）
         → 必须等于入参版本号；
      2) 明确标注归属 12 线（贸知事技能整仓 tony-apan/maozhishi-skills／来发信获客模块／
         另一分发包）的整仓／模块号 → 记录带当前/历史角色，不与入参版本号比较，仅对「当前」
         角色跨面校验互相一致；历史语境或历史卡片默认归历史角色、不进当前一致性集合，但历史卡
         正文若出现显式当前标记（如「现行版本」「当前版本为」「目前为」且非「发布时当前」类
         回顾表述）则按 CURRENT 进一致性集合；历史卡把 12 线号写成本包版本仍按混用判 FAIL；
      3) 把 12 线整仓／模块号未显名归属地写成本包当前版本，或用作本包自查依据 → 口径错误 FAIL；
      4) 结构判定与状态机：使用 Python 标准库 HTMLParser 按 class token 与属性解析 DOM，断言：
         - site/versions.html 恰有 1 处 <meta name="description"> 且含本包当前版本、恰有 1 处带当前徽章的
           .ver 卡片（扫描卡内全部可见正文，不限于 <li>）、目标版本条目存在于 .ver 卡片结构内且
           无重复版本号卡片（去重键统一规范化 v 前缀，v6.1.32 与 6.1.32 视为同键）、无未闭合结构标签；
         - 历史枚举须有明确结束条件（句号/分号/非枚举正文/当前或本包声明标记均结束历史枚举角色），
           且历史枚举不得把目标当前版本或更高版本列入历史；
         - 三份 HTML 公布面恰有 1 处 <footer> 且必须含本包当前版本槽位；
         - README.md 恰有 1 处顶部版本徽章且必须位于文件顶部区域（首 10 行内）；
         - 跨行文本按 DOM 块 / Markdown 段落拼接后判定，同行依赖版本（如 Python 3.11）不误伤。
  - 规则 2C（自查可执行性断言）：
      凡指引用户从包内文件（如 SKILL.md、api-catalog.json、laifaxin.py、接口目录或本地技能目录）
      核对/查看版本号的文本（含跨逗号子句及转折后代词回指指令），必须实际核验被指文件/包内确实
      存在被识别为本包有效版本字段语境的声明（Markdown 代码围栏内内容、YAML 嵌套缩进字段、
      解析失败或顶层非对象的 JSON 及以 {/[ 开头的无效文本、裸数字、依赖号、同行或跨行示例语境均不算）；否定豁免仅作用于
      无未否定祈使/指引动词的纯陈述句。本包 laifaxin/SKILL.md 无版本字段，任何指引用户去 SKILL.md
      核对版本号的文本一律 FAIL。

用法：python3 tools/verify-surfaces.py <repo_root> <target_version>
"""
from __future__ import annotations

import os
import re
import stat
import sys
import urllib.parse
from dataclasses import dataclass, field
from html.parser import HTMLParser
import json
from pathlib import Path

VOID_ELEMENTS = frozenset(
    {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }
)
STRUCTURAL_TAGS = frozenset({"html", "head", "body", "section", "div", "footer", "ul", "ol", "li"})
IGNORED_TEXT_TAGS = frozenset({"script", "style"})

SURFACES = [
    ("site/versions.html", "html"),
    ("site/index.html", "html"),
    ("site/features.html", "html"),
    ("site/doc/skill-setup.md", "md"),
    ("README.md", "md"),
]

STRICT_SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
SEMVER_RE = re.compile(r"(?<![0-9.])v?(\d+\.\d+\.\d+)(?![0-9.])")
RETIRED_ZIP_RE = re.compile(r"releases/[^\s\"'<>)]*\.zip(?:\.sha256)?", re.IGNORECASE)
RETIRED_WK_RE = re.compile(r"\.well-known/", re.IGNORECASE)

DEP_VER_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:Python|Node(?:\.js)?|npm|npx|skills\s+CLI|macOS|Ubuntu|Linux|Chrome|Safari|Edge|HTTP|TLS|OpenSSL)\s*v?\d+\.\d+(?:\.\d+)?\+?",
    re.IGNORECASE,
)

# 12 线归属识别
TWELVE_ATTR_RE = re.compile(
    r"(?:贸知事|maozhishi-skills|来发信获客模块|另一分发包|另一仓库|12\s*线|两仓线)",
    re.IGNORECASE,
)
TWELVE_SELFCHECK_NEG_RE = re.compile(
    r"(?:不作为?本包自查依据|不用于本包自查|非本包自查依据|不可作本包自查依据)"
)
TWELVE_SELFCHECK_MISUSE_RE = re.compile(
    r"(?:(?:核对|查看|报一下|读取|比对|对照)[^。；;]*?(?:本地)?(?:客户端)?(?:模块|整仓)版本|"
    r"与(?:模块|整仓)版本\s*v?\d+\.\d+\.\d+\s*对得上|"
    r"查看本地客户端版本时[^。；;]*?(?:模块|整仓)版本)"
)
OWN_MISBIND_TWELVE_RE = re.compile(
    r"(?:(?:本包|laifaxin-agent|来发信官方\s*Agent\s*技能本体)[^。；;]*?(?:当前|现行)[^。；;]*?(?:整仓|模块)\s*v?\d+\.\d+\.\d+|"
    r"(?:本包发布号|本包发布版本|本包版本号?)(?:为|：|:)?\s*(?:整仓|模块)\s*v?\d+\.\d+\.\d+)",
    re.IGNORECASE,
)

# 12 线号角色识别（当前 vs 历史；回顾表述如「发布时当前版本为」归历史，不升格为 CURRENT）
TWELVE_ROLE_MARKER_RE = re.compile(
    r"(?P<hist>"
    r"(?:该版(?:本)?|本版|当时|彼时|发布时|发版时|上线时|同期)(?:的)?(?:当前|现行|目前|最新)(?:分发|发布)?(?:版本)?(?:为|是)?|"
    r"历史版本|历史记录|历史|旧版本|旧版|此前|曾为|原先|原为|彼时|当时|同期|发布时|发版时|上线时"
    r")|"
    r"(?P<curr_strong>现行分发版本|现行发布版本|现行版本(?:为|是)?|现行(?:为|是)?|目前分发版本|目前发布版本|目前版本(?:为|是)?|目前(?:为|是)|现(?:为|是)|现在(?:为|是)|如今(?:为|是))|"
    r"(?P<curr_ver>当前分发版本|当前发布版本|当前版本(?:为|是)?|当前(?:为|是)|最新版本(?:为|是)?|最新(?:为|是))|"
    r"(?P<curr_bare>当前)"
)
TWELVE_RETRO_ANCHOR_RE = re.compile(r"(?:(?:发布|发版|上线)时|当时|彼时)")
TWELVE_PRESENT_SHIFT_RE = re.compile(r"(?:另注|现已|如今|目前|现在|现行)")

# 12 线号提取正则（同时支持「整仓 1.6.13」与「整仓版本（当前 1.6.13）」）
TWELVE_REPO_PATTERNS = [
    re.compile(r"整仓(?:版本)?\s*(?:为|：|:|现行|当前)?\s*v?(\d+\.\d+\.\d+)"),
    re.compile(r"整仓(?:版本)?\s*[（(][^）)]*?v?(\d+\.\d+\.\d+)[^）)]*[）)]"),
]
TWELVE_MOD_PATTERNS = [
    re.compile(r"(?:来发信)?(?:获客)?模块(?:版本)?\s*(?:为|：|:|现行|当前)?\s*v?(\d+\.\d+\.\d+)"),
    re.compile(r"(?:来发信)?(?:获客)?模块(?:版本)?\s*[（(][^）)]*?v?(\d+\.\d+\.\d+)[^）)]*[）)]"),
]

# Release 范围：如 v6.1.28 至 v6.1.32 或 v6.1.28–v6.1.32
VERSION_RANGE_RE = re.compile(
    r"(?<![0-9.])v?(\d+\.\d+\.\d+)\s*(?:至|到|[–—\-~])\s*v?(\d+\.\d+\.\d+)(?![0-9.])"
)
RELEASE_ASSET_CTX_RE = re.compile(
    r"(?:GitHub\s*Release|Release\s*附件|Release\s*资产|附件资产|安装包附件)",
    re.IGNORECASE,
)

# 角色状态机标记（严格区分「历史版本」枚举与当前/本包声明，不再对任意含「历史」二字豁免）
ROLE_MARKER_RE = re.compile(
    r"(?P<hist>历史版本)|"
    r"(?P<curr>当前分发版本|当前发布版本|当前版本|当前分发|当前条目|当前为|现行版本|最新版本|"
    r"本包发布版本|本包发布号|本包版本号|本包版本|Skill\s+(?=v?\d+\.\d+\.\d+))"
)
# 历史枚举项之间仅允许的连接符/标点（出现非连接正文即结束历史枚举角色）
HIST_ENUM_CONNECTOR_RE = re.compile(
    r"^[\s,，、/／:：为含和与及以等（）()\-–—~]*(?:(?:包括|以及|如下|如)?[\s,，、/／:：（）()]*)$"
)
# 跨块（标题/前置段）触发当前声明角色的短语
BLOCK_CURRENT_HEADING_RE = re.compile(
    r"(?:当前分发版本|当前发布版本|当前版本|本包发布版本|本包发布号|本包版本号|本包版本)"
)
BLOCK_CURRENT_LEADIN_RE = re.compile(
    r"(?:当前分发版本|当前发布版本|当前版本|本包发布版本|本包发布号|本包版本号|本包版本)\s*[:：为]?\s*$"
)

# 自查可执行性检测
_DIR_VERB = r"(?:请|务必|建议|打开|翻开|进入|核对|查看|读取|检查|对比|比对|对照|查找|报一下|查阅)"
SELFCHECK_NEG_CLAUSE_RE = re.compile(
    r"(?:不写(?:死)?(?:任何)?版本号?|不含(?:任何)?版本号?|无版本号?|"
    r"未提供[^。；;，,]*?版本字段|"
    r"(?:不能|无法|不可)(?:通过|从)?[^。；;，,]*?(?:查找|读取|核对|查看|确认)[^。；;，,]*?版本|"
    r"不支持(?:从|通过)?[^。；;，,]*?(?:读取|核对|查看|确认)[^。；;，,]*?版本|"
    r"不作为?本包自查依据|不用于本包自查|不得(?:让用户)?[^。；;，,]*?核对)"
)
NEG_GOVERNED_ACTION_RE = re.compile(
    rf"(?:不能|无法|不支持|不要|不得|不可|切勿|无需|不用)"
    rf"(?:(?!{_DIR_VERB}|但是|但|不过|然而)[^。；;，,])*"
    rf"(?:打开|翻开|进入|核对|查看|读取|检查|对比|比对|对照|查找|报一下|查阅)"
    rf"(?:(?!{_DIR_VERB}|但是|但|不过|然而)[^。；;，,])*(?:确认)?"
)
DIRECTIVE_VERB_RE = re.compile(_DIR_VERB)
ADVERSATIVE_SPLIT_RE = re.compile(r"(?:但是|但|不过|然而|反而|只是)")

_PKG_FILE_TOKEN = r"(?:SKILL\.md|api-catalog\.json|laifaxin\.py|接口目录|技能文件夹|本地技能目录|包内文件|包内)"
_VER_TARGET_TOKEN = r"(?:模块|整仓|技能|客户端|发布)?版本(?:号|字段)?"
_LOOKUP_VERB_TOKEN = r"(?:打开|翻开|进入|核对|查看|读取|检查|对比|比对|对照|查找|报一下|查阅)"

PKG_FILE_REF_RE = re.compile(rf"(?P<file>{_PKG_FILE_TOKEN})", re.IGNORECASE)
FILE_VERSION_LOOKUP_RE = re.compile(
    rf"(?:{_LOOKUP_VERB_TOKEN}[^。；;，,]*?{_PKG_FILE_TOKEN}[^。；;，,]*?{_VER_TARGET_TOKEN}|"
    rf"{_PKG_FILE_TOKEN}[^。；;，,]*?(?:核对|查看|读取|写着|标着|记录着)[^。；;，,]*?{_VER_TARGET_TOKEN}|"
    rf"{_VER_TARGET_TOKEN}[^。；;，,]*?(?:见|在|写着|位于)[^。；;，,]*?{_PKG_FILE_TOKEN})",
    re.IGNORECASE,
)
CROSS_CLAUSE_FILE_VER_RE = re.compile(
    rf"{_LOOKUP_VERB_TOKEN}[^。；;，,]*?{_PKG_FILE_TOKEN}[^。；;]*?[，,][^。；;]*?"
    rf"(?:核对|查看|读取|检查|对比|比对|对照|查找|报一下|查阅|确认)[^。；;]*?{_VER_TARGET_TOKEN}",
    re.IGNORECASE,
)
PRONOUN_FILE_VER_RE = re.compile(
    rf"(?:(?:打开|翻开|进入)[^。；;]*?(?:它|该文件|此文件|该目录)[^。；;]*?"
    rf"(?:核对|查看|读取|检查|对比|比对|对照|查找|报一下|查阅|确认)[^。；;]*?{_VER_TARGET_TOKEN}|"
    rf"(?:核对|查看|读取|检查|对比|比对|对照|查找|报一下|查阅)[^。；;]*?"
    rf"(?:其中|里面|内|它|该文件)[^。；;]*?{_VER_TARGET_TOKEN})",
    re.IGNORECASE,
)
BARE_VER_CHECK_DIRECTIVE_RE = re.compile(
    rf"(?:核对|查看|读取|检查|对比|比对|对照|查找|报一下|查阅)[^。；;]*?{_VER_TARGET_TOKEN}",
    re.IGNORECASE,
)
LOCAL_VER_CHECK_RE = re.compile(
    r"(?:(?:核对|查看|报一下|读取|比对|对照)[^。；;，,]*?(?:本地)?(?:客户端|技能|模块)版本(?:号)?[^。；;，,]*?v?(\d+\.\d+\.\d+)|"
    r"与(?:本地|模块|客户端)?版本(?:号)?\s*v?(\d+\.\d+\.\d+)\s*对得上)"
)
NON_LOCAL_SOURCE_RE = re.compile(r"(?:本页|GitHub\s*Release|发布记录|官方发布记录)", re.IGNORECASE)

# 包内有效版本字段声明判定（仅认顶格 YAML/赋值字段、顶层 JSON 对象字段、非围栏非示例显式标签）
VERSION_KEY_LINE_RE = re.compile(
    r"""^(?:version|pkg_?version|package_?version|skill_?version|module_?version|app_?version|__version__)\s*[:=]\s*["']?v?(\d+\.\d+\.\d+)["']?\s*(?:#.*)?$""",
    re.IGNORECASE,
)
VERSION_JSON_KEYS = frozenset(
    {"version", "pkgversion", "pkg_version", "packageversion", "package_version", "skillversion", "skill_version", "moduleversion", "module_version", "appversion", "app_version"}
)
MD_FENCE_OPEN_RE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
EXAMPLE_CTX_RE = re.compile(
    r"(?:示例|例如|举例|比如|样例|演示|for\s+example|e\.g\.|example|sample)",
    re.IGNORECASE,
)
EXAMPLE_LOOKBACK_LINES = 8
VERSION_LABEL_RE = re.compile(
    r"(?:(?:当前|本包|技能|模块)?版本(?:号|字段)?\s*(?:为|是|：|:)\s*`?v?(\d+\.\d+\.\d+)`?|"
    r"\[版本\s*v?(\d+\.\d+\.\d+)\])"
)
NON_DECL_CONTEXT_RE = re.compile(
    r"(?:历史|旧版|示例|例如|举例|比如|样例|曾|此前|依赖|需要|要求|最低|运行环境|实测|example|sample|changelog|history|requires?|minimum|deprecated)",
    re.IGNORECASE,
)
DEP_NAME_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:Python|Node(?:\.js)?|npm|npx|skills\s+CLI|macOS|Ubuntu|Linux|Chrome|Safari|Edge|HTTP|TLS|OpenSSL)(?![A-Za-z0-9_])",
    re.IGNORECASE,
)

README_BADGE_MAX_LINE = 10
MD_BADGE_RE = re.compile(r"\[!\[([^\]]*)\]\(([^)]+)\)\]\(([^)]+)\)")
MD_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
MD_LIST_RE = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+(.*)$")


def semver_tuple(v: str) -> tuple[int, int, int]:
    a, b, c = v.split(".")
    return (int(a), int(b), int(c))


@dataclass
class Element:
    tag: str
    attrs: dict[str, str]
    line: int
    children: list[Element | str] = field(default_factory=list)
    parent: Element | None = None

    @property
    def classes(self) -> frozenset[str]:
        return frozenset((self.attrs.get("class") or "").split())

    def has_class(self, token: str) -> bool:
        return token in self.classes

    def text_content(self) -> str:
        parts: list[str] = []
        for child in self.children:
            if isinstance(child, str):
                parts.append(child)
            elif child.tag not in IGNORED_TEXT_TAGS:
                parts.append(child.text_content())
        return "".join(parts)

    def find_all(
        self,
        tag: str | None = None,
        cls: str | None = None,
        recursive: bool = True,
    ) -> list[Element]:
        out: list[Element] = []
        for child in self.children:
            if isinstance(child, Element):
                tag_ok = tag is None or child.tag == tag
                cls_ok = cls is None or child.has_class(cls)
                if tag_ok and cls_ok:
                    out.append(child)
                if recursive:
                    out.extend(child.find_all(tag=tag, cls=cls, recursive=True))
        return out


class DOMBuilder(HTMLParser):
    def __init__(self, rel: str) -> None:
        super().__init__(convert_charrefs=True)
        self.rel = rel
        self.root = Element(tag="#document", attrs={}, line=1)
        self.stack: list[Element] = [self.root]
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        line = self.getpos()[0]
        attr_map = {k.lower(): (v if v is not None else "") for k, v in attrs}
        el = Element(tag=t, attrs=attr_map, line=line, parent=self.stack[-1])
        self.stack[-1].children.append(el)
        if t not in VOID_ELEMENTS:
            self.stack.append(el)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        line = self.getpos()[0]
        attr_map = {k.lower(): (v if v is not None else "") for k, v in attrs}
        el = Element(tag=t, attrs=attr_map, line=line, parent=self.stack[-1])
        self.stack[-1].children.append(el)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in VOID_ELEMENTS:
            return
        line = self.getpos()[0]
        # Locate matching open tag on stack
        match_idx = None
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == t:
                match_idx = i
                break
        if match_idx is None:
            if t in STRUCTURAL_TAGS:
                self.errors.append(f"{self.rel}:{line} HTML 结构错误：多余的闭合标签 </{t}>")
            return
        # Any unclosed structural tags above match_idx are errors
        for unclosed in self.stack[match_idx + 1 :]:
            if unclosed.tag in STRUCTURAL_TAGS:
                self.errors.append(
                    f"{self.rel}:{unclosed.line} HTML 结构错误：<{unclosed.tag}> 未正确闭合（在行 {line} 遇到 </{t}>）"
                )
        del self.stack[match_idx:]

    def handle_data(self, data: str) -> None:
        self.stack[-1].children.append(data)

    def finish(self) -> tuple[Element, list[str]]:
        self.close()
        for unclosed in self.stack[1:]:
            if unclosed.tag in STRUCTURAL_TAGS:
                self.errors.append(f"{self.rel}:{unclosed.line} HTML 结构错误：<{unclosed.tag}> 未闭合")
        return self.root, self.errors


@dataclass
class TwelveLineRecord:
    kind: str  # "整仓" or "模块"
    version: str
    rel: str
    line: int
    excerpt: str
    role: str = "CURRENT"  # "CURRENT" or "HISTORICAL"


@dataclass
class BlockAnalysis:
    own_non_hist_versions: list[str] = field(default_factory=list)


def _extract_top_level_json_versions(txt: str) -> set[str]:
    """Parse JSON strictly; only accept top-level version keys of a top-level JSON object."""
    try:
        data = json.loads(txt)
    except json.JSONDecodeError:
        return set()
    if not isinstance(data, dict):
        return set()
    found: set[str] = set()
    for k, v in data.items():
        if isinstance(k, str) and k.lower() in VERSION_JSON_KEYS and isinstance(v, str):
            m = re.fullmatch(r"v?(\d+\.\d+\.\d+)", v.strip(), re.IGNORECASE)
            if m:
                found.add(m.group(1))
    return found


def extract_declared_versions(txt: str, rel_path: str = "") -> set[str]:
    """Extract only genuine own-package version-field declarations.

    - JSON files (and standalone '{' or '['-leading texts): only valid JSON with top-level object
      and top-level version keys; invalid JSON or non-object top-level (including valid or invalid
      '['-leading texts) yields empty directly with no line-scan fallback.
    - Markdown fenced code blocks (``` / ~~~) are ignored.
    - YAML/assignment keys must be at column 0 (no leading indentation); nested keys are ignored.
    - Example context (示例/例如/example/sample) takes effect across preceding lines/sections.
    """
    if rel_path.lower().endswith(".json"):
        return _extract_top_level_json_versions(txt)

    stripped_all = txt.lstrip("\ufeff").strip()
    if stripped_all.startswith("{"):
        return _extract_top_level_json_versions(txt)
    if stripped_all.startswith("["):
        # Fail closed (consistent with '{' branch): top-level arrays and malformed '['-leading
        # texts never declare an own-package version object and must not fall back to line scanning.
        return set()

    found: set[str] = set()
    lines = txt.splitlines()
    in_fence = False
    fence_char = ""
    fence_len = 0
    non_fence_flags: list[bool] = [False] * len(lines)
    in_example_section = False
    example_section_level = 0

    def has_preceding_example_context(idx: int) -> bool:
        if in_example_section:
            return True
        start = max(0, idx - EXAMPLE_LOOKBACK_LINES)
        for prev_i in range(idx - 1, start - 1, -1):
            if not non_fence_flags[prev_i]:
                continue
            prev_line = lines[prev_i]
            hm = MD_HEADING_RE.match(prev_line)
            if hm:
                return bool(EXAMPLE_CTX_RE.search(prev_line))
            if EXAMPLE_CTX_RE.search(prev_line):
                return True
        return False

    for idx, line in enumerate(lines):
        if in_fence:
            close_re = rf"^\s*{re.escape(fence_char)}{{{fence_len},}}\s*$"
            if re.match(close_re, line):
                in_fence = False
                fence_char = ""
                fence_len = 0
            continue

        fm = MD_FENCE_OPEN_RE.match(line)
        if fm:
            marker, rest = fm.group(1), fm.group(2)
            if not (marker[0] == "`" and "`" in rest):
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                continue

        non_fence_flags[idx] = True

        hm = MD_HEADING_RE.match(line)
        if hm:
            level = len(hm.group(1))
            if EXAMPLE_CTX_RE.search(hm.group(2)):
                in_example_section = True
                example_section_level = level
            elif in_example_section and level <= example_section_level:
                in_example_section = False
                example_section_level = 0

        if not line.strip():
            continue

        if has_preceding_example_context(idx):
            continue

        masked = DEP_VER_RE.sub("", line)
        km = VERSION_KEY_LINE_RE.match(masked)
        if km:
            if not NON_DECL_CONTEXT_RE.search(line):
                found.add(km.group(1))
            continue
        if NON_DECL_CONTEXT_RE.search(line) or DEP_NAME_RE.search(line):
            continue
        for lm in VERSION_LABEL_RE.finditer(masked):
            ver = lm.group(1) or lm.group(2)
            if ver:
                found.add(ver)
    return found


class PackageInspector:
    """Inspect real files under laifaxin/ for self-check executability assertions."""

    def __init__(self, root: Path) -> None:
        self.pkg_dir = root / "laifaxin"
        self.file_texts: dict[str, str] = {}
        self.load_errors: list[str] = []
        if self.pkg_dir.is_symlink():
            self.load_errors.append(f"laifaxin/ 包根目录不得为符号链接: {self.pkg_dir}")
            return
        if not self.pkg_dir.is_dir():
            self.load_errors.append(f"包目录不存在，无法执行自查可执行性校验: {self.pkg_dir}")
            return

        def on_walk_error(exc: OSError) -> None:
            self.load_errors.append(f"遍历 laifaxin/ 目录出错: {exc}")

        for dp, dirnames, filenames in os.walk(self.pkg_dir, followlinks=False, onerror=on_walk_error):
            dp_path = Path(dp)
            for d in list(dirnames):
                p = dp_path / d
                if p.is_symlink():
                    self.load_errors.append(f"laifaxin/ 包内包含目录符号链接: {p.relative_to(root).as_posix()}")
                    dirnames.remove(d)
            for fn in sorted(filenames):
                p = dp_path / fn
                try:
                    st = os.lstat(p)
                except OSError as exc:
                    self.load_errors.append(f"读取包内文件元信息失败 {p.relative_to(root).as_posix()}: {exc}")
                    continue
                if stat.S_ISLNK(st.st_mode):
                    self.load_errors.append(f"laifaxin/ 包内包含文件符号链接: {p.relative_to(root).as_posix()}")
                    continue
                if not stat.S_ISREG(st.st_mode):
                    self.load_errors.append(f"laifaxin/ 包内存在非普通文件: {p.relative_to(root).as_posix()}")
                    continue
                rel = p.relative_to(self.pkg_dir).as_posix()
                try:
                    self.file_texts[rel] = p.read_text(encoding="utf-8", errors="ignore")
                except OSError as exc:
                    self.load_errors.append(f"读取包内文件失败 {rel}: {exc}")

    def resolve_target_texts(self, file_hint: str) -> tuple[str, list[tuple[str, str]]]:
        low = file_hint.lower()
        if low == "skill.md":
            txt = self.file_texts.get("SKILL.md")
            return ("laifaxin/SKILL.md", [("SKILL.md", txt)] if txt is not None else [])
        if low in ("api-catalog.json", "接口目录"):
            txt = self.file_texts.get("references/api-catalog.json")
            return (
                "laifaxin/references/api-catalog.json",
                [("references/api-catalog.json", txt)] if txt is not None else [],
            )
        if low == "laifaxin.py":
            txt = self.file_texts.get("scripts/laifaxin.py")
            return (
                "laifaxin/scripts/laifaxin.py",
                [("scripts/laifaxin.py", txt)] if txt is not None else [],
            )
        return ("laifaxin/", list(self.file_texts.items()))

    def file_has_version(self, file_hint: str, specific_ver: str | None = None) -> tuple[bool, str]:
        label, entries = self.resolve_target_texts(file_hint)
        if not entries:
            return (False, f"{label} 不存在")
        declared: set[str] = set()
        for rel_path, txt in entries:
            declared.update(extract_declared_versions(txt, rel_path))
        if specific_ver is not None:
            if specific_ver in declared:
                return (True, label)
            return (False, f"{label} 中不存在有效版本字段声明 {specific_ver}")
        if declared:
            return (True, label)
        return (False, f"{label} 中不含有效版本字段声明")


def clean_inline_md(text: str) -> str:
    # Remove markdown link syntax keeping visible text, strip backticks and bold/italic markers
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    s = s.replace("`", "").replace("**", "").replace("__", "")
    return re.sub(r"\s+", " ", s).strip()


def mask_span(text: str, start: int, end: int, token: str) -> str:
    return text[:start] + token + text[end:]


def analyze_text_block(
    *,
    rel: str,
    line: int,
    raw_text: str,
    target_ver: str,
    default_role: str,
    is_current_card: bool,
    pkg: PackageInspector,
    fails: list[str],
    twelve_records: list[TwelveLineRecord],
    check_selfcheck: bool = True,
    is_historical_card: bool = False,
) -> BlockAnalysis:
    result = BlockAnalysis()
    text = clean_inline_md(raw_text)
    if not text:
        return result

    # 1) Self-check executability assertion (Rule 2C)
    if check_selfcheck:
        check_selfcheck_executability(rel, line, text, pkg, fails)

    # 2) Mask dependency versions so Python 3.11 / Python 3.11.4 / Node.js 20.11.0 never trigger false positives
    masked_block = DEP_VER_RE.sub("<<DEP>>", text)

    # 3) Split into sentences preserving clear boundaries
    sentences = [s.strip() for s in re.split(r"[。；;！？]+", masked_block) if s.strip()]

    for sent in sentences:
        # 3a) Analyze 12-line version mentions (整仓 / 模块) first, preserving offsets for role detection
        working = sent
        has_twelve_attr = bool(TWELVE_ATTR_RE.search(sent))
        has_twelve_selfcheck_neg = bool(TWELVE_SELFCHECK_NEG_RE.search(sent))
        has_twelve_selfcheck_misuse = (
            bool(TWELVE_SELFCHECK_MISUSE_RE.search(sent)) and not has_twelve_selfcheck_neg
        )
        has_own_misbind = bool(OWN_MISBIND_TWELVE_RE.search(sent))

        def detect_twelve_role(pos: int) -> str:
            prefix = sent[:pos]
            nearest = "HISTORICAL" if is_historical_card else "CURRENT"
            retro_anchor_pos = -1
            for tm in TWELVE_ROLE_MARKER_RE.finditer(prefix):
                if tm.group("hist"):
                    nearest = "HISTORICAL"
                    if TWELVE_RETRO_ANCHOR_RE.search(tm.group("hist")):
                        retro_anchor_pos = tm.end()
                elif tm.group("curr_strong"):
                    nearest = "CURRENT"
                    retro_anchor_pos = -1
                elif tm.group("curr_ver"):
                    if retro_anchor_pos >= 0 and not TWELVE_PRESENT_SHIFT_RE.search(
                        prefix[retro_anchor_pos : tm.start()]
                    ):
                        nearest = "HISTORICAL"
                    else:
                        nearest = "CURRENT"
                elif tm.group("curr_bare"):
                    if retro_anchor_pos >= 0 and not TWELVE_PRESENT_SHIFT_RE.search(
                        prefix[retro_anchor_pos : tm.start()]
                    ):
                        nearest = "HISTORICAL"
                    elif not is_historical_card or re.fullmatch(
                        r"\s*v?", prefix[tm.end() :], re.IGNORECASE
                    ):
                        nearest = "CURRENT"
            return nearest

        def consume_twelve(patterns: list[re.Pattern[str]], kind: str, s: str) -> str:
            for pat in patterns:
                while True:
                    m = pat.search(s)
                    if not m:
                        break
                    ver = m.group(1)
                    if has_twelve_selfcheck_misuse:
                        fails.append(
                            f"{rel}:{line} 口径错误：将 12 线{kind}号 {ver} 用作本包自查依据: {sent}"
                        )
                    elif has_own_misbind or not has_twelve_attr:
                        fails.append(
                            f"{rel}:{line} 口径错误：12 线{kind}号 {ver} 未显名归属 12 线或被写成本包当前版本: {sent}"
                        )
                    else:
                        twelve_records.append(
                            TwelveLineRecord(
                                kind=kind,
                                version=ver,
                                rel=rel,
                                line=line,
                                excerpt=sent,
                                role=detect_twelve_role(m.start(1)),
                            )
                        )
                    # Same-length blanking keeps character offsets aligned with `sent`
                    s = mask_span(s, m.start(), m.end(), " " * (m.end() - m.start()))
            return s

        working = consume_twelve(TWELVE_REPO_PATTERNS, "整仓", working)
        working = consume_twelve(TWELVE_MOD_PATTERNS, "模块", working)

        # Historical cards are checked for 12-line misbinding above, but NOT for own-package current mismatch
        if is_historical_card:
            continue

        # 3b) Handle explicit version ranges (vX.Y.Z 至/– vA.B.C)
        # Distinguish "历史版本 v6.1.28–v6.1.31" vs Release asset ranges "v6.1.28 至 v6.1.32"
        def handle_ranges(s: str) -> str:
            out_parts: list[str] = []
            pos = 0
            for rm in VERSION_RANGE_RE.finditer(s):
                v_start, v_end = rm.group(1), rm.group(2)
                before = s[: rm.start()]
                # Determine nearest preceding role marker before this range
                nearest_role = None
                nearest_end = 0
                for mm in ROLE_MARKER_RE.finditer(before):
                    nearest_role = "HISTORICAL_LIST" if mm.group("hist") else "CURRENT"
                    nearest_end = mm.end()
                if nearest_role == "HISTORICAL_LIST":
                    gap = before[nearest_end:]
                    if not HIST_ENUM_CONNECTOR_RE.fullmatch(gap):
                        nearest_role = None
                is_rel_asset = bool(RELEASE_ASSET_CTX_RE.search(s))

                out_parts.append(s[pos : rm.start()])
                if nearest_role == "HISTORICAL_LIST" and not is_rel_asset:
                    if semver_tuple(v_start) > semver_tuple(v_end):
                        fails.append(
                            f"{rel}:{line} 历史版本范围倒挂（v{v_start}–v{v_end}）: {sent}"
                        )
                    elif semver_tuple(v_end) >= semver_tuple(target_ver):
                        fails.append(
                            f"{rel}:{line} 历史版本范围（v{v_start}–v{v_end}）错误包含了目标当前版本或更高版本（目标 v{target_ver}）: {sent}"
                        )
                    out_parts.append("<<HIST_RANGE>>")
                elif is_rel_asset:
                    if semver_tuple(v_start) > semver_tuple(v_end):
                        fails.append(
                            f"{rel}:{line} Release 版本范围倒挂（v{v_start}–v{v_end}）: {sent}"
                        )
                    elif v_end != target_ver:
                        fails.append(
                            f"{rel}:{line} Release 资产范围（v{v_start}–v{v_end}）上界未涵盖目标版本 v{target_ver}: {sent}"
                        )
                    out_parts.append("<<REL_RANGE>>")
                else:
                    # Not a historical list or Release range: keep untouched so role check inspects both ends
                    out_parts.append(rm.group(0))
                pos = rm.end()
            out_parts.append(s[pos:])
            return "".join(out_parts)

        working = handle_ranges(working)

        # 3c) Role state machine over all remaining 本包 semver tokens
        role = default_role
        hist_last_end: int | None = None
        events: list[tuple[int, int, str, str]] = []
        for mm in ROLE_MARKER_RE.finditer(working):
            events.append((mm.start(), mm.end(), "MARKER", "HISTORICAL_LIST" if mm.group("hist") else "CURRENT"))
        for hm in re.finditer(r"<<HIST_RANGE>>", working):
            events.append((hm.start(), hm.end(), "HIST_RANGE", ""))
        for vm in SEMVER_RE.finditer(working):
            events.append((vm.start(), vm.end(), "VER", vm.group(1)))
        events.sort(key=lambda x: (x[0], 0 if x[2] == "MARKER" else 1))

        for start, end, kind, val in events:
            if kind == "MARKER":
                role = val
                hist_last_end = end if role == "HISTORICAL_LIST" else None
                continue
            if kind == "HIST_RANGE":
                if role == "HISTORICAL_LIST":
                    hist_last_end = end
                continue
            # kind == "VER"
            if role == "HISTORICAL_LIST":
                gap = working[hist_last_end:start] if hist_last_end is not None else ""
                if HIST_ENUM_CONNECTOR_RE.fullmatch(gap):
                    hist_last_end = end
                    if semver_tuple(val) >= semver_tuple(target_ver):
                        fails.append(
                            f"{rel}:{line} 历史版本枚举错误包含了目标当前版本或更高版本 v{val}（目标 v{target_ver}）: {sent}"
                        )
                    continue
                # Non-connector prose ends historical enumeration; revert to default_role
                role = default_role
                hist_last_end = None

            result.own_non_hist_versions.append(val)
            if role in ("CURRENT", "CURRENT_CARD"):
                if val != target_ver:
                    ctx_label = "当前分发版本卡片" if is_current_card and role == "CURRENT_CARD" else "本包当前版本语境"
                    fails.append(
                        f"{rel}:{line} {ctx_label}出现与目标版本 v{target_ver} 不一致的版本号 v{val}: {sent}"
                    )

    return result


def is_pure_negated_declarative(clause: str) -> bool:
    """Only exempt a clause as negated when it states a negation AND carries no un-negated directive verb."""
    if not SELFCHECK_NEG_CLAUSE_RE.search(clause):
        return False
    remainder = NEG_GOVERNED_ACTION_RE.sub("", clause)
    return not bool(DIRECTIVE_VERB_RE.search(remainder))


def pick_file_hint(file_matches: list[str]) -> str:
    concrete = [f for f in file_matches if "." in f or f == "接口目录"]
    return concrete[0] if concrete else (file_matches[0] if file_matches else "包内")


def check_selfcheck_executability(
    rel: str,
    line: int,
    text: str,
    pkg: PackageInspector,
    fails: list[str],
) -> None:
    sentences = [s.strip() for s in re.split(r"[。；;！？]+", text) if s.strip()]
    for sent in sentences:
        segments = [seg.strip() for seg in ADVERSATIVE_SPLIT_RE.split(sent) if seg.strip()]
        sent_file_hints: list[str] = []

        for seg_idx, seg in enumerate(segments):
            seg_files = [m.group("file") for m in PKG_FILE_REF_RE.finditer(seg)]
            sent_file_hints.extend(seg_files)

            clauses = [c.strip() for c in re.split(r"[，,]+", seg) if c.strip()]
            active_clauses = [c for c in clauses if not is_pure_negated_declarative(c)]
            if not active_clauses:
                continue

            active_text = "，".join(active_clauses)
            masked_active = DEP_VER_RE.sub("<<DEP>>", active_text)

            # Case 1a: Same-clause or cross-comma package-file version lookup instruction
            matched_file_lookup = False
            if FILE_VERSION_LOOKUP_RE.search(masked_active):
                matched_file_lookup = True
            elif CROSS_CLAUSE_FILE_VER_RE.search(masked_active):
                # Avoid false positive if the version-checking clause explicitly cites non-local source (本页 / Release)
                m_cross = CROSS_CLAUSE_FILE_VER_RE.search(masked_active)
                assert m_cross is not None
                tail_part = m_cross.group(0).split("，", 1)[-1].split(",", 1)[-1]
                if not NON_LOCAL_SOURCE_RE.search(tail_part):
                    matched_file_lookup = True
            elif sent_file_hints and PRONOUN_FILE_VER_RE.search(masked_active):
                if not NON_LOCAL_SOURCE_RE.search(masked_active):
                    matched_file_lookup = True
            elif seg_idx > 0 and sent_file_hints and BARE_VER_CHECK_DIRECTIVE_RE.search(masked_active):
                if not NON_LOCAL_SOURCE_RE.search(masked_active):
                    matched_file_lookup = True

            if matched_file_lookup:
                active_files = [m.group("file") for m in PKG_FILE_REF_RE.finditer(masked_active)]
                file_hint = pick_file_hint(active_files or sent_file_hints)
                vers = SEMVER_RE.findall(masked_active)
                if vers:
                    for ver in vers:
                        ok, reason = pkg.file_has_version(file_hint, ver)
                        if not ok:
                            fails.append(
                                f"{rel}:{line} 自查不可执行（{reason}）：{active_text}"
                            )
                else:
                    ok, reason = pkg.file_has_version(file_hint, None)
                    if not ok:
                        fails.append(
                            f"{rel}:{line} 自查不可执行（{reason}）：{active_text}"
                        )
                continue

            # Case 2: Instructs user to verify a local/client/module version number without citing website/Release
            for clause in active_clauses:
                masked_clause = DEP_VER_RE.sub("<<DEP>>", clause)
                for part in re.split(r"[（()）]+", masked_clause):
                    part = part.strip()
                    if not part or is_pure_negated_declarative(part) or NON_LOCAL_SOURCE_RE.search(part):
                        continue
                    for lm in LOCAL_VER_CHECK_RE.finditer(part):
                        ver = lm.group(1) or lm.group(2)
                        if ver:
                            ok, reason = pkg.file_has_version("包内", ver)
                            if not ok:
                                fails.append(
                                    f"{rel}:{line} 自查不可执行（指引核对本地版本号 {ver}，但{reason}）：{part}"
                                )


def check_retired_paths(rel: str, text: str, fails: list[str]) -> None:
    for lineno, line_str in enumerate(text.splitlines(), 1):
        for m in RETIRED_ZIP_RE.finditer(line_str):
            fails.append(f"{rel}:{lineno} 含已下线 zip 链接: {m.group(0)}")
        for m in RETIRED_WK_RE.finditer(line_str):
            fails.append(f"{rel}:{lineno} 含已删 .well-known 路径字样: {m.group(0)}")


CARD_BLOCK_TAGS = frozenset(
    {
        "div",
        "section",
        "article",
        "p",
        "ul",
        "ol",
        "li",
        "table",
        "tr",
        "td",
        "th",
        "dl",
        "dt",
        "dd",
        "blockquote",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "pre",
    }
)


def collect_card_body_blocks(card: Element, head: Element) -> list[tuple[int, str]]:
    """Collect all visible text blocks inside a .ver card (p, li, div, inline text, etc.), excluding .head."""
    blocks: list[tuple[int, str]] = []

    def has_card_block_descendant(el: Element) -> bool:
        for ch in el.children:
            if isinstance(ch, Element):
                if ch is head or ch.tag in IGNORED_TEXT_TAGS:
                    continue
                if ch.tag in CARD_BLOCK_TAGS or has_card_block_descendant(ch):
                    return True
        return False

    def walk(el: Element) -> None:
        inline_buf: list[str] = []
        inline_line = el.line

        def flush_inline() -> None:
            nonlocal inline_buf
            joined = clean_inline_md("".join(inline_buf))
            if joined:
                blocks.append((inline_line, joined))
            inline_buf = []

        for ch in el.children:
            if isinstance(ch, str):
                if not inline_buf and ch.strip():
                    inline_line = el.line
                inline_buf.append(ch)
                continue
            if ch is head or ch.tag in IGNORED_TEXT_TAGS:
                continue
            if ch.tag in CARD_BLOCK_TAGS:
                flush_inline()
                if has_card_block_descendant(ch):
                    walk(ch)
                else:
                    txt = clean_inline_md(ch.text_content())
                    if txt:
                        blocks.append((ch.line, txt))
            else:
                if has_card_block_descendant(ch):
                    flush_inline()
                    walk(ch)
                else:
                    if not inline_buf:
                        inline_line = ch.line
                    inline_buf.append(ch.text_content())
        flush_inline()

    walk(card)
    return blocks


def inspect_html_surface(
    rel: str,
    text: str,
    target_ver: str,
    pkg: PackageInspector,
    fails: list[str],
    twelve_records: list[TwelveLineRecord],
) -> None:
    builder = DOMBuilder(rel)
    builder.feed(text)
    doc, parse_errors = builder.finish()
    fails.extend(parse_errors)

    # Footers: every HTML surface must have exactly 1 <footer> containing own-package current version slot
    footers = doc.find_all(tag="footer")
    if len(footers) == 0:
        fails.append(f"{rel}: 缺少 <footer> 结构")
    elif len(footers) > 1:
        fails.append(f"{rel}: 存在 {len(footers)} 处 <footer>，结构异常")
    for ft in footers:
        ft_text = ft.text_content()
        ft_res = analyze_text_block(
            rel=rel,
            line=ft.line,
            raw_text=ft_text,
            target_ver=target_ver,
            default_role="CURRENT",
            is_current_card=False,
            pkg=pkg,
            fails=fails,
            twelve_records=twelve_records,
        )
        if not ft_res.own_non_hist_versions:
            fails.append(
                f"{rel}:{ft.line} <footer> 缺少本包当前版本槽位（必须包含 v{target_ver}）: {clean_inline_md(ft_text)}"
            )

    # Meta descriptions
    metas = [m for m in doc.find_all(tag="meta") if m.attrs.get("name", "").lower() == "description"]
    if rel == "site/versions.html":
        if len(metas) != 1:
            fails.append(f"{rel}: 必须恰有 1 处 <meta name=\"description\">（当前 {len(metas)} 处）")
        else:
            content = metas[0].attrs.get("content", "").strip()
            if not content:
                fails.append(f"{rel}:{metas[0].line} <meta name=\"description\"> content 为空")
            else:
                meta_res = analyze_text_block(
                    rel=rel,
                    line=metas[0].line,
                    raw_text=content,
                    target_ver=target_ver,
                    default_role="NEUTRAL",
                    is_current_card=False,
                    pkg=pkg,
                    fails=fails,
                    twelve_records=twelve_records,
                )
                if target_ver not in meta_res.own_non_hist_versions:
                    fails.append(
                        f"{rel}:{metas[0].line} <meta name=\"description\"> 缺少本包当前版本号 v{target_ver}: {content}"
                    )
    else:
        for meta in metas:
            content = meta.attrs.get("content", "").strip()
            if content:
                analyze_text_block(
                    rel=rel,
                    line=meta.line,
                    raw_text=content,
                    target_ver=target_ver,
                    default_role="NEUTRAL",
                    is_current_card=False,
                    pkg=pkg,
                    fails=fails,
                    twelve_records=twelve_records,
                )

    ver_cards: set[int] = set()
    if rel == "site/versions.html":
        cards = doc.find_all(tag="div", cls="ver")
        if not cards:
            fails.append(f"{rel}: 未识别到任何 <div class=\"ver\"> 版本卡片结构")

        current_cards: list[Element] = []
        seen_card_versions: dict[str, int] = {}
        target_entry_found = False

        for card in cards:
            ver_cards.add(id(card))
            heads = card.find_all(cls="head")
            if len(heads) != 1:
                fails.append(f"{rel}:{card.line} 版本卡片缺少或重复 .head 结构（找到 {len(heads)} 处）")
                continue
            head = heads[0]
            nums = head.find_all(cls="num")
            if len(nums) != 1:
                fails.append(f"{rel}:{card.line} 版本卡片 .head 缺少或重复 .num 字段（找到 {len(nums)} 处）")
                continue
            num_el = nums[0]
            num_text = clean_inline_md(num_el.text_content())
            if not num_text:
                fails.append(f"{rel}:{num_el.line} 版本卡片 .num 内容为空")
                continue

            badges = head.find_all(cls="badge")
            if len(badges) > 1:
                fails.append(f"{rel}:{head.line} 版本卡片存在多个 .badge 标记")
            is_current = any("当前" in clean_inline_md(b.text_content()) for b in badges)

            lis = card.find_all(tag="li")
            if not lis:
                fails.append(f"{rel}:{card.line} 版本卡片缺少 <li> 变更说明条目")

            # Check duplicate card num with normalized v-prefix key (v6.1.32 == 6.1.32)
            m_norm = re.fullmatch(r"v?(\d+\.\d+\.\d+)", num_text.strip(), re.IGNORECASE)
            norm_num = m_norm.group(1) if m_norm else num_text.strip().lower()
            if norm_num in seen_card_versions:
                fails.append(
                    f"{rel}:{num_el.line} 版本卡片版本号重复: {num_text}（首次出现于行 {seen_card_versions[norm_num]}）"
                )
            else:
                seen_card_versions[norm_num] = num_el.line

            # Check exact target version entry
            if re.fullmatch(rf"v?{re.escape(target_ver)}", num_text, re.IGNORECASE):
                target_entry_found = True

            card_body_blocks = collect_card_body_blocks(card, head)

            if is_current:
                current_cards.append(card)
                # Current card header MUST be 本包 target_ver (and MUST NOT be 12-line 整仓/模块)
                if re.search(r"(?:整仓|模块)", num_text):
                    fails.append(
                        f"{rel}:{num_el.line} 口径错误：「当前分发版本」卡片头使用了 12 线整仓／模块号而非本包 v{target_ver}: {num_text}"
                    )
                elif not re.fullmatch(rf"v?{re.escape(target_ver)}", num_text, re.IGNORECASE):
                    fails.append(
                        f"{rel}:{num_el.line} 「当前分发版本」卡片头与目标版本 v{target_ver} 不一致: {num_text}"
                    )
                # Inspect ALL visible body text inside current card (li, p, div, inline, etc.)
                for blk_line, blk_text in card_body_blocks:
                    analyze_text_block(
                        rel=rel,
                        line=blk_line,
                        raw_text=blk_text,
                        target_ver=target_ver,
                        default_role="CURRENT_CARD",
                        is_current_card=True,
                        pkg=pkg,
                        fails=fails,
                        twelve_records=twelve_records,
                    )
            else:
                # Historical card: must carry a valid own-package version number in .num
                if re.search(r"(?:整仓|模块)", num_text):
                    fails.append(
                        f"{rel}:{num_el.line} 口径错误：历史版本卡片头使用了 12 线整仓／模块号而非本包版本号: {num_text}"
                    )
                elif not SEMVER_RE.search(num_text):
                    fails.append(f"{rel}:{num_el.line} 历史版本卡片 .num 无法识别版本号: {num_text}")
                # Historical card body: 12-line misbinding is still checked; attributed 12-line numbers
                # default to HISTORICAL (excluded from current consistency), but explicit non-retrospective
                # current markers (e.g. "现行版本"/"当前版本为"/"目前为") promote them to CURRENT;
                # own-package retrospective phrases (e.g. "发布时当前版本为 v6.1.31") do not false-positive.
                for blk_line, blk_text in card_body_blocks:
                    analyze_text_block(
                        rel=rel,
                        line=blk_line,
                        raw_text=blk_text,
                        target_ver=target_ver,
                        default_role="HISTORICAL_CARD",
                        is_current_card=False,
                        is_historical_card=True,
                        pkg=pkg,
                        fails=fails,
                        twelve_records=twelve_records,
                        check_selfcheck=False,
                    )

        if len(current_cards) == 0:
            fails.append(f"{rel}: 缺少带当前声明徽章（.badge）的 .ver 卡片")
        elif len(current_cards) > 1:
            lines_str = ", ".join(str(c.line) for c in current_cards)
            fails.append(f"{rel}: 当前版本声明卡片重复（共 {len(current_cards)} 处，行 {lines_str}），必须恰为 1 处")

        if not target_entry_found:
            fails.append(f"{rel}: 版本卡片结构内未找到目标版本条目 v{target_ver}")

    # Inspect all other prose blocks outside <footer> and outside .ver cards
    footer_ids = {id(f) for f in footers}
    BLOCK_CHILD_TAGS = frozenset(
        {"div", "section", "article", "main", "aside", "nav", "header", "footer", "p", "ul", "ol", "li", "table", "h1", "h2", "h3", "h4", "h5", "h6"}
    )

    def has_block_descendant(el: Element) -> bool:
        for ch in el.children:
            if isinstance(ch, Element):
                if ch.tag in BLOCK_CHILD_TAGS or has_block_descendant(ch):
                    return True
        return False

    def walk_other_blocks(node: Element, inherited_role: str = "NEUTRAL") -> None:
        if id(node) in ver_cards or id(node) in footer_ids or node.tag in IGNORED_TEXT_TAGS:
            return
        pending_role = inherited_role
        for child in node.children:
            if not isinstance(child, Element):
                continue
            if id(child) in ver_cards or id(child) in footer_ids or child.tag in IGNORED_TEXT_TAGS:
                continue
            if child.tag in ("h1", "h2", "h3", "h4", "h5", "h6") or child.has_class("sec-title"):
                htext = clean_inline_md(child.text_content())
                analyze_text_block(
                    rel=rel,
                    line=child.line,
                    raw_text=htext,
                    target_ver=target_ver,
                    default_role="NEUTRAL",
                    is_current_card=False,
                    pkg=pkg,
                    fails=fails,
                    twelve_records=twelve_records,
                )
                if BLOCK_CURRENT_HEADING_RE.search(htext) and not SEMVER_RE.search(htext):
                    pending_role = "CURRENT"
                else:
                    pending_role = "NEUTRAL"
                continue
            if child.tag in ("p", "li") or (child.tag in ("div", "td", "th", "dd", "dt", "blockquote") and not has_block_descendant(child)):
                btext = clean_inline_md(child.text_content())
                analyze_text_block(
                    rel=rel,
                    line=child.line,
                    raw_text=btext,
                    target_ver=target_ver,
                    default_role=pending_role,
                    is_current_card=False,
                    pkg=pkg,
                    fails=fails,
                    twelve_records=twelve_records,
                )
                if BLOCK_CURRENT_LEADIN_RE.search(btext) and not SEMVER_RE.search(btext):
                    pending_role = "CURRENT"
                elif pending_role == "CURRENT":
                    pending_role = "NEUTRAL"
                continue
            walk_other_blocks(child, pending_role)

    walk_other_blocks(doc)


def parse_markdown_blocks(text: str) -> list[tuple[int, str, str]]:
    """Group soft-wrapped Markdown lines into logical blocks to catch cross-line contexts."""
    blocks: list[tuple[int, str, str]] = []
    lines = text.splitlines()
    in_fence = False
    cur_kind: str | None = None
    cur_line = 0
    cur_buf: list[str] = []

    def flush() -> None:
        nonlocal cur_kind, cur_line, cur_buf
        if cur_kind is not None and cur_buf:
            blocks.append((cur_line, cur_kind, "\n".join(cur_buf)))
        cur_kind = None
        cur_line = 0
        cur_buf = []

    for lineno, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            flush()
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if not stripped:
            flush()
            continue
        hm = MD_HEADING_RE.match(line)
        if hm:
            flush()
            blocks.append((lineno, "heading", hm.group(2).strip()))
            continue
        if stripped.startswith("|") and stripped.endswith("|"):
            flush()
            blocks.append((lineno, "table_row", stripped))
            continue
        lm = MD_LIST_RE.match(line)
        if lm:
            flush()
            cur_kind = "list_item"
            cur_line = lineno
            cur_buf = [lm.group(1).strip()]
            continue
        # Continuation line for paragraph or list_item
        if cur_kind is None:
            cur_kind = "paragraph"
            cur_line = lineno
        cur_buf.append(stripped)

    flush()
    return blocks


def inspect_markdown_surface(
    rel: str,
    text: str,
    target_ver: str,
    pkg: PackageInspector,
    fails: list[str],
    twelve_records: list[TwelveLineRecord],
) -> None:
    if rel == "README.md":
        ver_badges: list[tuple[int, str, str]] = []
        for lineno, line_str in enumerate(text.splitlines(), 1):
            for bm in MD_BADGE_RE.finditer(line_str):
                alt, img_url = bm.group(1), urllib.parse.unquote(bm.group(2))
                if "版本" in alt or "版本" in img_url:
                    ver_badges.append((lineno, alt, img_url))
        if len(ver_badges) == 0:
            fails.append(f"{rel}: 缺少顶部版本徽章（[![版本 ...](...)])")
        elif len(ver_badges) > 1:
            lines_str = ", ".join(str(b[0]) for b in ver_badges)
            fails.append(f"{rel}: 版本徽章重复（共 {len(ver_badges)} 处，行 {lines_str}），必须恰为 1 处")
        for lineno, alt, img_url in ver_badges:
            if lineno > README_BADGE_MAX_LINE:
                fails.append(
                    f"{rel}:{lineno} 版本徽章未位于文件顶部区域（要求在首 {README_BADGE_MAX_LINE} 行内，实际在第 {lineno} 行）: {alt}"
                )
            if re.search(r"(?:整仓|模块)", alt) or re.search(r"(?:整仓|模块)", img_url):
                fails.append(
                    f"{rel}:{lineno} 口径错误：本仓 README 版本徽章使用了 12 线整仓／模块号而非本包 v{target_ver}: {alt}"
                )
            else:
                alt_vers = SEMVER_RE.findall(alt)
                url_vers = SEMVER_RE.findall(img_url)
                if not alt_vers or not url_vers:
                    fails.append(
                        f"{rel}:{lineno} 版本徽章缺少有效三段式版本号: alt={alt!r}, url={img_url!r}"
                    )
                else:
                    bad = sorted({v for v in alt_vers + url_vers if v != target_ver})
                    if bad:
                        fails.append(
                            f"{rel}:{lineno} 版本徽章版本号与目标版本 v{target_ver} 不一致 {bad}: {alt}"
                        )

    blocks = parse_markdown_blocks(text)
    pending_role = "NEUTRAL"
    for lineno, kind, content in blocks:
        # Skip badge-only lines already checked structurally above
        if rel == "README.md" and kind == "paragraph" and MD_BADGE_RE.search(content):
            stripped_badges = MD_BADGE_RE.sub("", content).strip()
            if not stripped_badges:
                continue
        if kind == "heading":
            analyze_text_block(
                rel=rel,
                line=lineno,
                raw_text=content,
                target_ver=target_ver,
                default_role="NEUTRAL",
                is_current_card=False,
                pkg=pkg,
                fails=fails,
                twelve_records=twelve_records,
            )
            if BLOCK_CURRENT_HEADING_RE.search(content) and not SEMVER_RE.search(content):
                pending_role = "CURRENT"
            else:
                pending_role = "NEUTRAL"
            continue

        analyze_text_block(
            rel=rel,
            line=lineno,
            raw_text=content,
            target_ver=target_ver,
            default_role=pending_role,
            is_current_card=False,
            pkg=pkg,
            fails=fails,
            twelve_records=twelve_records,
        )
        cleaned_content = clean_inline_md(content)
        if BLOCK_CURRENT_LEADIN_RE.search(cleaned_content) and not SEMVER_RE.search(cleaned_content):
            pending_role = "CURRENT"
        elif pending_role == "CURRENT":
            pending_role = "NEUTRAL"


def verify_surfaces(root: Path, target_ver: str) -> tuple[list[str], list[TwelveLineRecord]]:
    fails: list[str] = []
    twelve_records: list[TwelveLineRecord] = []

    if not STRICT_SEMVER_RE.fullmatch(target_ver):
        return ([f"目标版本号格式非法（必须为严格三段式 X.Y.Z）: {target_ver}"], twelve_records)

    pkg = PackageInspector(root)
    fails.extend(pkg.load_errors)

    for rel, fmt in SURFACES:
        path = root / rel
        if path.is_symlink():
            fails.append(f"{rel}: 公布面文件不得为符号链接")
            continue
        if not path.is_file():
            fails.append(f"{rel}: 受检公布面文件不存在")
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            fails.append(f"{rel}: 读取失败: {exc}")
            continue

        # Rule 2A: retired paths
        check_retired_paths(rel, text, fails)

        # Rule 2B + 2C: structural & attribution-aware checks
        if fmt == "html":
            inspect_html_surface(rel, text, target_ver, pkg, fails, twelve_records)
        else:
            inspect_markdown_surface(rel, text, target_ver, pkg, fails, twelve_records)

    # Cross-surface consistency for CURRENT explicitly attributed 12-line numbers (HISTORICAL excluded; never compared against target_ver)
    for kind in ("整仓", "模块"):
        recs = [r for r in twelve_records if r.kind == kind and r.role == "CURRENT"]
        distinct = sorted({r.version for r in recs})
        if len(distinct) > 1:
            detail = "；".join(f"{r.rel}:{r.line}={r.version}" for r in recs)
            fails.append(f"12 线{kind}号跨面不一致（取值 {distinct}）：{detail}")

    return (fails, twelve_records)


def main() -> int:
    if len(sys.argv) != 3:
        print("用法: verify-surfaces.py <repo_root> <target_version>")
        return 2
    root = Path(sys.argv[1]).resolve()
    raw_ver = sys.argv[2]
    target_ver = raw_ver[1:] if raw_ver.startswith("v") else raw_ver
    if not STRICT_SEMVER_RE.fullmatch(target_ver):
        print(f"FAIL: 非法版本号参数（必须严格为三段号 X.Y.Z）: {raw_ver}")
        return 2

    fails, twelve_records = verify_surfaces(root, target_ver)
    if fails:
        for msg in fails:
            print(f"FAIL: {msg}")
        return 1

    current_twelve = [r for r in twelve_records if r.role == "CURRENT"]
    repo_vers = sorted({r.version for r in current_twelve if r.kind == "整仓"})
    mod_vers = sorted({r.version for r in current_twelve if r.kind == "模块"})
    twelve_summary = ""
    if repo_vers or mod_vers:
        twelve_summary = (
            f"；12 线显名引用跨面一致（整仓 {'/'.join(repo_vers) or '-'}，"
            f"模块 {'/'.join(mod_vers) or '-'}，共 {len(current_twelve)} 处）"
        )
    print(
        f"OK: 五处本地公布面（site/versions.html、site/index.html、site/features.html、"
        f"site/doc/skill-setup.md、README.md）扫描通过：无已下线路径、结构完整、本包版本对齐 v{target_ver}、"
        f"自查指引可执行{twelve_summary}（注：仅代表受检本地文件，不代表线上站点已同步）"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
