#!/usr/bin/env bash
# 发版收尾机器闸（直拉分发版）：校验某个版本的发布状态、真装结果与本地公布面是否一致。
# 背景：zip 与 .well-known 分发已于 2026-12-01 下线，现行唯一分发路径为官方 GitHub 公开仓直拉：
#   npx skills add tony-apan/laifaxin-agent -g -y
# 用法：tools/verify-release.sh <严格三段式版本号，如 6.1.32 或 v6.1.32>
#
# 本脚本执行七步校验（步骤 0–6），任一不过退出码非 0，不许宣布发布完成：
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
#   5) 通知登记校验（发布 SOP 第 4、5 步的机器闸）：
#      先经 GitHub API 解析官方 main 的当前提交 SHA，再按该 SHA 读远端登记表
#      docs/release-notifications.md 并做严格五列解析：表头列名与顺序须与约定一致、
#      分隔行须紧接表头且逐格为连续短横线（两端可带对齐冒号）、表内数据行须两侧
#      带竖线外框且恰 5 列、表外形似版本登记的行一律失败；目标版本恰 1 条，校验
#      日期格式、通知对象（约定名或以「12 线」起首且其后非数字）、回执格式
#      （submission <UUID>）、Release 链接与本仓对应 tag 精确一致，且回执不得跨版复用；
#      成功输出所读登记表对应的 main 提交 SHA。正式入口不接受登记源替换，夹具仅走单元测试。
#   6) 登记面校验（发布 SOP 登记保鲜口径的机器闸）：
#      「本版发布提交」＝ GitHub Release 的 tag 所指向的提交（发版序为内容提交→公布面提交→建 Release，
#      tag 在登记两面随内容落 main 之后创建）。本步不读本地工作树：经 GitHub API 解析 tag ref 得提交 SHA
#      （annotated tag 先解引用到提交），再按该 SHA 经 raw 下载三件文件——客户端
#      laifaxin/scripts/laifaxin.py、仓内登记文件 docs/client-registry.md、接入站登记页
#      site/client-registry.html——逐一断言：登记文件中含 key 行的代码块恰一组、块内五个 key
#      各恰出现一次且块外无 key 行、值无首尾空白，登记页五个指定 id 各恰出现一次且由 code 元素
#      以规范形承载，页脚 footer 元素恰一个且 Skill 版本槽位只在其中恰出现一次；五项值两面逐字一致；version 恰等于目标 tag；sha256 为
#      64 位小写十六进制且恰等于该提交中客户端文件的实算 SHA-256；bytes 为无前导零的规范十进制
#      且恰等于该文件实算字节数；repo、file 恰等于约定常量；登记页页脚 Skill 版本槽位恰出现
#      一次且等于目标版本；两面均不得命中规则 2A 的两条已下线路径正则。tag 不存在、SHA 解析
#      失败、任一文件拉取失败或解析失败，一律 FAIL。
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
if ! TMP="$(mktemp -d)"; then
  echo "FAIL: 无法创建隔离临时目录（mktemp -d 失败），发布校验中止"
  exit 1
fi
if [ -z "$TMP" ] || [ ! -d "$TMP" ]; then
  echo "FAIL: 无法创建隔离临时目录（mktemp -d 失败），发布校验中止"
  exit 1
fi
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
        cli_ver = json.loads(Path(pj).read_text(encoding="utf-8"), parse_constant=lambda c: (_ for _ in ()).throw(ValueError(c))).get("version", "unknown")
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
        data = json.load(f, parse_constant=lambda c: (_ for _ in ()).throw(ValueError(c)))
except (OSError, UnicodeDecodeError, ValueError) as exc:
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

echo "== 5) 通知登记校验（按 main 提交 SHA 读远端登记表、五列解析，SOP 第 4、5 步） =="
MAIN_SHA=""
MAIN_SHA_JSON_FILE="$TMP/main-commit.json"
if curl -fsSL --connect-timeout 15 --max-time 30 -H "Accept: application/vnd.github+json" -H "User-Agent: laifaxin-verify-release" "${CURL_AUTH[@]}" -o "$MAIN_SHA_JSON_FILE" "https://api.github.com/repos/${REPO}/commits/main" 2>/dev/null; then
  MAIN_SHA="$(python3 -c 'import json,sys,re; v=json.load(open(sys.argv[1], encoding="utf-8"), parse_constant=lambda c: (_ for _ in ()).throw(ValueError(c))).get("sha",""); print(v if isinstance(v,str) and re.fullmatch(r"[0-9a-f]{40}", v) else "")' "$MAIN_SHA_JSON_FILE" 2>/dev/null || true)"
fi
if ! [[ "$MAIN_SHA" =~ ^[0-9a-f]{40}$ ]]; then
  echo "FAIL: 无法解析官方 main 提交 SHA（GitHub API /repos/${REPO}/commits/main 返回值不是完整 40 位提交号）"
  FAIL=1
else
  NOTIF_URL="https://raw.githubusercontent.com/${REPO}/${MAIN_SHA}/docs/release-notifications.md"
  NOTIF_TMP="$TMP/release-notifications.md"
  if curl -fsSL --connect-timeout 15 --max-time 30 -o "$NOTIF_TMP" "$NOTIF_URL"; then
    python3 - "$NOTIF_TMP" "$TAG" "$REPO" "$MAIN_SHA" <<'PYEOF_STEP5'
