#!/usr/bin/env bash
# 发版收尾机器闸（直拉分发版）：校验某个版本的发布状态、真装结果与本地公布面是否一致。
# 背景：zip 与 .well-known 分发已于 2026-12-01 下线，现行唯一分发路径为官方 GitHub 公开仓直拉：
#   npx skills add tony-apan/laifaxin-agent -g -y
# 用法：tools/verify-release.sh <严格三段式版本号，如 6.1.32 或 v6.1.32>
#
# 本脚本执行五步校验（步骤 0–4），任一不过退出码非 0，不许宣布发布完成：
#   0) 仓内源码树 catalog 校验（tools/verify-package.py）：
#      校验本地 laifaxin/references/api-catalog.json 存在、可按 UTF-8 解析为 JSON 对象且顶层不含 webVersion。
#   1) 真装验证（内联实现，隔离环境实跑官方安装命令）：
#      在临时隔离 HOME 与 XDG（XDG_CONFIG_HOME / XDG_DATA_HOME / XDG_CACHE_HOME / XDG_STATE_HOME /
#      npm_config_cache / TMPDIR）中，将工作目录切入临时目录运行
#      npx skills add tony-apan/laifaxin-agent -g -y（设 npm_config_yes=true 避免首次下载交互阻塞，
#      超时 600s），装完后将 ~/.agents/skills/laifaxin 与仓内 laifaxin/ 源码树做全量逐文件比对：
#        a) 符号链接与遍历策略：源码树或已装树中出现任何符号链接（目录或文件）、非普通文件，或目录遍历/
#           读取出错一律 FAIL（followlinks=False，onerror 即失败）；
#        b) 文件集全等（缺失 0、多余 0）且逐字节 diff == 0；
#        c) 显式断言存在非符号链接的非空普通文件 references/feedback.md；
#        d) 已装目录通过 tools/verify-package.py（catalog 无顶层 webVersion）。
#      注：官方安装命令未指定 tag，拉取的是仓库默认分支当时内容；本步比对结果仅证明本次执行时安装所得内容
#      与当时受检本地 laifaxin/ 源码树一致，不单独证明安装内容与某历史 tag 源码一致。
#      另注：现存 tools/verify-install.sh 仍依赖已下线 zip 与 .well-known/skills/index.json 且会写入
#      docs/install-verifications.log，因此本步内联为只读无副作用实现。
#   2) 本地公布面扫描（tools/verify-surfaces.py，扫描本地仓内 site/versions.html、site/index.html、
#      site/features.html、site/doc/skill-setup.md、README.md）：
#      【边界声明】步骤 2 仅扫描本地仓库文件，不请求线上站点，结果不代表线上页面已同步。
#      机械判定规则如下：
#        - 规则 2A（已下线路径禁令）：不得出现 releases/*.zip（含 .zip.sha256）或 .well-known/ 路径字样。
#        - 规则 2B（归属感知的双套版本号判定 + HTML/Markdown 结构判定）：
#          (1) 本包（laifaxin-agent）当前发布号语境（本包版本声明、以本包为对象的自查指引、
#              site/versions.html 当前分发卡片、meta description、各 HTML 页脚、README 顶部版本徽章）
#              必须等于入参版本号；
#          (2) 明确标注归属 12 线（贸知事技能整仓 tony-apan/maozhishi-skills／来发信获客模块／另一分发包）
#              的整仓／模块号，带当前/历史角色记录，不与入参版本号比较，仅对「当前」角色校验跨面互相一致；
#              历史语境与历史卡片默认归历史角色、不进当前一致性集合，但历史卡正文出现显式当前标记
#              （如「现行版本」「当前版本为」「目前为」且非「发布时当前」类回顾表述）时按 CURRENT 进
#              一致性集合；历史卡把 12 线号写成本包版本仍按混用判 FAIL；
#          (3) 把 12 线整仓／模块号未显名归属地写成本包版本或用作本包自查依据，一律判口径错误 FAIL；
#          (4) 结构判定与状态机：使用 HTMLParser 按 class token 与属性解析 DOM，断言 site/versions.html 恰有 1 处
#              <meta name="description"> 且含本包当前版本、恰有 1 处当前声明 .ver 卡片（扫描卡内全部可见正文）、
#              目标版本条目存在于 .ver 结构内且无重复版本号卡片（v 前缀统一去重）、无未闭合结构标签，三份 HTML
#              恰有 1 处 <footer> 且含本包当前版本槽位，README 恰有 1 处版本徽章且位于顶部（首 10 行内）；
#              历史枚举须有明确结束条件且不得包含目标当前版本，同行依赖版本（如 Python 3.11）不误伤。
#        - 规则 2C（自查可执行性断言）：凡指引用户从包内文件（如 SKILL.md、api-catalog.json、laifaxin.py、
#          接口目录或本地技能目录）核对/查看版本号的文本（含跨逗号子句及转折后代词回指），必须实际核验本地
#          laifaxin/ 对应文件内存在本包有效版本字段声明（代码围栏内内容、YAML 嵌套缩进字段、解析失败或顶层
#          非对象的 JSON 及以 {/[ 开头的无效文本、裸数字、依赖号、同行或跨行示例语境均不算）；否定豁免仅限纯陈述句。
#   3) GitHub Release 存在性校验：
#      通过 curl（带连接超时 15s、总超时 30s）匿名读 GitHub 公开仓 API（若环境含 GITHUB_TOKEN 则自动携带）
#      检查 /repos/tony-apan/laifaxin-agent/releases/tags/v<版本号> 返回 HTTP 200、tag_name 精确匹配，
#      且 draft 字段必须确为 JSON 布尔值 false 才算公开发布；否则 FAIL。
#   4) 远端 main 仓内 catalog 兜底巡检（运行时检测）：
#      【边界声明】步骤 4 只是运行时检测，仅检测执行当刻所取得的远端 main 分支 catalog 状态，
#      不能阻止直接提交或覆盖检查后的后续变化。
#      取数源：GitHub raw (https://raw.githubusercontent.com/tony-apan/laifaxin-agent/main/laifaxin/references/api-catalog.json)。
#      通过 curl（连接超时 15s、总超时 30s）下载后交由 tools/verify-package.py 校验。
set -u

