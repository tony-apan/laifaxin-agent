#!/usr/bin/env python3
"""Regression test suite for tools/verify-surfaces.py and tools/verify-release.sh."""
# 注：本文件测试夹具中的整仓/模块版本号（如 1.6.13/1.6.11 与 1.6.12/1.6.10）为合成示例号对，仅用于跨面一致性与变异检出测试，不代表现行版本、无需随 12 线发版滚动。
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
VERIFY_SURFACES_PATH = TOOLS_DIR / "verify-surfaces.py"
VERIFY_RELEASE_SH = TOOLS_DIR / "verify-release.sh"

_spec = importlib.util.spec_from_file_location("verify_surfaces", VERIFY_SURFACES_PATH)
assert _spec is not None and _spec.loader is not None
vs = importlib.util.module_from_spec(_spec)
sys.modules["verify_surfaces"] = vs
_spec.loader.exec_module(vs)


def build_clean_fixture(
    root: Path,
    *,
    versions_html: str | None = None,
    index_html: str | None = None,
    features_html: str | None = None,
    skill_setup_md: str | None = None,
    readme_md: str | None = None,
    skill_md: str | None = None,
) -> None:
    (root / "site" / "doc").mkdir(parents=True, exist_ok=True)
    (root / "laifaxin" / "references").mkdir(parents=True, exist_ok=True)
    (root / "laifaxin" / "scripts").mkdir(parents=True, exist_ok=True)

    (root / "laifaxin" / "SKILL.md").write_text(
        skill_md
        if skill_md is not None
        else "---\nname: laifaxin\n---\n# 来发信开放服务\n需要 Python 3.10+。\n",
        encoding="utf-8",
    )
    (root / "laifaxin" / "references" / "api-catalog.json").write_text(
        json.dumps({"endpoints": []}, ensure_ascii=False),
        encoding="utf-8",
    )
    (root / "laifaxin" / "scripts" / "laifaxin.py").write_text("# client\n", encoding="utf-8")

    default_versions = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>版本</title>
<meta name="description" content="来发信官方技能（laifaxin-agent）的版本记录：当前分发版本 v6.1.32、历史版本 v6.1.28–v6.1.31 说明。">
</head>
<body>
<div class="wrap">
  <section>
    <div class="ver">
      <div class="head">
        <span class="num">v6.1.32</span>
        <span class="badge">当前分发版本</span>
        <span class="date">2026 年 12 月发布</span>
      </div>
      <ul>
        <li><b>滚动直拉分发说明。</b>上述安装命令未指定版本标签，按仓库默认分支内容安装，安装结果可能随仓库更新而变化。本页与 GitHub Release 中的版本号用于标识发布记录；它们不单独证明本地安装内容对应某个发布版本。本地实际内容以安装文件为准。</li>
        <li><b>版本自查口径。</b>本包（<code>laifaxin-agent</code>）包内不写版本号；当前发布版本以本页 <code>v6.1.32</code> 条目与 GitHub Release 记录为准，本地所装内容以实际安装文件为准。另注：另一分发包「贸知事技能整仓（<code>tony-apan/maozhishi-skills</code>）／来发信获客模块」的现行版本为整仓 <code>1.6.13</code>／模块 <code>1.6.11</code>，该编号归属另一分发包，不作为本包自查依据。</li>
        <li><b>历史 Release 资产说明。</b><code>tony-apan/laifaxin-agent</code> 仓库 v6.1.28 至 v6.1.32 的 GitHub Release 附件资产均为 0，仅保留版本变更记录，不提供 Release 下载。</li>
      </ul>
    </div>
    <div class="ver">
      <div class="head">
        <span class="num">v6.1.31</span>
        <span class="date">2026 年 12 月发布</span>
      </div>
      <ul>
        <li>历史版本说明。</li>
      </ul>
    </div>
  </section>
  <section>
    <div class="sec-title">查 看 自 己 的 版 本</div>
    <p class="plain">本包（<code>laifaxin-agent</code>）包内文件（含 <code>SKILL.md</code> 与接口目录）不写版本号，无法通过在包内查找版本号确认版本。发布记录以本页当前条目 <code>v6.1.32</code> 与 GitHub Release 为准。</p>
  </section>
  <footer>
    <span>来发信</span>
    <span>Skill v6.1.32</span>
  </footer>
</div>
</body>
</html>
"""
    default_index = """<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><meta name="description" content="首页"></head>
<body>
<div class="wrap">
  <p>安装命令：npx skills add tony-apan/laifaxin-agent -g -y</p>
  <footer><span>Skill v6.1.32</span></footer>
</div>
</body>
</html>
"""
    default_features = """<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><meta name="description" content="功能"></head>
<body>
<div class="wrap">
  <p>功能说明</p>
  <footer><span>Skill v6.1.32</span></footer>
</div>
</body>
</html>
"""
    default_setup = """# 来发信 Skill 安装说明

运行环境需要 Python 3.10 或以上版本。

## 分发结构（事实）

来发信官方 Agent 技能本体通过 `tony-apan/laifaxin-agent` 分发（本包当前发布版本：`v6.1.32`；另注：另一分发包贸知事技能整仓 `tony-apan/maozhishi-skills`／来发信获客模块现行版本为整仓 `1.6.13`／模块 `1.6.11`）。
"""
    default_readme = """# 来发信-外贸获客与开发信助手