import re, sys
path, tag, repo, sha = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
ok = True
def fail(msg):
    global ok
    ok = False
    print(f"FAIL: {msg}")
def split_cells(t):
    if t.startswith("|"):
        t = t[1:]
    if t.endswith("|"):
        t = t[:-1]
    return [c.strip(" \t") for c in re.split(r"(?<!\\)\|", t)]
EXPECTED_HEADER = ["版本", "日期", "通知对象", "回执", "Release 链接"]
def _para_is_table(plines):
    for k in range(len(plines) - 1):
        a = plines[k].strip(" \t")
        b = plines[k + 1].strip(" \t")
        ca = split_cells(a) if a.startswith("|") else []
        cb = split_cells(b) if b.startswith("|") else []
        if ca == EXPECTED_HEADER and len(cb) == 5 and all(re.fullmatch(r":?-+:?", x) for x in cb):
            return True
    return False
def _indent_cols(raw):
    col = 0
    for ch in raw:
        if ch == " ":
            col += 1
        elif ch == "\t":
            col += 4 - (col % 4)
        else:
            break
    return col
def _indent_at(raw, start):
    col = start
    for ch in raw:
        if ch == " ":
            col += 1
        elif ch == "\t":
            col += 4 - (col % 4)
        else:
            break
    return col - start
def _col_at(raw, idx, start):
    col = start
    for ch in raw[:idx]:
        if ch == "\t":
            col += 4 - (col % 4)
        else:
            col += 1
    return col
def _is_blank(raw):
    return raw.strip(" \t") == ""
def _scan_span_close(seg, run):
    i = 0
    while i < len(seg):
        if seg[i] == "`":
            j = i
            while j < len(seg) and seg[j] == "`":
                j += 1
            if j - i == run:
                return j, True
            i = j
        else:
            i += 1
    return len(seg), False
def _process_para_line(raw, li, st, literal_marks, blank_block_close=False):
    line = raw
    res = []
    i = 0
    if st["ic"]:
        idx = line.find("-->")
        if idx == -1:
            return ""
        if blank_block_close:
            st["bc"] = True
            st["ic"] = False
            return ""
        res.append(" " * (idx + 3))
        i = idx + 3
        st["ic"] = False
    while i < len(line):
        if st["cr"] is not None:
            endpos, found = _scan_span_close(line[i:], st["cr"])
            res.append(" " * endpos)
            i += endpos
            if found:
                st["cr"] = None
                st["ss"] = None
            else:
                i = len(line)
        elif line.startswith("<!--", i):
            end = line.find("-->", i + 4)
            if end == -1:
                res.append(" " * (len(line) - i))
                st["ob"] = st["cr"] is None and not "".join(res).strip() and st["ab"]
                st["ic"] = True
                i = len(line)
            elif blank_block_close and not "".join(res).strip() and not line[:i].strip():
                res.append(" " * (len(line) - i))
                i = len(line)
                st["bc"] = True
            else:
                res.append(" " * (end + 3 - i))
                i = end + 3
        elif line[i] == "`":
            j = i
            while j < len(line) and line[j] == "`":
                j += 1
            if (li, i) in literal_marks:
                res.append(line[i:j])
                i = j
            else:
                st["cr"] = j - i
                st["ss"] = (li, i)
                res.append(" " * (j - i))
                i = j
        else:
            res.append(line[i])
            i += 1
    out_line = "".join(res)
    if out_line.strip():
        st["ab"] = False
    return out_line
def _process_paragraph(plines, in_comment, literal_marks, blank_block_close=False):
    st = {"cr": None, "ss": None, "ic": in_comment, "ob": blank_block_close, "ab": True, "bc": False}
    out_lines = []
    for li, raw in enumerate(plines):
        out_lines.append(_process_para_line(raw, li, st, literal_marks, blank_block_close))
    return out_lines, st["ic"], st["ss"], (st["ob"] if st["ic"] else False)
def _qsplit(t):
    depth = 0
    rest = t
    col = 0
    while True:
        i = 0
        c = col
        while i < len(rest) and rest[i] == " " and i < 3:
            i += 1
            c += 1
        if i < len(rest) and rest[i] == ">":
            c += 1
            i += 1
            if i < len(rest) and rest[i] == " ":
                i += 1
                c += 1
            elif i < len(rest) and rest[i] == "\t":
                i += 1
                c += 4 - (c % 4)
            rest = rest[i:]
            col = c
            depth += 1
        else:
            break
    return depth, rest, col
def _qsplit_n(t, maxn, base=0):
    depth = 0
    rest = t
    col = base
    while depth < maxn:
        i = 0
        c = col
        while i < len(rest) and rest[i] == " " and i < 3:
            i += 1
            c += 1
        if i < len(rest) and rest[i] == ">":
            c += 1
            i += 1
            if i < len(rest) and rest[i] == " ":
                i += 1
                c += 1
            elif i < len(rest) and rest[i] == "\t":
                i += 1
                c += 4 - (c % 4)
            rest = rest[i:]
            col = c
            depth += 1
        else:
            break
    return depth, rest, col