RAW_V="${1:?用法: verify-release.sh <严格三段式版本号，如 6.1.32>}"
V="${RAW_V#v}"
if ! [[ "$V" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  echo "FAIL: 非法版本号参数: $RAW_V（必须为严格三段号，形如 6.1.32 或 v6.1.32）"
  exit 2
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
REPO="tony-apan/laifaxin-agent"
TAG="v${V}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
FAIL=0

echo "== 发布校验启动：目标版本 ${TAG}（仓根目录: ${ROOT}） =="

echo "== 0) 仓内源码树 catalog 校验（tools/verify-package.py） =="
if python3 "$SCRIPT_DIR/verify-package.py" "$ROOT/laifaxin"; then
  echo "OK: 仓内 laifaxin/ catalog 校验通过"
else
  echo "FAIL: 仓内 laifaxin/ catalog 校验未过，不许继续发布校验"
  exit 1
fi

echo "== 1) 真装验证（隔离 HOME/XDG、临时工作目录实跑 npx skills add ${REPO} -g -y） =="
if python3 - "$ROOT" "$TMP" "$REPO" "$SCRIPT_DIR/verify-package.py" << 'PYEOF'
import glob
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
tmp = Path(sys.argv[2])
repo = sys.argv[3]
verify_pkg = Path(sys.argv[4])

src_dir = root / "laifaxin"
if src_dir.is_symlink():
    print(f"FAIL: 仓内源码目录不得为符号链接: {src_dir}")
    sys.exit(1)
if not src_dir.is_dir():
    print(f"FAIL: 仓内源码目录不存在: {src_dir}")
    sys.exit(1)

home = tmp / "home"
workdir = tmp / "workdir"
work_tmp = tmp / "work-tmp"
xdg_config = home / ".config"
xdg_data = home / ".local" / "share"
xdg_cache = home / ".cache"
xdg_state = home / ".local" / "state"
npm_cache = home / ".npm"
for d in (home, workdir, work_tmp, xdg_config, xdg_data, xdg_cache, xdg_state, npm_cache):
    d.mkdir(parents=True, exist_ok=True)

env = dict(os.environ)
env.update(
    {
        "HOME": str(home),
        "XDG_CONFIG_HOME": str(xdg_config),
        "XDG_DATA_HOME": str(xdg_data),
        "XDG_CACHE_HOME": str(xdg_cache),
        "XDG_STATE_HOME": str(xdg_state),
        "npm_config_cache": str(npm_cache),
        "npm_config_yes": "true",
        "TMPDIR": str(work_tmp),
    }
)
cmd = ["npx", "skills", "add", repo, "-g", "-y"]
print(f"执行命令: cwd={workdir} HOME={home} {' '.join(cmd)}")
try:
    proc = subprocess.run(
        cmd,
        cwd=str(workdir),
        capture_output=True,
        text=True,
        env=env,
        timeout=600,
    )
except subprocess.TimeoutExpired:
    print("FAIL: 官方安装命令执行超时（>600s）")
    sys.exit(1)

cli_ver = "unknown"
for pj in glob.glob(str(npm_cache / "_npx" / "*" / "node_modules" / "skills" / "package.json")):
    try:
        cli_ver = json.loads(Path(pj).read_text(encoding="utf-8")).get("version", "unknown")
    except Exception:
        pass

if proc.returncode != 0:
    tail = (proc.stdout + "\n" + proc.stderr).strip()[-600:]
    print(f"FAIL: 官方安装命令退出码 {proc.returncode}（skills CLI {cli_ver}）")
    print(tail)
    sys.exit(1)

installed_dir = home / ".agents" / "skills" / "laifaxin"
if installed_dir.is_symlink():
    print(f"FAIL: 安装目录不得为符号链接: {installed_dir}")
    sys.exit(1)
if not installed_dir.is_dir():
    print(f"FAIL: 安装目录未生成: {installed_dir}（skills CLI {cli_ver}）")
    sys.exit(1)

def read_tree_strict(base: Path, label: str) -> tuple[dict[str, bytes], list[str]]:
    result: dict[str, bytes] = {}
    errors: list[str] = []
    if base.is_symlink():
        errors.append(f"{label}: 根目录不得为符号链接 ({base})")
        return result, errors

    def on_walk_error(exc: OSError) -> None:
        errors.append(f"{label}: 目录遍历出错: {exc}")

    for dp, dirnames, filenames in os.walk(base, followlinks=False, onerror=on_walk_error):
        dp_path = Path(dp)
        for d in list(dirnames):
            p = dp_path / d
            rel = p.relative_to(base).as_posix()
            try:
                st = os.lstat(p)
            except OSError as exc:
                errors.append(f"{label}: 读取目录元信息失败 {rel}: {exc}")
                dirnames.remove(d)
                continue
            if stat.S_ISLNK(st.st_mode):
                errors.append(f"{label}: 禁止符号链接目录: {rel}")
                dirnames.remove(d)
        for fn in filenames:
            p = dp_path / fn
            rel = p.relative_to(base).as_posix()
            try:
                st = os.lstat(p)
            except OSError as exc:
                errors.append(f"{label}: 读取文件元信息失败 {rel}: {exc}")
                continue
            if stat.S_ISLNK(st.st_mode):
                errors.append(f"{label}: 禁止符号链接文件: {rel}")
                continue
            if not stat.S_ISREG(st.st_mode):
                errors.append(f"{label}: 禁止非普通文件: {rel}")
                continue
            try:
                result[rel] = p.read_bytes()
            except OSError as exc:
                errors.append(f"{label}: 读取文件内容失败 {rel}: {exc}")
    return result, errors

src_files, src_errs = read_tree_strict(src_dir, "仓内源码树 laifaxin/")
inst_files, inst_errs = read_tree_strict(installed_dir, "已装目录 ~/.agents/skills/laifaxin")

step_fail = False
for err in src_errs + inst_errs:
    print(f"FAIL: {err}")
    step_fail = True

missing = sorted(set(src_files) - set(inst_files))
extra = sorted(set(inst_files) - set(src_files))
diffs = sorted(k for k in set(src_files) & set(inst_files) if src_files[k] != inst_files[k])

if missing or extra:
    print(f"FAIL: 文件集不一致（安装 {len(inst_files)} / 仓内 {len(src_files)}；缺失 {len(missing)}，多余 {len(extra)}）")
    if missing:
        print(f"  缺失样例: {missing[:10]}")
    if extra:
        print(f"  多余样例: {extra[:10]}")
    step_fail = True

if diffs:
    print(f"FAIL: 逐字节 diff 非 0（差异文件数 {len(diffs)}）: {diffs[:10]}")
    step_fail = True

feedback_file = installed_dir / "references" / "feedback.md"
if feedback_file.is_symlink() or not feedback_file.is_file() or feedback_file.stat().st_size == 0:
    print("FAIL: 安装结果缺少非符号链接的非空普通文件 references/feedback.md")
    step_fail = True

pkg_proc = subprocess.run(
    [sys.executable, str(verify_pkg), str(installed_dir)],
    capture_output=True,
    text=True,
)
if pkg_proc.returncode != 0:
    print("FAIL: 已装目录 catalog 校验未过:")
    print((pkg_proc.stdout + pkg_proc.stderr).strip())
    step_fail = True
else:
    print(pkg_proc.stdout.strip())

if step_fail:
    sys.exit(1)

print(
    f"OK: 真装验证通过（skills CLI {cli_ver}；装齐 {len(inst_files)} 文件，"
    f"与仓内 laifaxin/ 文件集全等、逐字节 diff=0、无符号链接；含 references/feedback.md；catalog 无 webVersion）"
)
PYEOF
then
  :
else
  FAIL=1
fi

echo "== 2) 本地公布面扫描（tools/verify-surfaces.py，仅扫本地文件） =="
if python3 "$SCRIPT_DIR/verify-surfaces.py" "$ROOT" "$V"; then
  :
else
  FAIL=1
fi

echo "== 3) GitHub Release 存在性校验（${REPO} tag ${TAG}） =="
REL_API="https://api.github.com/repos/${REPO}/releases/tags/${TAG}"
REL_JSON="$TMP/release.json"
CURL_AUTH=()
if [ -n "${GITHUB_TOKEN:-}" ]; then
  CURL_AUTH=(-H "Authorization: Bearer ${GITHUB_TOKEN}")
fi
HTTP_CODE="$(curl -sSL --connect-timeout 15 --max-time 30 -o "$REL_JSON" -w '%{http_code}' \
  -H "Accept: application/vnd.github+json" \
  -H "User-Agent: laifaxin-verify-release" \
  "${CURL_AUTH[@]}" \
  "$REL_API" || echo "000")"

if [ "$HTTP_CODE" = "200" ]; then
  if python3 - "$REL_JSON" "$TAG" << 'PYEOF'
import json, sys
try:
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
    print(f"FAIL: GitHub Release API 响应无法解析为 JSON: {exc}")
    sys.exit(1)
if not isinstance(data, dict):
    print("FAIL: GitHub Release API 响应顶层不是 JSON 对象")
    sys.exit(1)
expected_tag = sys.argv[2]
tag = data.get("tag_name")
draft = data.get("draft")
name = data.get("name", "")
published_at = data.get("published_at", "")
url = data.get("html_url", "")
if tag != expected_tag:
    print(f"FAIL: GitHub Release tag 不匹配（期望 {expected_tag}，实际 {tag}）")
    sys.exit(1)
if draft is not False:
    print(f"FAIL: GitHub Release {tag} draft 字段必须确为 false 才算公开发布（实际值: {draft!r}）")
    sys.exit(1)
print(f"OK: GitHub Release 存在且已公开发布（tag={tag}, draft=false, name={name}, published_at={published_at}, url={url}）")
PYEOF
  then
    :
  else
    FAIL=1
  fi
else
  echo "FAIL: GitHub Release ${TAG} 不存在或查询失败（HTTP ${HTTP_CODE}，URL: ${REL_API}）"
  FAIL=1
fi

echo "== 4) 远端 main catalog 运行时兜底巡检（取数源：GitHub raw main） =="
MAIN_CATALOG_URL="https://raw.githubusercontent.com/${REPO}/main/laifaxin/references/api-catalog.json"
MAIN_CAT_DIR="$TMP/main-catalog"
mkdir -p "$MAIN_CAT_DIR/references"
if curl -fsSL --connect-timeout 15 --max-time 30 -o "$MAIN_CAT_DIR/references/api-catalog.json" "$MAIN_CATALOG_URL"; then
  if python3 "$SCRIPT_DIR/verify-package.py" "$MAIN_CAT_DIR"; then
    echo "OK: 远端 main catalog 运行时巡检通过（取数源: ${MAIN_CATALOG_URL}，不含 webVersion；注：仅代表执行当刻状态）"
  else
    echo "FAIL: 远端 main catalog 巡检未过（取数源: ${MAIN_CATALOG_URL}）"
    FAIL=1
  fi
else
  echo "FAIL: 远端 main catalog 拉取失败（取数源: ${MAIN_CATALOG_URL}）"
  FAIL=1
fi

if [ "$FAIL" = 0 ]; then
  echo "== 全部通过：${TAG} 发布校验通过 =="
else
  echo "== 有失败项：不许宣布发布完成 =="
  exit 1
fi
