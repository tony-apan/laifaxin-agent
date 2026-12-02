#!/usr/bin/env python3
"""现行分发路径（公开仓直拉 laifaxin/）的包内校验闸。

校验目标：默认校验仓内 laifaxin/ 源码树（亦可通过参数指定已安装的技能目录）。
当前断言：
  1) references/api-catalog.json 必须存在且为普通文件；
  2) references/api-catalog.json 必须可按 UTF-8 解析为顶层 JSON 对象；
  3) references/api-catalog.json 顶层不得包含 webVersion 字段（包内不写版本号）。

任一项不通过即输出 FAIL 明细并以退出码 1 退出。
用法：python3 tools/verify-package.py [skill_dir]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SKILL_DIR = ROOT / "laifaxin"


def verify_package(skill_dir: Path) -> list[str]:
    fails: list[str] = []
    if not skill_dir.is_dir():
        return [f"技能目录不存在: {skill_dir}"]

    catalog_path = skill_dir / "references" / "api-catalog.json"
    if not catalog_path.is_file():
        fails.append("缺少必需文件 references/api-catalog.json")
        return fails

    try:
        raw = catalog_path.read_bytes()
        catalog_obj = json.loads(raw.decode("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        fails.append(f"references/api-catalog.json 无法解析为 UTF-8 JSON: {exc}")
        return fails

    if not isinstance(catalog_obj, dict):
        fails.append("references/api-catalog.json 顶层必须为 JSON 对象")
        return fails

    if "webVersion" in catalog_obj:
        fails.append("references/api-catalog.json 不得包含顶层字段 webVersion（包内不写版本号）")

    return fails


def main() -> int:
    if len(sys.argv) > 2:
        print("用法: verify-package.py [skill_dir]")
        return 2
    skill_dir = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else DEFAULT_SKILL_DIR
    fails = verify_package(skill_dir)
    if fails:
        for msg in fails:
            print(f"FAIL: {msg}")
        return 1
    print(f"OK: {skill_dir} 校验通过（references/api-catalog.json 存在、可解析且顶层不含 webVersion）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