def _parse_prefix(t, base, para_active=False, top=False, in_list_ctx=False):
    frame = t
    fcol = base
    conts = []
    while True:
        d1, r1, c1 = _qsplit_n(frame, 1, fcol)
        if d1 == 1:
            if conts and conts[-1][0] == "quote":
                conts[-1] = ("quote", conts[-1][1] + 1)
            else:
                conts.append(("quote", 1))
            frame, fcol = r1, c1
            continue
        m1 = re.match(r" {0,3}([-+*]|[0-9]{1,9}[.)])([ \t]+|$)", frame)
        if m1 and para_active and top and not conts and not in_list_ctx and m1.group(1)[0].isdigit():
            _num = int(re.match(r"[0-9]+", m1.group(1)).group(0))
            if _num != 1 or frame[m1.end():].strip(" \t") == "":
                m1 = None
        if m1:
            rel = _col_at(frame, m1.end(), fcol) - fcol
            if frame[m1.end():].strip(" \t") == "":
                rel = _col_at(frame, m1.start(2), fcol) - fcol + 1
            conts.append(("list", rel))
            fcol = fcol + rel
            frame = frame[m1.end():]
            continue
        break
    return conts, frame, fcol
def _strip_containers(t, containers):
    s = t
    col = 0
    for kind, val in containers:
        if kind == "quote":
            d, s, col = _qsplit_n(s, val, col)
            if d < val:
                return None
        else:
            ind = _indent_at(s, col)
            if ind < val:
                return None
            # consume val columns of leading whitespace
            need = val
            i = 0
            c = col
            while i < len(s) and need > 0:
                if s[i] == " ":
                    i += 1; c += 1; need -= 1
                elif s[i] == "\t":
                    step = 4 - (c % 4)
                    i += 1; c += step; need -= step
                else:
                    break
            s = s[i:]
            col = c
    return s, col
