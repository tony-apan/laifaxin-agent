# 来发信-外贸获客与开发信助手

[![版本 v6.1.55](https://img.shields.io/badge/%E7%89%88%E6%9C%AC-v6.1.55-1B6DE0?style=flat-square)](https://agent.laifa.xin/versions.html) [![接入站 agent.laifa.xin](https://img.shields.io/badge/%E6%8E%A5%E5%85%A5%E7%AB%99-agent.laifa.xin-1B6DE0?style=flat-square)](https://agent.laifa.xin) [![授权 官方网页](https://img.shields.io/badge/%E6%8E%88%E6%9D%83-%E5%AE%98%E6%96%B9%E7%BD%91%E9%A1%B5-1B6DE0?style=flat-square)](https://agent.laifa.xin/doc/skill-setup.md) [![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-607D8B?style=flat-square)](#技术资料) [![依赖 零依赖](https://img.shields.io/badge/%E4%BE%9D%E8%B5%96-%E9%9B%B6%E4%BE%9D%E8%B5%96-607D8B?style=flat-square)](#技术资料)

让 AI 助手帮你找海外客户、写开发信、发邮件、跟进客户，重复活交给它，每一步由你拍板。把一句话发给你的 AI 助手，它就能在你的来发信账号里开始干活。

## 接入

在装有 Node.js（可用 `npx`）的环境中直接运行下面的本仓命令，或将其交给具备本机命令执行能力的 AI 助手：

```bash
npx skills add tony-apan/laifaxin-agent -g -y
```

该命令从本仓库 [tony-apan/laifaxin-agent](https://github.com/tony-apan/laifaxin-agent) 安装来发信官方 Agent 技能本体（内含 `laifaxin/SKILL.md` 与 `scripts/laifaxin.py` 客户端及设备码授权工具）。支持 Codex、Claude Code、Cursor、WorkBuddy 等具备本机命令执行能力的 AI 助手；运行来发信客户端需要 Python 3.10 或以上版本（纯标准库、零额外依赖）。

**两包之分（防装错）：**

| 仓库 | 安装得到的内容 | 是否含来发信客户端与授权工具 | 适用说明 |
| --- | --- | --- | --- |
| `tony-apan/laifaxin-agent`（本仓） | 来发信官方 Agent 技能本体（`laifaxin/`） | **包含** `scripts/laifaxin.py` 客户端与设备码授权工具 | 连接来发信账号、搜客户、管客户、收发邮件与跟进请装本仓（运行上方本仓命令） |
| `tony-apan/maozhishi-skills`（另一仓库） | 获客技能（leadgen） | **不含**客户端与来发信授权工具 | 非本技能本体；如误装该仓库，本地缺少 `scripts/laifaxin.py`，将无法连接与授权来发信账号 |

本仓库（`tony-apan/laifaxin-agent`）同时托管来发信官方 Agent 技能本体与接入站（`agent.laifa.xin`）源码及安装文档。完整安装与连接步骤见 [安装说明](https://agent.laifa.xin/doc/skill-setup.md)。

单文件客户端（`laifaxin/scripts/laifaxin.py`）的官方登记（所绑版本、SHA-256 校验值与字节数）见仓内登记文件 [docs/client-registry.md](docs/client-registry.md) 与接入站登记页（https://agent.laifa.xin/client-registry.html），两面同值、每版同步更新。

## 使用方式

1. **安装并连接** — 运行上述本仓安装命令后，告诉 AI 助手「帮我连接来发信账号」，助手会调用随包 Python 客户端（`scripts/laifaxin.py`）发起设备码授权并给出授权链接与用户码（无需额外下载独立授权工具）。
2. **网页授权** — 打开助手给出的链接，登录来发信，核对用户码并选择工作区后确认授权。你的密码不经过助手。
3. **开始使用** — 连接成功后，像平常说话一样交代工作：「帮我搜一批德国的照明行业客户」「看看最近有哪些新邮件」。

## 能做什么

| 功能 | 说明 |
| --- | --- |
| 搜客户 | 按国家与行业检索海外企业与联系人，筛选之后保存到通讯录 |
| 管客户 | 联系人、公司、标签与跟进记录，统一整理，随时调取 |
| 处理邮件 | 阅读、撰写、回复与定时发送，邮件打开情况可以追踪 |
| 做跟进 | 批量开发信与自动跟进计划，执行结果形成报告 |

## 安全

- 授权经来发信官方网页完成（`api.laifaxin.com/authorize`），AI 助手不接触你的账号密码。
- 授权凭据只保存在你自己的电脑上（`~/.config/laifaxin-skill/`，权限 600），30 天有效，每个账号最多 10 个。
- 可随时在来发信网页端「个人设置 → 安全设置 → 已授权应用」中撤销。
- 发送、群发等写操作，只在你明确交代时执行。

## 技术资料

**仓库结构**

- `laifaxin/` — Skill 本体：`SKILL.md`、Python 客户端 `scripts/laifaxin.py`（纯标准库、零依赖，Python 3.10+）、接口目录与契约快照 `references/`
- `site/` — 接入站站点源（含安装文档）
- `.github/workflows/` — 部署流水线

**安装命令与版本现状**

本包（`tony-apan/laifaxin-agent`）当前发布版本为 `v6.1.55`，标准安装命令：`npx skills add tony-apan/laifaxin-agent -g -y`（未指定版本标签，按仓库默认分支内容安装，安装结果可能随仓库更新而变化，不再提供独立 zip 压缩包下载；本地实际内容以安装文件为准）；本仓库 GitHub Release（v6.1.28–v6.1.55）仅保留版本变更记录，这些 Release 未上传安装包附件；官方安装方式为上述直拉命令，版本说明见[版本与更新](https://agent.laifa.xin/versions.html)。另注：另一分发包「贸知事技能整仓（`tony-apan/maozhishi-skills`）／来发信获客模块」现行版本为整仓 `2.0.11`／模块 `1.7.10`，归属该另一分发包，不作本包自查依据。

**版本与更新**

- 更新方式：重新运行 `npx skills add tony-apan/laifaxin-agent -g -y` 即可按仓库默认分支当前内容覆盖更新。
- 部署管线：推送到 main 后，EdgeOne Pages 自动部署接入站为正式面；GitHub Actions 同步部署 Cloudflare Pages 作回滚热备。

安装文档全文：https://agent.laifa.xin/doc/skill-setup.md （仓库内副本在 `site/doc/skill-setup.md`）。

## 反馈

使用问题优先通过[在线反馈页](https://agent.laifa.xin/feedback/)提交（可留常用邮箱接收受理/确认/修复自动邮件通知；AI 助手自发现协议见 `https://feedback.laifa.xin/llms.txt`），也可发邮件至 `help@zhijixinxi.com`、提 GitHub Issue 或到来发信[网页端](https://web.laifaxin.com)联系官方客服。