[![版本 v6.1.32](https://img.shields.io/badge/%E7%89%88%E6%9C%AC-v6.1.32-1B6DE0?style=flat-square)](https://agent.laifa.xin/versions.html) [![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-607D8B?style=flat-square)](#技术资料)

本包（`tony-apan/laifaxin-agent`）当前发布版本为 `v6.1.32`；本仓库 GitHub Release（v6.1.28–v6.1.32）附件资产均为 0。另一分发包「贸知事技能整仓（`tony-apan/maozhishi-skills`）／来发信获客模块」现行版本为整仓 `1.6.13`／模块 `1.6.11`，归属该另一分发包，不作本包自查依据。
"""

    (root / "site" / "versions.html").write_text(
        versions_html if versions_html is not None else default_versions, encoding="utf-8"
    )
    (root / "site" / "index.html").write_text(
        index_html if index_html is not None else default_index, encoding="utf-8"
    )
    (root / "site" / "features.html").write_text(
        features_html if features_html is not None else default_features, encoding="utf-8"
    )
    (root / "site" / "doc" / "skill-setup.md").write_text(
        skill_setup_md if skill_setup_md is not None else default_setup, encoding="utf-8"
    )
    (root / "README.md").write_text(
        readme_md if readme_md is not None else default_readme, encoding="utf-8"
    )


class TestVerifySurfacesRegression(unittest.TestCase):
    def test_clean_baseline_with_consistent_12line_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            fails, twelve = vs.verify_surfaces(root, "6.1.32")
            self.assertEqual(fails, [], f"unexpected fails: {fails}")
            self.assertGreaterEqual(len(twelve), 6)

    # --- Five mandatory regression cases from 返修 1 ---
    def test_required_1_chinese_comma_history_list_no_false_positive(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            p = root / "README.md"
            p.write_text(
                p.read_text(encoding="utf-8") + "\n当前版本 v6.1.32；历史版本 v6.1.31，v6.1.30。\n",
                encoding="utf-8",
            )
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertEqual(fails, [], f"中文逗号历史列表不应误报: {fails}")

    def test_required_2_historical_card_current_phrase_no_false_positive(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            txt = vh.read_text(encoding="utf-8").replace(
                "<li>历史版本说明。</li>",
                "<li>发布时当前版本为 v6.1.31，后续已迭代。</li>",
            )
            vh.write_text(txt, encoding="utf-8")
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertEqual(fails, [], f"历史卡内回顾句不应误报: {fails}")

    def test_required_3_current_card_with_lishi_word_and_wrong_ver_must_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            txt = vh.read_text(encoding="utf-8").replace(
                "<li><b>历史 Release 资产说明。</b>",
                "<li><b>历史背景说明。</b>本包发布号为 v6.1.31。</li>\n        <li><b>历史 Release 资产说明。</b>",
            )
            vh.write_text(txt, encoding="utf-8")
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(
                any("v6.1.31" in f for f in fails),
                f"当前卡内含「历史」二字但写错本包号必须检出，实际: {fails}",
            )

    def test_required_4_multiline_context_html_and_markdown_must_fail(self) -> None:
        # Case 4a: HTML <p> split across two lines
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            idx = root / "site" / "index.html"
            idx.write_text(
                idx.read_text(encoding="utf-8").replace(
                    "<p>安装命令：npx skills add tony-apan/laifaxin-agent -g -y</p>",
                    "<p>当前分发版本：\n  v6.1.31</p>",
                ),
                encoding="utf-8",
            )
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(
                any("v6.1.31" in f and "site/index.html" in f for f in fails),
                f"HTML 跨行语境必须检出，实际: {fails}",
            )

        # Case 4b: Markdown soft-wrap split across two lines
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            rd = root / "README.md"
            rd.write_text(
                rd.read_text(encoding="utf-8") + "\n当前分发版本为\nv6.1.31\n",
                encoding="utf-8",
            )
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(
                any("v6.1.31" in f and "README.md" in f for f in fails),
                f"Markdown 跨行语境必须检出，实际: {fails}",
            )

        # Case 4c: Markdown heading followed by version paragraph
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            rd = root / "README.md"
            rd.write_text(
                rd.read_text(encoding="utf-8") + "\n### 当前分发版本\n\nv6.1.31\n",
                encoding="utf-8",
            )
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(
                any("v6.1.31" in f and "README.md" in f for f in fails),
                f"Markdown 标题跨段语境必须检出，实际: {fails}",
            )

    def test_required_5_dependency_version_same_line_no_false_positive(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            rd = root / "README.md"
            rd.write_text(
                rd.read_text(encoding="utf-8")
                + "\n当前版本 v6.1.32，运行需要 Python 3.11（实测 Python 3.11.9、Node.js 20.11.0）。\n",
                encoding="utf-8",
            )
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertEqual(fails, [], f"同行依赖版本不应误伤: {fails}")

    # --- Attribution & Cross-surface 12-line consistency tests ---
    def test_12line_cross_surface_mismatch_must_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            ss = root / "site" / "doc" / "skill-setup.md"
            ss.write_text(
                ss.read_text(encoding="utf-8").replace("1.6.13", "1.6.12").replace("1.6.11", "1.6.10"),
                encoding="utf-8",
            )
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(any("12 线整仓号跨面不一致" in f for f in fails), f"实际: {fails}")
            self.assertTrue(any("12 线模块号跨面不一致" in f for f in fails), f"实际: {fails}")

    def test_12line_unattributed_or_misbound_must_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            idx = root / "site" / "index.html"
            idx.write_text(
                idx.read_text(encoding="utf-8").replace("Skill v6.1.32", "整仓 1.6.13／模块 1.6.11"),
                encoding="utf-8",
            )
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(any("口径错误" in f and "site/index.html" in f for f in fails), f"实际: {fails}")

    def test_12line_used_as_selfcheck_basis_must_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            txt = vh.read_text(encoding="utf-8").replace(
                "发布记录以本页当前条目 <code>v6.1.32</code> 与 GitHub Release 为准。",
                "查看本地客户端版本时，请核对模块版本 1.6.11（贸知事技能整仓 1.6.13）。",
            )
            vh.write_text(txt, encoding="utf-8")
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(any("用作本包自查依据" in f for f in fails), f"实际: {fails}")
            self.assertTrue(any("自查不可执行" in f for f in fails), f"实际: {fails}")

    # --- Self-check executability tests ---
    def test_selfcheck_pointing_to_skill_md_must_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            txt = vh.read_text(encoding="utf-8").replace(
                "发布记录以本页当前条目 <code>v6.1.32</code> 与 GitHub Release 为准。",
                "也可以打开技能文件夹里的 SKILL.md 核对版本号。",
            )
            vh.write_text(txt, encoding="utf-8")
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(
                any("自查不可执行" in f and "SKILL.md" in f for f in fails),
                f"指引去 SKILL.md 核对版本号必须 FAIL，实际: {fails}",
            )

    # --- Structural HTML/Markdown assertions ---
    def test_structural_duplicate_current_card_must_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            txt = vh.read_text(encoding="utf-8").replace(
                '<span class="num">v6.1.31</span>',
                '<span class="num">v6.1.31</span><span class="badge">当前版本</span>',
            )
            vh.write_text(txt, encoding="utf-8")
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(any("当前版本声明卡片重复" in f for f in fails), f"实际: {fails}")

    def test_structural_missing_footer_and_unclosed_div_must_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            idx = root / "site" / "index.html"
            idx.write_text(
                idx.read_text(encoding="utf-8").replace("<footer><span>Skill v6.1.32</span></footer>", "<div class='broken'>"),
                encoding="utf-8",
            )
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(any("缺少 <footer>" in f for f in fails), f"实际: {fails}")
            self.assertTrue(any("HTML 结构错误" in f for f in fails), f"实际: {fails}")

    def test_release_range_missing_target_upper_bound_must_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            vh.write_text(
                vh.read_text(encoding="utf-8").replace("v6.1.28 至 v6.1.32", "v6.1.28 至 v6.1.31"),
                encoding="utf-8",
            )
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(any("上界未涵盖目标版本 v6.1.32" in f for f in fails), f"实际: {fails}")

    def test_retired_paths_must_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            rd = root / "README.md"
            rd.write_text(
                rd.read_text(encoding="utf-8")
                + "\n旧链 releases/laifaxin-v6.1.31.zip.sha256 与 /.well-known/skills/index.json\n",
                encoding="utf-8",
            )
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(any("已下线 zip" in f for f in fails), f"实际: {fails}")
            self.assertTrue(any(".well-known" in f for f in fails), f"实际: {fails}")

    def test_structural_missing_current_card_and_missing_target_entry(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            vh.write_text(
                vh.read_text(encoding="utf-8")
                .replace('<span class="badge">当前分发版本</span>', "")
                .replace('<span class="num">v6.1.32</span>', '<span class="num">v6.1.30</span>'),
                encoding="utf-8",
            )
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(any("缺少带当前声明徽章" in f for f in fails), f"实际: {fails}")
            self.assertTrue(any("未找到目标版本条目 v6.1.32" in f for f in fails), f"实际: {fails}")

    def test_structural_class_token_exact_match(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            # Multi-token class="card ver" should work; class="ver-extra" should NOT match .ver
            vh.write_text(
                vh.read_text(encoding="utf-8").replace('<div class="ver">', '<div class="card ver">', 1),
                encoding="utf-8",
            )
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertEqual(fails, [], f"多 class token 应正常识别: {fails}")

            vh.write_text(
                vh.read_text(encoding="utf-8").replace('<div class="card ver">', '<div class="ver-extra">', 1),
                encoding="utf-8",
            )
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(any("缺少带当前声明徽章" in f for f in fails), f"ver-extra 不应匹配 ver: {fails}")

    def test_structural_missing_readme_badge_must_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            rd = root / "README.md"
            rd.write_text(
                rd.read_text(encoding="utf-8").replace(
                    "[![版本 v6.1.32](https://img.shields.io/badge/%E7%89%88%E6%9C%AC-v6.1.32-1B6DE0?style=flat-square)](https://agent.laifa.xin/versions.html)",
                    "",
                ),
                encoding="utf-8",
            )
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(any("缺少顶部版本徽章" in f for f in fails), f"实际: {fails}")

    def test_meta_description_putting_current_ver_in_history_range_must_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            vh.write_text(
                vh.read_text(encoding="utf-8").replace("历史版本 v6.1.28–v6.1.31", "历史版本 v6.1.28–v6.1.32"),
                encoding="utf-8",
            )
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(any("错误包含了目标当前版本" in f for f in fails), f"实际: {fails}")

    def test_package_symlink_in_step2_inspector_must_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            os.symlink(root / "laifaxin" / "SKILL.md", root / "laifaxin" / "evil-link.md")
            fails, _ = vs.verify_surfaces(root, "6.1.32")
            self.assertTrue(any("符号链接" in f for f in fails), f"实际: {fails}")

    # --- Round 3 (Astra targeted review) regression cases A–E ---
    def _run_cli(self, root: Path, ver: str = "6.1.32") -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(VERIFY_SURFACES_PATH), str(root), ver],
            capture_output=True,
            text=True,
        )

    def test_r3_A1_history_enum_then_own_pkg_decl_in_current_card_must_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            vh.write_text(
                vh.read_text(encoding="utf-8").replace(
                    "<li><b>历史 Release 资产说明。</b>",
                    "<li>历史版本 v6.1.31，v6.1.30，本包发布号为 v6.1.31。</li>\n        <li><b>历史 Release 资产说明。</b>",
                ),
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 1, f"历史枚举后段本包声明必须检出: {proc.stdout}")
            self.assertIn("v6.1.31", proc.stdout)

    def test_r3_A2_history_enum_listing_current_ver_must_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            rd = root / "README.md"
            rd.write_text(
                rd.read_text(encoding="utf-8") + "\n当前版本 v6.1.32；历史版本 v6.1.32，v6.1.31。\n",
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 1, f"历史枚举把当版列入历史必须检出: {proc.stdout}")
            self.assertIn("历史版本枚举错误包含了目标当前版本", proc.stdout)

    def test_r3_A3_history_enum_ends_on_non_connector_prose_in_current_card(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            vh.write_text(
                vh.read_text(encoding="utf-8").replace(
                    "<li><b>历史 Release 资产说明。</b>",
                    "<li>历史版本 v6.1.31，v6.1.30，其余请对照 v6.1.31 说明。</li>\n        <li><b>历史 Release 资产说明。</b>",
                ),
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 1, f"历史枚举遇非连接正文后应恢复当前卡角色并检出错号: {proc.stdout}")
            self.assertIn("v6.1.31", proc.stdout)

    def test_r3_B1_current_card_paragraph_body_must_be_scanned(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            vh.write_text(
                vh.read_text(encoding="utf-8").replace(
                    "      </ul>",
                    "      </ul>\n      <p>本包发布号为 v6.1.31。</p>",
                    1,
                ),
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 1, f"当前卡内 <p> 正文不得逃逸: {proc.stdout}")
            self.assertIn("v6.1.31", proc.stdout)

    def test_r3_B2_readme_standalone_own_pkg_decl_must_fail(self) -> None:
        for snippet in ("本包发布号为 v6.1.31。", "本包版本：v6.1.31"):
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                build_clean_fixture(root)
                rd = root / "README.md"
                rd.write_text(rd.read_text(encoding="utf-8") + f"\n{snippet}\n", encoding="utf-8")
                proc = self._run_cli(root)
                self.assertEqual(proc.returncode, 1, f"README 独立段「{snippet}」必须检出: {proc.stdout}")
                self.assertIn("v6.1.31", proc.stdout)

    def test_r3_C1_selfcheck_cross_comma_clause_must_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            rd = root / "README.md"
            rd.write_text(
                rd.read_text(encoding="utf-8") + "\n打开 SKILL.md，核对其中的版本号。\n",
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 1, f"跨逗号自查指令必须检出: {proc.stdout}")
            self.assertIn("自查不可执行", proc.stdout)

    def test_r3_C2_selfcheck_negation_cannot_hide_imperative_directive(self) -> None:
        bad_cases = [
            "SKILL.md 不含版本号但请打开它核对版本号。",
            "SKILL.md 不含版本号，请打开它核对版本号。",
            "SKILL.md 不含版本号，但请打开 SKILL.md 核对版本号。",
        ]
        for sentence in bad_cases:
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                build_clean_fixture(root)
                rd = root / "README.md"
                rd.write_text(rd.read_text(encoding="utf-8") + f"\n{sentence}\n", encoding="utf-8")
                proc = self._run_cli(root)
                self.assertEqual(proc.returncode, 1, f"含否定词但带错误祈使指令「{sentence}」必须检出: {proc.stdout}")
                self.assertIn("自查不可执行", proc.stdout)

        # Pure negative declarative (the finalized surface wording) MUST pass
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            rd = root / "README.md"
            rd.write_text(
                rd.read_text(encoding="utf-8")
                + "\n本包未提供可用于识别本包发布版本的包内版本字段，不能通过读取 SKILL.md 或接口目录中的版本字段确认所装发布版本。\n",
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 0, f"纯否定陈述句不应误报: {proc.stdout}")

    def test_r3_C3_file_has_version_rejects_bare_numbers_deps_and_history_examples(self) -> None:
        # Bare number, unknown dep, dep version label, and historical example must NOT count as version declarations
        fake_skill_md = (
            "---\nname: laifaxin\n---\n"
            "# 来发信开放服务\n"
            "错误码示例 5.2.1，内网地址段 10.0.1，裸号 6.1.32。\n"
            "运行环境需要 Python 3.11.9（Python 版本：3.11.9），兼容 Node.js 20.11.0，需要 requests 版本：2.31.0。\n"
            "历史版本：v6.1.30；例如 v6.1.31 曾修复过问题；示例：版本号 6.1.32。\n"
        )
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root, skill_md=fake_skill_md)
            rd = root / "README.md"
            rd.write_text(
                rd.read_text(encoding="utf-8") + "\n打开 SKILL.md，核对其中的版本号。\n",
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 1, f"裸数字/依赖号/历史示例不得当作有效版本字段: {proc.stdout}")
            self.assertIn("自查不可执行", proc.stdout)

            # Direct check on PackageInspector
            pkg = vs.PackageInspector(root)
            ok_any, _ = pkg.file_has_version("SKILL.md", None)
            ok_spec, _ = pkg.file_has_version("SKILL.md", "6.1.32")
            self.assertFalse(ok_any)
            self.assertFalse(ok_spec)

        # Genuine version field declaration MUST be recognized
        real_skill_md = "---\nname: laifaxin\nversion: 6.1.32\n---\n# 来发信开放服务\n"
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root, skill_md=real_skill_md)
            pkg = vs.PackageInspector(root)
            ok_any, _ = pkg.file_has_version("SKILL.md", None)
            ok_match, _ = pkg.file_has_version("SKILL.md", "6.1.32")
            ok_mismatch, _ = pkg.file_has_version("SKILL.md", "6.1.31")
            self.assertTrue(ok_any)
            self.assertTrue(ok_match)
            self.assertFalse(ok_mismatch)

    def test_r3_D1_12line_historical_prose_excluded_from_current_consistency(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            rd = root / "README.md"
            rd.write_text(
                rd.read_text(encoding="utf-8") + "\n贸知事历史版本：整仓 1.6.12／模块 1.6.10。\n",
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 0, f"12 线历史版本正文不得进入当前一致性报错: {proc.stdout}")

    def test_r3_D2_12line_in_historical_card_role_vs_misbinding(self) -> None:
        # Attributed 12-line version inside historical card -> PASS (not checked against current 1.6.13/1.6.11)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            vh.write_text(
                vh.read_text(encoding="utf-8").replace(
                    "<li>历史版本说明。</li>",
                    "<li>同期另一分发包贸知事技能整仓为整仓 1.6.12／模块 1.6.10。</li>",
                ),
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 0, f"历史卡内显名 12 线号不应触发当前一致性报错: {proc.stdout}")

        # Misbound 12-line version inside historical card (written as own-package version) -> MUST FAIL
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            vh.write_text(
                vh.read_text(encoding="utf-8").replace(
                    "<li>历史版本说明。</li>",
                    "<li>本包版本为整仓 1.6.12／模块 1.6.10。</li>",
                ),
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 1, f"历史卡内把 12 线号写成本包版本必须按混用判 FAIL: {proc.stdout}")
            self.assertIn("口径错误", proc.stdout)

    def test_r3_E1_all_three_html_footers_require_own_current_version_slot(self) -> None:
        for rel in ("site/versions.html", "site/index.html", "site/features.html"):
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                build_clean_fixture(root)
                p = root / rel
                p.write_text(
                    p.read_text(encoding="utf-8").replace("Skill v6.1.32", "来发信开放服务"),
                    encoding="utf-8",
                )
                proc = self._run_cli(root)
                self.assertEqual(proc.returncode, 1, f"{rel} 页脚缺本包版本号必须 FAIL: {proc.stdout}")
                self.assertIn("缺少本包当前版本槽位", proc.stdout)

    def test_r3_E2_versions_meta_description_must_contain_current_version(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            vh.write_text(
                vh.read_text(encoding="utf-8").replace(
                    'content="来发信官方技能（laifaxin-agent）的版本记录：当前分发版本 v6.1.32、历史版本 v6.1.28–v6.1.31 说明。"',
                    'content="来发信官方技能（laifaxin-agent）的版本记录与更新说明。"',
                ),
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 1, f"versions meta description 缺本包当前版本必须 FAIL: {proc.stdout}")
            self.assertIn("缺少本包当前版本号", proc.stdout)

    def test_r3_E3_card_dedup_key_normalizes_v_prefix(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            vh.write_text(
                vh.read_text(encoding="utf-8").replace(
                    '<span class="num">v6.1.31</span>',
                    '<span class="num">6.1.32</span>',
                ),
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 1, f"v6.1.32 与 6.1.32 卡片去重键必须视为重复: {proc.stdout}")
            self.assertIn("版本卡片版本号重复", proc.stdout)

    def test_r3_E4_readme_badge_must_be_in_top_region(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            rd = root / "README.md"
            badge = "[![版本 v6.1.32](https://img.shields.io/badge/%E7%89%88%E6%9C%AC-v6.1.32-1B6DE0?style=flat-square)](https://agent.laifa.xin/versions.html)"
            lines = rd.read_text(encoding="utf-8").replace(badge, "").splitlines()
            lines.extend([""] * 12)
            lines.append(badge)
            rd.write_text("\n".join(lines) + "\n", encoding="utf-8")
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 1, f"README 版本徽章不在首 10 行顶部区域必须 FAIL: {proc.stdout}")
            self.assertIn("未位于文件顶部区域", proc.stdout)

    # --- Round 4 (Astra final review) regression cases ---
    def test_r4_C1_fenced_yaml_version_example_must_not_count(self) -> None:
        fenced_skill_md = (
            "---\nname: laifaxin\n---\n"
            "# 来发信开放服务\n"
            "```yaml\n"
            "version: 6.1.32\n"
            "```\n"
        )
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root, skill_md=fenced_skill_md)
            rd = root / "README.md"
            rd.write_text(
                rd.read_text(encoding="utf-8") + "\n打开 SKILL.md，核对其中的版本号。\n",
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 1, f"围栏内 yaml 示例不得当作版本字段: {proc.stdout}")
            self.assertIn("自查不可执行", proc.stdout)
            self.assertEqual(vs.extract_declared_versions(fenced_skill_md, "SKILL.md"), set())

    def test_r4_C2_nested_yaml_version_must_not_count(self) -> None:
        nested_cases = [
            "---\nname: laifaxin\ndependencies:\n  helper:\n    version: 6.1.32\n---\n# 来发信\n",
            "---\nname: laifaxin\ndependencies.helper.version: 6.1.32\n---\n# 来发信\n",
        ]
        for content in nested_cases:
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                build_clean_fixture(root, skill_md=content)
                rd = root / "README.md"
                rd.write_text(
                    rd.read_text(encoding="utf-8") + "\n打开 SKILL.md，核对其中的版本号。\n",
                    encoding="utf-8",
                )
                proc = self._run_cli(root)
                self.assertEqual(proc.returncode, 1, f"YAML 嵌套 version 不得当作本包声明: {proc.stdout}")
                self.assertIn("自查不可执行", proc.stdout)
                self.assertEqual(vs.extract_declared_versions(content, "SKILL.md"), set())

    def test_r4_C3_invalid_json_and_array_json_must_not_count(self) -> None:
        bad_json_cases = [
            '{"version": "6.1.32", broken',
            '{\n"version": "6.1.32",\nbroken\n',
            '[{"version": "6.1.32"}]',
            '[\n  {\n    "version": "6.1.32"\n  }\n]',
        ]
        for payload in bad_json_cases:
            # 1) As SKILL.md content via actual CLI scan
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                build_clean_fixture(root, skill_md=payload)
                rd = root / "README.md"
                rd.write_text(
                    rd.read_text(encoding="utf-8") + "\n打开 SKILL.md，核对其中的版本号。\n",
                    encoding="utf-8",
                )
                proc = self._run_cli(root)
                self.assertEqual(proc.returncode, 1, f"SKILL.md 无效/数组 JSON 不得当作版本字段 ({payload!r}): {proc.stdout}")
                self.assertIn("自查不可执行", proc.stdout)

            # 2) As api-catalog.json content via actual CLI scan (no full-text fallback)
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                build_clean_fixture(root)
                (root / "laifaxin" / "references" / "api-catalog.json").write_text(payload, encoding="utf-8")
                rd = root / "README.md"
                rd.write_text(
                    rd.read_text(encoding="utf-8") + "\n打开 api-catalog.json，核对其中的版本号。\n",
                    encoding="utf-8",
                )
                proc = self._run_cli(root)
                self.assertEqual(proc.returncode, 1, f".json 无效/数组 JSON 不得回退全文本搜索 ({payload!r}): {proc.stdout}")
                self.assertIn("自查不可执行", proc.stdout)

    def test_r4_C4_cross_line_example_context_demotes_version_field(self) -> None:
        example_cases = [
            "---\nname: laifaxin\n---\n示例配置如下：\n\nversion: 6.1.32\n",
            "---\nname: laifaxin\n---\n例如，某个技能头部会写：\n---\nname: demo\nversion: 6.1.32\n---\n",
            "---\nname: laifaxin\n---\n## 示例配置\n\nname: demo\nversion: 6.1.32\n",
        ]
        for content in example_cases:
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                build_clean_fixture(root, skill_md=content)
                rd = root / "README.md"
                rd.write_text(
                    rd.read_text(encoding="utf-8") + "\n打开 SKILL.md，核对其中的版本号。\n",
                    encoding="utf-8",
                )
                proc = self._run_cli(root)
                self.assertEqual(proc.returncode, 1, f"跨行示例语境应使 version 字段失效: {proc.stdout}")
                self.assertIn("自查不可执行", proc.stdout)

    def test_r4_C5_positive_top_level_yaml_and_json_object_recognized(self) -> None:
        # Top-level YAML version in SKILL.md -> recognized (CLI PASS)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(
                root,
                skill_md="---\nname: laifaxin\nversion: 6.1.32\n---\n# 来发信开放服务\n",
            )
            rd = root / "README.md"
            rd.write_text(
                rd.read_text(encoding="utf-8") + "\n打开 SKILL.md，核对其中的版本号。\n",
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 0, f"顶格 YAML version: 6.1.32 应正常识别: {proc.stdout}")

        # Top-level JSON object version in api-catalog.json -> recognized (CLI PASS)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            (root / "laifaxin" / "references" / "api-catalog.json").write_text(
                json.dumps({"endpoints": [], "version": "6.1.32"}, ensure_ascii=False),
                encoding="utf-8",
            )
            rd = root / "README.md"
            rd.write_text(
                rd.read_text(encoding="utf-8") + "\n打开 api-catalog.json，核对其中的版本号。\n",
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 0, f"顶层 JSON 对象 version 字段应正常识别: {proc.stdout}")

    def test_r4_D1_historical_card_explicit_current_12line_mismatch_must_fail(self) -> None:
        bad_current_lines = [
            "<li>另注：另一分发包贸知事技能整仓现行版本为整仓 1.6.12／模块 1.6.10。</li>",
            "<li>另注：另一分发包贸知事技能整仓当前版本为整仓 1.6.12／模块 1.6.10。</li>",
            "<li>另一分发包贸知事技能整仓目前为整仓 1.6.12／模块 1.6.10。</li>",
        ]
        for li in bad_current_lines:
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                build_clean_fixture(root)
                vh = root / "site" / "versions.html"
                vh.write_text(
                    vh.read_text(encoding="utf-8").replace("<li>历史版本说明。</li>", li),
                    encoding="utf-8",
                )
                proc = self._run_cli(root)
                self.assertEqual(proc.returncode, 1, f"历史卡显式当前 12 线引用不一致必须 FAIL ({li}): {proc.stdout}")
                self.assertIn("12 线整仓号跨面不一致", proc.stdout)
                self.assertIn("12 线模块号跨面不一致", proc.stdout)

        # Matching current 12-line version inside historical card -> PASS
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            vh = root / "site" / "versions.html"
            vh.write_text(
                vh.read_text(encoding="utf-8").replace(
                    "<li>历史版本说明。</li>",
                    "<li>另注：另一分发包贸知事技能整仓现行版本为整仓 1.6.13／模块 1.6.11。</li>",
                ),
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 0, f"历史卡显式当前 12 线引用与现行一致应 PASS: {proc.stdout}")

    def test_r4_D2_historical_card_contemporaneous_and_retrospective_pass(self) -> None:
        ok_lines = [
            "<li>同期另一分发包贸知事技能整仓为整仓 1.6.12／模块 1.6.10。</li>",
            "<li>发布时当前版本为 v6.1.31，后续已迭代。</li>",
            "<li>发布时当前版本为整仓 1.6.12／模块 1.6.10（属另一分发包贸知事技能整仓）。</li>",
            "<li>本版发布时，另一分发包贸知事技能整仓的当前版本为整仓 1.6.12／模块 1.6.10。</li>",
        ]
        for li in ok_lines:
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                build_clean_fixture(root)
                vh = root / "site" / "versions.html"
                vh.write_text(
                    vh.read_text(encoding="utf-8").replace("<li>历史版本说明。</li>", li),
                    encoding="utf-8",
                )
                proc = self._run_cli(root)
                self.assertEqual(proc.returncode, 0, f"历史卡同期/回顾表述不应误报 ({li}): {proc.stdout}")

    def test_r4_skill_setup_release_range_checked(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            ss = root / "site" / "doc" / "skill-setup.md"
            ss.write_text(
                ss.read_text(encoding="utf-8")
                + "\n本仓库 v6.1.28 至 v6.1.32 的 GitHub Release 未上传安装包附件。\n",
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 0, f"带目标上界的 Release 范围说明应 PASS: {proc.stdout}")

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root)
            ss = root / "site" / "doc" / "skill-setup.md"
            ss.write_text(
                ss.read_text(encoding="utf-8")
                + "\n本仓库 v6.1.28 至 v6.1.31 的 GitHub Release 未上传安装包附件。\n",
                encoding="utf-8",
            )
            proc = self._run_cli(root)
            self.assertEqual(proc.returncode, 1, f"遗漏目标上界的 Release 范围说明应 FAIL: {proc.stdout}")
            self.assertIn("上界未涵盖目标版本 v6.1.32", proc.stdout)

    # --- Round 5 (Astra final review #2) regression cases ---
    def test_r5_C_invalid_array_leading_text_extract_empty(self) -> None:
        # Exact Astra counterexample: two-line SKILL.md "[" + "version: 6.1.32"
        counterexample = "[\nversion: 6.1.32"
        self.assertEqual(
            vs.extract_declared_versions(counterexample, "SKILL.md"),
            set(),
            "无效数组式 SKILL.md（「[」＋「version: 6.1.32」）不得回退逐行扫描",
        )
        variants = [
            "[\nversion: 6.1.32\n",
            "  [\nversion: 6.1.32\n",
            "\ufeff[\nversion: 6.1.32\n",
            '[\n  {"version": "6.1.32"\nversion: 6.1.32\n',
            "{\nversion: 6.1.32\n",
        ]
        for payload in variants:
            self.assertEqual(
                vs.extract_declared_versions(payload, "SKILL.md"),
                set(),
                f"以 '[' 或 '{{' 开头的无效非 JSON 文本不得提取出版本声明: {payload!r}",
            )
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            build_clean_fixture(root, skill_md=counterexample)
            pkg = vs.PackageInspector(root)
            ok_any, _ = pkg.file_has_version("SKILL.md", None)
            ok_spec, _ = pkg.file_has_version("SKILL.md", "6.1.32")
            self.assertFalse(ok_any)
            self.assertFalse(ok_spec)

    def test_r5_C_invalid_array_leading_skill_md_cli_selfcheck_fail(self) -> None:
        for payload in ("[\nversion: 6.1.32", "[\nversion: 6.1.32\n"):
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                build_clean_fixture(root, skill_md=payload)
                rd = root / "README.md"
                rd.write_text(
                    rd.read_text(encoding="utf-8") + "\n打开 SKILL.md，核对其中的版本号。\n",
                    encoding="utf-8",
                )
                proc = self._run_cli(root)
                self.assertEqual(
                    proc.returncode,
                    1,
                    f"公布面指引从无效数组式 SKILL.md ({payload!r}) 核对版本必须报 FAIL: {proc.stdout}",
                )
                self.assertIn("自查不可执行", proc.stdout)


class TestVerifyReleaseScriptHardening(unittest.TestCase):
    def test_strict_three_segment_semver_args(self) -> None:
        for bad_arg in ("6.1", "6.1.32.1", "vv6.1.32", "not-a-ver", "6.1.32-rc1"):
            proc = subprocess.run(
                [str(VERIFY_RELEASE_SH), bad_arg],
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                proc.returncode,
                2,
                f"入参 {bad_arg!r} 应返回退出码 2，实际 {proc.returncode}: {proc.stdout} {proc.stderr}",
            )

    def test_step3_draft_strict_boolean_false_logic(self) -> None:
        # Extract and test the exact Step 3 JSON validation script embedded in verify-release.sh
        script_text = VERIFY_RELEASE_SH.read_text(encoding="utf-8")
        marker = 'python3 - "$REL_JSON" "$TAG" << \'PYEOF\'\n'
        start = script_text.index(marker) + len(marker)
        end = script_text.index("\nPYEOF\n", start)
        py_code = script_text[start:end]

        cases = [
            ({"tag_name": "v6.1.32", "draft": False}, 0),
            ({"tag_name": "v6.1.32"}, 1),  # missing draft
            ({"tag_name": "v6.1.32", "draft": None}, 1),
            ({"tag_name": "v6.1.32", "draft": "false"}, 1),
            ({"tag_name": "v6.1.32", "draft": 0}, 1),
            ({"tag_name": "v6.1.32", "draft": True}, 1),
        ]
        with tempfile.TemporaryDirectory() as td:
            rel_json = Path(td) / "release.json"
            for payload, expected_rc in cases:
                rel_json.write_text(json.dumps(payload), encoding="utf-8")
                proc = subprocess.run(
                    [sys.executable, "-c", py_code, str(rel_json), "v6.1.32"],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(
                    proc.returncode,
                    expected_rc,
                    f"draft payload={payload!r} expected rc={expected_rc}, got {proc.returncode}: {proc.stdout}",
                )

    def test_step1_read_tree_strict_symlink_and_walk_error(self) -> None:
        # Extract read_tree_strict from verify-release.sh and test symlink + unreadable dir
        script_text = VERIFY_RELEASE_SH.read_text(encoding="utf-8")
        fn_start = script_text.index("def read_tree_strict(")
        fn_end = script_text.index("\nsrc_files, src_errs =", fn_start)
        fn_code = "import os, stat\nfrom pathlib import Path\n" + script_text[fn_start:fn_end]
        ns: dict[str, object] = {}
        exec(fn_code, ns)
        read_tree_strict = ns["read_tree_strict"]

        with tempfile.TemporaryDirectory() as td:
            base = Path(td) / "pkg"
            base.mkdir()
            (base / "a.txt").write_text("ok", encoding="utf-8")
            os.symlink(base / "a.txt", base / "link.txt")
            files, errs = read_tree_strict(base, "test")  # type: ignore[operator]
            self.assertTrue(any("禁止符号链接文件" in e for e in errs), f"实际: {errs}")

        with tempfile.TemporaryDirectory() as td:
            base = Path(td) / "pkg"
            sub = base / "sub"
            sub.mkdir(parents=True)
            (sub / "x.txt").write_text("x", encoding="utf-8")
            os.symlink(sub, base / "dirlink")
            files, errs = read_tree_strict(base, "test")  # type: ignore[operator]
            self.assertTrue(any("禁止符号链接目录" in e for e in errs), f"实际: {errs}")

        if os.geteuid() != 0:
            with tempfile.TemporaryDirectory() as td:
                base = Path(td) / "pkg"
                locked = base / "locked"
                locked.mkdir(parents=True)
                (locked / "secret.txt").write_text("x", encoding="utf-8")
                os.chmod(locked, 0)
                try:
                    files, errs = read_tree_strict(base, "test")  # type: ignore[operator]
                    self.assertTrue(any("目录遍历出错" in e for e in errs), f"实际: {errs}")
                finally:
                    os.chmod(locked, 0o700)


if __name__ == "__main__":
    unittest.main(verbosity=2)