def _visible_lines(text):
    out = []
    blocked = []
    fence = None
    ctx_seq = None
    html_block = None
    html_raw = False
    html_blank_block = False
    BLOCK_TAGS = {"address", "article", "aside", "base", "basefont", "blockquote", "body", "caption", "center", "col", "colgroup", "dd", "details", "dialog", "dir", "div", "dl", "dt", "fieldset", "figcaption", "figure", "footer", "form", "frame", "frameset", "h1", "h2", "h3", "h4", "h5", "h6", "head", "header", "hr", "html", "iframe", "legend", "li", "link", "main", "menu", "menuitem", "nav", "noframes", "ol", "optgroup", "option", "p", "param", "search", "section", "summary", "table", "tbody", "td", "tfoot", "th", "thead", "title", "tr", "track", "ul"}
    in_comment = False
    comment_block = False
    para = []
    def _is_block_comment(plines, ic):
        if ic:
            return comment_block
        if not plines:
            return False
        return _indent_cols(plines[0]) <= 3 and plines[0].lstrip().startswith("<!--")
    def flush_para(final):
        nonlocal in_comment, para, comment_block
        if not para:
            return
        marks = set()
        while True:
            vis, in_comment_new, span_start, kind_new = _process_paragraph(para, in_comment, marks, _is_block_comment(para, in_comment))
            if span_start is None or not final:
                out.extend(vis)
                blocked.extend([False] * len(vis))
                in_comment = in_comment_new
                comment_block = kind_new
                break
            marks.add(span_start)
        para = []
    para_cache = {"obj": None, "n": 0, "st": None, "outs": [], "ic0": None, "bbc": False, "tbl": False}
    def para_open():
        if not para:
            return False, False, []
        if para_cache["obj"] is not para or para_cache["ic0"] != in_comment:
            para_cache["obj"] = para
            para_cache["n"] = 0
            para_cache["st"] = {"cr": None, "ss": None, "ic": in_comment, "ob": False, "ab": True, "bc": False}
            para_cache["outs"] = []
            para_cache["ic0"] = in_comment
            para_cache["bbc"] = _is_block_comment(para, in_comment)
            para_cache["st"]["ob"] = para_cache["bbc"]
            para_cache["tbl"] = False
        st = para_cache["st"]
        while para_cache["n"] < len(para):
            li = para_cache["n"]
            para_cache["outs"].append(_process_para_line(para[li], li, st, set(), para_cache["bbc"]))
            para_cache["n"] += 1
            if li >= 1 and not para_cache["tbl"]:
                _a = para[li - 1].strip(" \t")
                _b = para[li].strip(" \t")
                _ca = split_cells(_a) if _a.startswith("|") else []
                _cb = split_cells(_b) if _b.startswith("|") else []
                if _ca == EXPECTED_HEADER and len(_cb) == 5 and all(re.fullmatch(r":?-+:?", x) for x in _cb):
                    para_cache["tbl"] = True
        return st["ss"] is not None, st["ic"], para_cache["outs"]
    for raw in text.split("\n"):
        line_no_indent = False
        if html_raw:
            if re.search(r"</(pre|script|style|textarea)>", raw, re.IGNORECASE | re.ASCII):
                html_raw = False
            out.append(""); blocked.append(True)
            continue
        if html_block is not None:
            if html_block.lower() in raw.lower():
                html_block = None
            out.append(""); blocked.append(True)
            continue
        if html_blank_block:
            if _is_blank(raw):
                html_blank_block = False
            out.append(""); blocked.append(True)
            continue
        if fence is not None:
            ch, n, fconts = fence
            res = _strip_containers(raw, fconts)
            if res is None:
                _blankish = False
                for _k in range(len(fconts), -1, -1):
                    _r = _strip_containers(raw, fconts[:_k])
                    if _r is not None and _is_blank(_r[0]) and not any(k2 == "quote" for k2, v in fconts[_k:]):
                        _blankish = True
                        break
                if _blankish:
                    out.append(""); blocked.append(True)
                    continue
                fence = None
            else:
                rest2, col2 = res
                if _is_blank(rest2):
                    out.append(""); blocked.append(True)
                    continue
                stripped = rest2.strip(" \t")
                if _indent_at(rest2, col2) <= 3 and stripped and set(stripped) == {ch} and len(stripped) >= n:
                    fence = None
                out.append(""); blocked.append(True)
                continue
        if in_comment:
            idx = raw.find("-->")
            if idx == -1:
                out.append(""); blocked.append(True)
                continue
            in_comment = False
            if comment_block:
                comment_block = False
                out.append(""); blocked.append(True)
                continue
            comment_block = False
            raw = " " * (idx + 3) + raw[idx + 3:]
            line_no_indent = True
            if raw.strip() == "":
                out.append(""); blocked.append(True)
                continue
        code_open, comment_open, _para_vis = para_open()
        if _is_blank(raw):
            flush_para(True)
            out.append(""); blocked.append(True)
            continue
        if para and not comment_open and not code_open:
            if all(_is_blank(v) for v in _para_vis):
                flush_para(True)
        if not comment_open:
            stripped = raw.strip(" \t")
            cols = _indent_cols(raw)
            if cols <= 3 and stripped.startswith("<!--"):
                flush_para(True)
                para.append(raw)
                continue
            _m = re.match(r"<(pre|script|style|textarea)([ \t]|>|$)", stripped, re.IGNORECASE | re.ASCII)
            if cols <= 3 and _m:
                flush_para(True)
                if not re.search(r"</(pre|script|style|textarea)>", stripped, re.IGNORECASE | re.ASCII):
                    html_raw = True
                out.append(""); blocked.append(True)
                continue
            _term = None
            if cols <= 3 and stripped.startswith("<?"):
                _term = "?>"
            elif cols <= 3 and stripped.startswith("<![CDATA["):
                _term = "]]>"
            elif cols <= 3 and re.match(r"<![A-Z]", stripped):
                _term = ">"
            if _term is not None:
                flush_para(True)
                if _term not in stripped:
                    html_block = _term
                out.append(""); blocked.append(True)
                continue
            _tline = raw.strip(" \t")
            if not para and cols <= 3 and (re.fullmatch(r"</[a-zA-Z][a-zA-Z0-9-]*[ \t]*>", _tline) or re.fullmatch(r"<[a-zA-Z][a-zA-Z0-9-]*(?:[ \t]+[a-zA-Z_:][a-zA-Z0-9_.:-]*(?:[ \t]*=[ \t]*(?:\"[^\"]*\"|'[^']*'|[^ \t\"'=<>`]+))?)*[ \t]*/?>", _tline)):
                html_blank_block = True
                out.append(""); blocked.append(True)
                continue
            _m6 = re.match(r"</?([a-zA-Z][a-zA-Z0-9-]*)([ \t]|>|/>|$)", raw.strip(" \t"))
            if cols <= 3 and _m6 and _m6.group(1).lower() in BLOCK_TAGS:
                flush_para(True)
                html_blank_block = True
                out.append(""); blocked.append(True)
                continue
            if cols <= 3 and re.fullmatch(r"([*\-_])(\s*\1){2,}\s*", stripped):
                flush_para(True)
                out.append(raw); blocked.append(False)
                continue
            if para and cols <= 3 and re.fullmatch(r"(=+|-+)[ \t]*", stripped) and not para_cache["tbl"]:
                flush_para(True)
                out.append(""); blocked.append(True)
                continue
            if cols <= 3 and re.match(r"#{1,6}(\s|$)", stripped):
                flush_para(True)
                para.append(raw)
                flush_para(True)
                continue
            _conts, _frame, _fcol = _parse_prefix(raw, 0, bool(para), True, ctx_seq is not None and any(k == "list" for k, v in ctx_seq))
            _has_list = any(k == "list" for k, v in _conts)
            _seeded = False
            _seed_res = None
            if _has_list:
                ctx_seq = list(_conts)
            elif ctx_seq is not None and not _is_blank(raw):
                for _k in range(len(ctx_seq), 0, -1):
                    _seed_res = _strip_containers(raw, ctx_seq[:_k])
                    if _seed_res is not None:
                        _seeded = True
                        ctx_seq = ctx_seq[:_k]
                        break
                if not _seeded:
                    ctx_seq = None
            if _seeded:
                _extra, _eframe, _efcol = _parse_prefix(_seed_res[0], _seed_res[1], bool(para))
                _conts = list(ctx_seq) + _extra
                if any(k == "list" for k, v in _extra):
                    ctx_seq = list(_conts)
                _fstripped = _eframe.strip(" \t")
                if any(k == "list" for k, v in _extra):
                    _effcols = 0
                else:
                    _effcols = _indent_at(_eframe, _efcol)
            else:
                _fstripped = _frame.strip(" \t")
                if _has_list:
                    _effcols = 0
                else:
                    _effcols = _indent_at(_frame, _fcol)
            if _effcols <= 3 and (_fstripped.startswith("```") or _fstripped.startswith("~~~")):
                ch = _fstripped[0]
                n = len(_fstripped) - len(_fstripped.lstrip(ch))
                info = _fstripped[n:]
                if ch == "~" or "`" not in info:
                    flush_para(True)
                    fence = (ch, n, _conts)
                    out.append(""); blocked.append(True)
                    continue
            if cols >= 4 and not para and not line_no_indent:
                out.append(""); blocked.append(True)
                continue
        para.append(raw)
    flush_para(True)
    return out, blocked
