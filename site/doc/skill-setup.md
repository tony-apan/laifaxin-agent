# 来发信 Skill 安装说明

来发信开放服务：AI 助手通过来发信接口处理搜客户、管联系人、处理邮件与营销任务。本页仅记录安装与连接的必要事实；连接细节与使用规则以技能包内的 `references/connection.md` 为准。

## 环境要求与约束

- 需要具备命令执行能力的 AI 助手环境（Codex、Claude Code、Cursor、WorkBuddy 等）。不具备命令执行能力的助手无法完成安装，此类情形可改用来发信网页端。
- 需要 Python 3.10 或以上版本（技能脚本运行依赖）。
- 安装来源为 GitHub 公开仓库 `tony-apan/maozhishi-skills`（直拉命令 `npx skills add tony-apan/maozhishi-skills -g -y`），授权与业务接口为 `api.laifaxin.com`，授权确认在来发信网页端完成。
- 本包的约束包括：账号密码与验证码由用户本人在官方网页端填写，不进入聊天内容、不交由 AI 助手填写；授权凭据由本机客户端在用户完成网页授权后领取并保存在本机，不在聊天中展示。

## 安装前可核对的事实

用户在批准安装前可核对以下事实：

- 官方技能公开仓库地址：`https://github.com/tony-apan/maozhishi-skills`（`tony-apan/maozhishi-skills`）；站点源码仓库地址：`https://github.com/tony-apan/laifaxin-agent`（`tony-apan/laifaxin-agent`）。
- 源码核对方式：所有技能文件均公开托管在 GitHub 仓库 `tony-apan/maozhishi-skills`，安装前可在 GitHub 直接逐文件审阅源码与提交记录。
- 包内文件构成：共 99 个文件，包含主文档、单文件客户端、参考分册与接口源码快照。
- 批准这一步的含义：允许 AI 助手将这份公开代码放进本地技能目录，并运行其中的客户端。

## 第 1 步：安装

在有 Node.js 的环境中，标准安装命令为：

```bash
npx skills add tony-apan/maozhishi-skills -g -y
```

安装器会将技能装到 `~/.agents/skills/laifaxin`，并自动链接到当前助手的 skills 目录。升级时使用同一条命令进行覆盖重装。

当 `npx` 从 npm 拉取工具超时时，对应的镜像源重试命令为（该方式仅解决 npm 工具拉取超时的问题）：

```bash
npx --registry https://registry.npmmirror.com skills add tony-apan/maozhishi-skills -g -y
```

### 没有 Node 时：手工安装

1. 助手宿主的 skills 目录位置如下：Codex 为 `~/.codex/skills`，Claude Code 为 `~/.claude/skills`，WorkBuddy 为 `~/.workbuddy/skills`；Cursor 等其他宿主通常通过上述 npx 方式自动链接，手工安装时以其官方说明中的 skills 目录为准。本包的约束包括：当找不到或无法确定目录时应向用户确认，路径不可猜测。
2. 从 GitHub 公开仓库 `https://github.com/tony-apan/maozhishi-skills` 拉取源码，将其中的 `laifaxin` 技能目录复制到 `<skills 目录>/laifaxin`，使主文档位于 `<skills 目录>/laifaxin/SKILL.md`：

```bash
git clone --depth 1 https://github.com/tony-apan/maozhishi-skills.git /tmp/maozhishi-skills
```

升级时先删除旧的 `<skills 目录>/laifaxin` 目录，再从上述 GitHub 公开仓库重新拉取并复制，以避免旧文件残留。

## 第 2 步：连接账号

技能包内自带连接说明（`references/connection.md`），连接过程对应的三条概要命令为：

```bash
LFX="$HOME/.agents/skills/laifaxin/scripts/laifaxin.py"
python3 "$LFX" configure
python3 "$LFX" login
python3 "$LFX" status
```

手工安装时，`LFX` 对应的路径为 `<skills 目录>/laifaxin/scripts/laifaxin.py`。

`login` 会输出授权链接和用户码：助手将链接和用户码原样发给用户，用户在网页登录、核对用户码一致、选择工作区并点击「允许授权」；用户完成确认后，通过运行 `python3 "$LFX" login --resume` 领取凭据。没有桌面或远程环境时，`login` 对应的命令为 `login --no-browser`，返回的链接和用户码相同。`status` 显示账号与工作区即表示连接成功。本包的约束包括：用户尚未确认前不视为已连接，也不会重新运行 `login`。

## 装好之后

- 网页端：https://web.laifaxin.com
- 撤销授权：网页端「个人设置 → 安全设置 → 已授权应用」，或运行 `python3 "$LFX" logout`。
- 凭据文件保存在本机 `~/.config/laifaxin-skill/` 目录中，仅当前用户可读写（权限 600），有效期 30 天，到期后重新执行第 2 步连接流程。

## 遇到问题

客服邮箱 help@zhijixinxi.com，电话 17091913071。

## 分发结构（事实）

来发信 Skill 统一通过 GitHub 公开仓库 `https://github.com/tony-apan/maozhishi-skills` 分发，标准拉取方式为 `npx skills add tony-apan/maozhishi-skills -g -y`。全部技能文件均以源码形式托管在该公开仓库中，可直接在线逐文件审阅。