_text = open(path, encoding="utf-8").read()
raw_lines, blocked_lines = _visible_lines(_text)
orig_lines = _text.split("\n")
header_i = None
for i, raw in enumerate(raw_lines):
    t = raw.strip(" \t")
    if t.startswith("|") and t.endswith("|"):
        cells = split_cells(t)
        if len(cells) == 5 and len(set(cells) & set(EXPECTED_HEADER)) >= 3:
            header_i = i
            ot = orig_lines[i].strip(" \t")
            ocells = split_cells(ot) if ot.startswith("|") and ot.endswith("|") else []
            if ocells != EXPECTED_HEADER:
                fail(f"登记表第 {i + 1} 行表头不符约定（须依次为 {'/'.join(EXPECTED_HEADER)}）")
            break
def scan_outside(k, raw):
    t = raw.strip(" \t")
    if not re.search(r"(?<!\\)\|", t):
        return
    parts = [c.strip(" \t") for c in re.split(r"(?<!\\)\|", t.strip("|"))]
    first = parts[0] if parts else ""
    has_date = any(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", c) for c in parts)
    has_receipt = any(re.fullmatch(r"submission ([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})", c) for c in parts)
    has_link = any(re.fullmatch(r"https://github\.com/" + re.escape(repo) + r"/releases/tag/v[0-9]+\.[0-9]+\.[0-9]+", c) for c in parts)
    looks = len(parts) >= 3 and (
        (re.fullmatch(r"v?[0-9]+\.[0-9]+\.[0-9]+", first) and (has_date or has_receipt or has_link))
        or (has_date and has_receipt)
        or has_link)
    if looks:
        fail(f"登记表第 {k + 1} 行在表外形似版本登记行（表外只许普通文字，登记行须在表内）")
if header_i is not None:
    for k in range(0, header_i):
        scan_outside(k, raw_lines[k])
rows = []
region_end = None
if header_i is None:
    fail("登记表缺少五列表头行（版本/日期/通知对象/回执/Release 链接）")
else:
    j = header_i + 1
    if j >= len(raw_lines):
        fail("登记表表头下缺少五列分隔行")
    else:
        t = orig_lines[j].strip(" \t")
        cells = split_cells(t) if t.startswith("|") else []
        if not (len(cells) == 5 and all(re.fullmatch(r":?-+:?", c) for c in cells)):
            fail(f"登记表第 {j + 1} 行分隔行不符约定（须紧接表头、逐格为连续短横线、仅两端可带对齐冒号）")
        else:
            j += 1
            while j < len(raw_lines):
                t = raw_lines[j].strip(" \t")
                _oline = orig_lines[j].strip(" \t")
                if raw_lines[j].strip(" \t") == "" and (blocked_lines[j] or _oline == "" or _oline.startswith("<!--") or _oline.startswith("-->")):
                    break
                _oh = orig_lines[j].lstrip(" \t")
                if _indent_cols(orig_lines[j]) <= 3 and re.match(r"#{1,6}([ \t]|$)", _oh):
                    break
                if re.fullmatch(r"([*\-_])([ \t]*\1){2,}[ \t]*", orig_lines[j].strip(" \t")):
                    break
                _tl = orig_lines[j].lstrip(" \t")
                if _tl.startswith(">") or re.match(r"([-*+]|[0-9]{1,9}[.)])[ \t]", _tl):
                    break
                t = orig_lines[j].strip(" \t")
                if not (t.startswith("|") and t.endswith("|")):
                    fail(f"登记表第 {j + 1} 行残缺（数据行须两侧带竖线外框）")
                    j += 1
                    continue
                cells = split_cells(t)
                if len(cells) != 5:
                    fail(f"登记表第 {j + 1} 行列数异常（应 5 列，实际 {len(cells)} 列），整表结构校验失败")
                    j += 1
                    continue
                rows.append(cells)
                j += 1
            region_end = j
    if region_end is not None:
        for k in range(region_end, len(raw_lines)):
            scan_outside(k, raw_lines[k])
if ok:
    seen_uuid = {}
    seen_ver = {}
    for r in rows:
        ver, date, target, receipt, link = r
        if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", ver):
            fail(f"登记行版本格式不符（须为 v<三段数字>）: {ver!r}")
            continue
        if ver in seen_ver:
            fail(f"版本 {ver} 在登记表中重复登记（每版本只许 1 条）")
        else:
            seen_ver[ver] = True
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date):
            fail(f"版本 {ver} 登记日期格式不符: {date!r}")
        if not (target == "12 线技能两仓专线" or re.fullmatch(r"12 线(?!\d).*", target)):
            fail(f"版本 {ver} 通知对象不符约定（须为约定对象名或以独立线号 12 线起首）: {target!r}")
        m = re.fullmatch(r"submission ([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})", receipt)
        if not m:
            fail(f"版本 {ver} 回执格式不符（须为 submission <UUID>）: {receipt!r}")
        else:
            sid = m.group(1).lower()
            if sid in seen_uuid:
                fail(f"回执 {m.group(1)} 被多个版本复用: {seen_uuid[sid]} 与 {ver}")
            else:
                seen_uuid[sid] = ver
        expected = f"https://github.com/{repo}/releases/tag/{ver}"
        if link != expected:
            fail(f"版本 {ver} Release 链接不符（期望 {expected}，实际 {link}）")
if ok:
    mine = [r for r in rows if r[0] == tag]
    if len(mine) != 1:
        fail(f"通知登记中版本 {tag} 的记录应恰为 1 条，实际 {len(mine)} 条")
if ok:
    print(f"OK: {tag} 通知登记校验通过（登记表取自 main 提交 {sha}：表头列名与分隔行合规、表内数据行五列结构齐备、全表逐行字段校验通过、版本与回执全表唯一、目标版本恰 1 条）")
sys.exit(0 if ok else 1)
PYEOF_STEP5
    if [ $? -ne 0 ]; then
      FAIL=1
    fi
  else
    echo "FAIL: 按 main 提交 ${MAIN_SHA} 拉取通知登记表失败（取数源: ${NOTIF_URL}）"
    FAIL=1
  fi
fi

echo "== 6) 登记面校验（按 Release tag 指向的提交读回登记两面与客户端，SOP 登记保鲜口径） =="
TAG_SHA=""
TAG_REF_JSON="$TMP/tag-ref.json"
if curl -fsSL --connect-timeout 15 --max-time 30 -H "Accept: application/vnd.github+json" -H "User-Agent: laifaxin-verify-release" "${CURL_AUTH[@]}" -o "$TAG_REF_JSON" "https://api.github.com/repos/${REPO}/git/ref/tags/${TAG}" 2>/dev/null; then
  TAG_OBJ_TYPE="$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1], encoding="utf-8")); o=d.get("object",{}); print(o.get("type","") if isinstance(o,dict) else "")' "$TAG_REF_JSON" 2>/dev/null || true)"
  TAG_OBJ_SHA="$(python3 -c 'import json,sys,re; d=json.load(open(sys.argv[1], encoding="utf-8")); o=d.get("object",{}); v=o.get("sha","") if isinstance(o,dict) else ""; print(v if isinstance(v,str) and re.fullmatch(r"[0-9a-f]{40}", v) else "")' "$TAG_REF_JSON" 2>/dev/null || true)"
  if [ "$TAG_OBJ_TYPE" = "commit" ]; then
    TAG_SHA="$TAG_OBJ_SHA"
  elif [ "$TAG_OBJ_TYPE" = "tag" ] && [ -n "$TAG_OBJ_SHA" ]; then
    TAG_DEREF_JSON="$TMP/tag-deref.json"
    if curl -fsSL --connect-timeout 15 --max-time 30 -H "Accept: application/vnd.github+json" -H "User-Agent: laifaxin-verify-release" "${CURL_AUTH[@]}" -o "$TAG_DEREF_JSON" "https://api.github.com/repos/${REPO}/git/tags/${TAG_OBJ_SHA}" 2>/dev/null; then
      TAG_DEREF_TYPE="$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1], encoding="utf-8")); o=d.get("object",{}); print(o.get("type","") if isinstance(o,dict) else "")' "$TAG_DEREF_JSON" 2>/dev/null || true)"
      if [ "$TAG_DEREF_TYPE" = "commit" ]; then
        TAG_SHA="$(python3 -c 'import json,sys,re; d=json.load(open(sys.argv[1], encoding="utf-8")); o=d.get("object",{}); v=o.get("sha","") if isinstance(o,dict) else ""; print(v if isinstance(v,str) and re.fullmatch(r"[0-9a-f]{40}", v) else "")' "$TAG_DEREF_JSON" 2>/dev/null || true)"
      fi
    fi
  fi
fi
if ! [[ "$TAG_SHA" =~ ^[0-9a-f]{40}$ ]]; then
  echo "FAIL: 无法解析 Release tag ${TAG} 指向的提交 SHA（tag 不存在或 ref 解析失败）"
  FAIL=1
else
  REG_DIR="$TMP/registry"
  mkdir -p "$REG_DIR"
  REG_DL_OK=1
  if ! curl -fsSL --connect-timeout 15 --max-time 30 -o "$REG_DIR/laifaxin.py" "https://raw.githubusercontent.com/${REPO}/${TAG_SHA}/laifaxin/scripts/laifaxin.py"; then
    echo "FAIL: 按发布提交 ${TAG_SHA} 拉取 laifaxin/scripts/laifaxin.py 失败"
    REG_DL_OK=0
  fi
  if ! curl -fsSL --connect-timeout 15 --max-time 30 -o "$REG_DIR/client-registry.md" "https://raw.githubusercontent.com/${REPO}/${TAG_SHA}/docs/client-registry.md"; then
    echo "FAIL: 按发布提交 ${TAG_SHA} 拉取 docs/client-registry.md 失败"
    REG_DL_OK=0
  fi
  if ! curl -fsSL --connect-timeout 15 --max-time 30 -o "$REG_DIR/client-registry.html" "https://raw.githubusercontent.com/${REPO}/${TAG_SHA}/site/client-registry.html"; then
    echo "FAIL: 按发布提交 ${TAG_SHA} 拉取 site/client-registry.html 失败"
    REG_DL_OK=0
  fi
  if [ "$REG_DL_OK" = 1 ]; then
    if python3 - "$REG_DIR/laifaxin.py" "$REG_DIR/client-registry.md" "$REG_DIR/client-registry.html" "$TAG" "$TAG_SHA" <<'PYEOF_STEP6'
import hashlib, re, sys
client_path, md_path, html_path, tag, tag_sha = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
ok = True
def fail(msg):
    global ok
    ok = False
    print(f"FAIL: {msg}")
EXPECTED_REPO = "tony-apan/laifaxin-agent"
EXPECTED_FILE = "laifaxin/scripts/laifaxin.py"
KEYS = ("repo", "file", "version", "sha256", "bytes")
IDS = {"repo": "reg-repo", "file": "reg-file", "version": "reg-version", "sha256": "reg-sha256", "bytes": "reg-bytes"}
RETIRED_ZIP_RE = re.compile(r"releases/[^\s\"'<>)]*\.zip(?:\.sha256)?", re.IGNORECASE)
RETIRED_WK_RE = re.compile(r"\.well-known/", re.IGNORECASE)
try:
    with open(client_path, "rb") as f:
        client_bytes = f.read()
except OSError as exc:
    fail(f"发布提交中客户端文件读取失败: {exc}")
    client_bytes = b""
try:
    with open(md_path, encoding="utf-8") as f:
        md_text = f.read()
except (OSError, UnicodeDecodeError) as exc:
    fail(f"登记文件读取失败: {exc}")
    md_text = ""
try:
    with open(html_path, encoding="utf-8") as f:
        html_text = f.read()
except (OSError, UnicodeDecodeError) as exc:
    fail(f"登记页读取失败: {exc}")
    html_text = ""
for label, text in (("登记文件", md_text), ("登记页", html_text)):
    if RETIRED_ZIP_RE.search(text):
        fail(f"{label}含已下线 zip 链接字样（规则 2A）")
    if RETIRED_WK_RE.search(text):
        fail(f"{label}含已删 .well-known 路径字样（规则 2A）")
KEY_LINE = re.compile(r"^(repo|file|version|sha256|bytes): (.*)$")
def _core(s):
    return s[:-1] if s.endswith("\r") else s
def _is_fence(s):
    _s = s.lstrip(" ")
    return len(s) - len(_s) <= 3 and _s.startswith("```")
def _visible_lines(lines):
    visible = []
    in_fence = False
    in_comment = False
    for core in lines:
        if in_fence:
            visible.append(core)
            if _is_fence(core):
                in_fence = False
            continue
        if not in_comment and _is_fence(core):
            visible.append(core)
            in_fence = True
            continue
        out = []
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
            vis = "    " + vis
        visible.append(vis)
    return visible
md_lines = _visible_lines([_core(_l) for _l in md_text.split("\n")])
_blocks = []
_in_fence = False
_fstart = 0
for _i, _line in enumerate(md_lines):
    if _is_fence(_line):
        if _in_fence:
            _blocks.append((_fstart, _i - 1))
            _in_fence = False
        else:
            _in_fence = True
            _fstart = _i + 1
if _in_fence:
    fail("登记文件存在未闭合的代码围栏")
_reg_blocks = [(a, b) for (a, b) in _blocks if any(KEY_LINE.match(md_lines[j]) for j in range(a, b + 1))]
if len(_reg_blocks) != 1:
    fail(f"登记文件含 key 行的代码块有 {len(_reg_blocks)} 个（须恰 1 个）")
md_vals = {}
if len(_reg_blocks) == 1:
    _a, _b = _reg_blocks[0]
    for _i, _line in enumerate(md_lines):
        _m = KEY_LINE.match(_line)
        if _m and not (_a <= _i <= _b):
            fail(f"登记文件第 {_i + 1} 行 key 行出现在登记块之外")
    for _i in range(_a, _b + 1):
        _m = KEY_LINE.match(md_lines[_i])
        if _m:
            _k, _v = _m.group(1), _m.group(2)
            if _v != _v.strip():
                fail(f"登记文件 key {_k} 的值带首尾空白（须规范形）")
            if _k in md_vals:
                fail(f"登记文件 key {_k} 在登记块内重复出现")
            md_vals[_k] = _v
    for k in KEYS:
        if k not in md_vals:
            fail(f"登记文件登记块缺少 key: {k}")
from html.parser import HTMLParser
class _RegHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.id_counts = {}
        self.id_values = {}
        self.multi_id = []
        self.footer_count = 0
        self.footer_text = []
        self.doc_text = []
        self._elems = []
    def _check_multi_id(self, attrs):
        _id_attrs = [_v for _n, _v in attrs if _n == "id"]
        if len(_id_attrs) > 1:
            for _v in _id_attrs:
                if _v in IDS.values():
                    self.multi_id.append(_v)
    def handle_starttag(self, tag, attrs):
        self._check_multi_id(attrs)
        if tag == "footer":
            self.footer_count += 1
        _eids = []
        for _name, _val in attrs:
            if _name == "id" and _val in IDS.values():
                self.id_counts[_val] = self.id_counts.get(_val, 0) + 1
                _eids.append(_val)
        self._elems.append([tag, _eids[0] if _eids else None, []])
    def handle_startendtag(self, tag, attrs):
        self._check_multi_id(attrs)
        if tag == "footer":
            self.footer_count += 1
        for _name, _val in attrs:
            if _name == "id" and _val in IDS.values():
                self.id_counts[_val] = self.id_counts.get(_val, 0) + 1
                self.id_values.setdefault(_val, []).append((tag, ""))
    def handle_endtag(self, tag):
        for _i in range(len(self._elems) - 1, -1, -1):
            if self._elems[_i][0] == tag:
                _popped = self._elems[_i:]
                del self._elems[_i:]
                for _fr in _popped:
                    if _fr[1] is not None:
                        self.id_values.setdefault(_fr[1], []).append((_fr[0], "".join(_fr[2])))
                break
    def handle_data(self, data):
        if any(_fr[0] in ("script", "style", "template") for _fr in self._elems):
            return
        self.doc_text.append(data)
        if any(_fr[0] == "footer" for _fr in self._elems):
            self.footer_text.append(data)
        for _fr in self._elems:
            if _fr[1] is not None:
                _fr[2].append(data)
_parser = _RegHTMLParser()
try:
    _parser.feed(html_text)
    _parser.close()
except Exception as exc:
    fail(f"登记页 HTML 解析失败: {exc}")
if _parser.multi_id:
    fail(f"登记页元素带多个 id 属性且含登记 id: {_parser.multi_id}（浏览器只认第一个 id）")
html_vals = {}
for k, eid in IDS.items():
    if _parser.id_counts.get(eid, 0) != 1:
        fail(f"登记页 id={eid} 出现 {_parser.id_counts.get(eid, 0)} 次（须恰 1 次）")
        continue
    _hits = _parser.id_values.get(eid, [])
    if len(_hits) != 1:
        fail(f"登记页 id={eid} 的元素未正常闭合或无文本")
        continue
    _tag_found, _val = _hits[0]
    if _tag_found != "code":
        fail(f"登记页 id={eid} 由 {_tag_found} 元素承载（须为 code 元素）")
        continue
    if _val != _val.strip():
        fail(f"登记页 id={eid} 的值带首尾空白（须规范形）")
        continue
    html_vals[k] = _val
if len(md_vals) == len(KEYS) and len(html_vals) == len(KEYS):
    for k in KEYS:
        if md_vals[k] != html_vals[k]:
            fail(f"登记两面 {k} 不一致（登记文件 {md_vals[k]!r} vs 登记页 {html_vals[k]!r}）")
    if md_vals["repo"] != EXPECTED_REPO:
        fail(f"登记 repo 不符约定常量（期望 {EXPECTED_REPO}，实际 {md_vals['repo']!r}）")
    if md_vals["file"] != EXPECTED_FILE:
        fail(f"登记 file 不符约定常量（期望 {EXPECTED_FILE}，实际 {md_vals['file']!r}）")
    if md_vals["version"] != tag:
        fail(f"登记版本不符（期望 {tag}，实际 {md_vals['version']!r}）")
    if not re.fullmatch(r"[0-9a-f]{64}", md_vals["sha256"]):
        fail(f"登记 sha256 不是 64 位小写十六进制: {md_vals['sha256']!r}")
    else:
        actual_sha = hashlib.sha256(client_bytes).hexdigest()
        if md_vals["sha256"] != actual_sha:
            fail(f"登记 sha256 与发布提交中客户端实算不符（登记 {md_vals['sha256']}，实算 {actual_sha}）")
    if not re.fullmatch(r"(0|[1-9][0-9]*)", md_vals["bytes"]):
        fail(f"登记 bytes 不是无前导零的规范十进制: {md_vals['bytes']!r}")
    elif int(md_vals["bytes"]) != len(client_bytes):
        fail(f"登记 bytes 与发布提交中客户端实算不符（登记 {md_vals['bytes']}，实算 {len(client_bytes)}）")
SLOT_RE = re.compile(r"Skill v([0-9]+\.[0-9]+\.[0-9]+)(?![0-9.])")
if _parser.footer_count != 1:
    fail(f"登记页 footer 元素有 {_parser.footer_count} 个（须恰 1 个）")
else:
    _footer_text = "".join(_parser.footer_text)
    _slots = SLOT_RE.findall(_footer_text)
    if len(_slots) != 1:
        fail(f"登记页 footer 内 Skill 版本槽位出现 {len(_slots)} 处（须恰 1 处）")
    elif f"v{_slots[0]}" != tag:
        fail(f"登记页页脚版本槽位 v{_slots[0]} 与目标 {tag} 不符")
    _doc_slots = SLOT_RE.findall("".join(_parser.doc_text))
    if len(_doc_slots) != len(_slots):
        fail("登记页 footer 之外出现 Skill 版本字样")
if ok:
    print(f"OK: 登记面校验通过（发布提交 {tag_sha}：登记两面五项逐字一致、version={tag}、sha256 与 bytes 与该提交中客户端实算一致、常量与页脚槽位无误、两面无已下线路径字样）")
sys.exit(0 if ok else 1)
PYEOF_STEP6
    then
      :
    else
      FAIL=1
    fi
  else
    FAIL=1
  fi
fi

if [ "$FAIL" = 0 ]; then
  echo "== 全部通过：${TAG} 发布校验通过 =="
else
  echo "== 有失败项：不许宣布发布完成 =="
  exit 1
fi
