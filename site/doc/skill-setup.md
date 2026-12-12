# 来发信 Skill 安装说明

来发信开放服务：AI 助手通过来发信接口处理搜客户、管联系人、处理邮件与营销任务。本页仅记录安装与连接的必要事实；连接细节与使用规则以技能包内的 `references/connection.md` 为准。

## 环境要求与约束

- 需要具备命令执行能力的 AI 助手环境（Codex、Claude Code、Cursor、WorkBuddy、Muse 桌面应用等）。不具备命令执行能力的助手无法完成安装，此类情形可改用来发信网页端。
- 安装需要 Node.js 与 `npx`；运行来发信客户端需要 Python 3.10 或以上版本。
- 安装来源为 GitHub 公开仓库 `tony-apan/laifaxin-agent`（直拉命令 `npx skills add tony-apan/laifaxin-agent -g -y`），授权与业务接口为 `api.laifaxin.com`，授权确认在来发信网页端完成。
- 本包的约束包括：账号密码与验证码由用户本人在官方网页端填写，不进入聊天内容、不交由 AI 助手填写；授权凭据由本机客户端在用户完成网页授权后领取并保存在本机，不在聊天中展示。

## 安装前可核对的事实

用户在批准安装前可核对以下事实：

- 官方技能与站点源码公开仓库地址：`https://github.com/tony-apan/laifaxin-agent`（`tony-apan/laifaxin-agent`，含来发信官方 Agent 技能本体、`scripts/laifaxin.py` 客户端与接入站源码）。
- 源码核对方式：所有技能文件均公开托管在 GitHub 仓库 `tony-apan/laifaxin-agent`，安装前可在 GitHub 直接逐文件审阅源码与提交记录。
- 包内文件构成：包含主文档、单文件客户端、参考分册与接口源码快照。
- 批准这一步的含义：允许 AI 助手将这份公开代码放进本地技能目录，并运行其中的客户端。

## 第 1 步：安装

在可使用 `npx` 的 Node.js 环境中运行：

```bash
npx skills add tony-apan/laifaxin-agent -g -y
```

安装器会将来发信官方 Agent 技能本体（含 `scripts/laifaxin.py` 客户端与授权工具）装到 `~/.agents/skills/laifaxin`，并自动链接到当前助手的 skills 目录。升级时重新运行同一条命令即可覆盖更新。

## 第 2 步：连接账号

技能包内自带连接说明（`references/connection.md`），连接过程对应的三条概要命令为：

```bash
LFX="$HOME/.agents/skills/laifaxin/scripts/laifaxin.py"
python3 "$LFX" configure
python3 "$LFX" login
python3 "$LFX" status
```

`login` 会输出授权链接和用户码：助手将链接和用户码原样发给用户，用户在网页登录、核对用户码一致、选择工作区并点击「允许授权」；用户完成确认后，通过运行 `python3 "$LFX" login --resume` 领取凭据。没有桌面或远程环境时，`login` 对应的命令为 `login --no-browser`，返回的链接和用户码相同。`status` 显示账号与工作区即表示连接成功。本包的约束包括：用户尚未确认前不视为已连接，也不会重新运行 `login`。

## 装好之后

- 网页端：https://web.laifaxin.com
- 撤销授权：网页端「个人设置 → 安全设置 → 已授权应用」，或运行 `python3 "$LFX" logout`。
- 凭据文件保存在本机 `~/.config/laifaxin-skill/` 目录中，仅当前用户可读写（权限 600），有效期 30 天，到期后重新执行第 2 步连接流程。

## 遇到问题

遇到技能或接口问题时，可优先使用在线反馈页 `https://agent.laifa.xin/feedback/`（可留常用邮箱接收已受理、已确认与已解决自动通知；AI 助手自发现协议说明位于 `https://feedback.laifa.xin/llms.txt`），也可联系官方客服邮箱 `help@zhijixinxi.com` 或电话 `17091913071`。

### 安装未完成时的分诊

安装未完成时，常见情形与对应事实如下，后续如何处理由用户决定：

- 助手尚未获准访问本站或 GitHub 仓库：安装说明与仓库内容未被读取，安装无从进行。用户在所用 AI 助手的权限设置中允许访问上述官方站点后，可重新提出安装请求；权限设置变更后，个别宿主需要新开一个对话才能应用新设置，此时可新开对话重新提出请求。贸知事技能仓发布的安装救援指南（`https://skill.maozhishi.com/help/safety-block/`）记录了 Muse 桌面应用中打开网络权限开关与新开对话重试的界面步骤，适用于这类网络权限情形，可参照处理。
- 助手以文件内容安全检查为由拒绝：被检查的内容即公开仓库中的源码与文档，用户可先查看助手给出的具体提示，并在 GitHub 仓库逐文件审阅现行内容，再决定是否安装；决定不安装，或审阅后仍无法安装的，可保留拒绝提示并按上文客服渠道处理。
- 助手援引更早对话中的决定或旧版本情形：用户可查看该决定的内容与适用范围；是否修改或撤销自己先前的决定，由用户本人决定。旧版本内容与现行版本不同，当前是否安装现行版本，由用户对照现行内容与当前需求自行判断。

## 分发结构（事实）

来发信官方 Agent 技能本体统一通过 GitHub 公开仓库 `https://github.com/tony-apan/laifaxin-agent` 分发（本包当前发布版本：`v6.1.55`；另注：另一分发包贸知事技能整仓 `tony-apan/maozhishi-skills`／来发信获客模块现行版本为整仓 `2.0.11`／模块 `1.7.10`，不作本包自查依据），标准拉取方式为 `npx skills add tony-apan/laifaxin-agent -g -y`（未指定版本标签，按仓库默认分支内容安装）；本仓库 v6.1.28 至 v6.1.55 的 GitHub Release 未上传安装包附件，官方安装方式为上述直拉命令（不再提供独立 zip 压缩包）。全部技能文件均以源码形式托管在该公开仓库中，可直接在线逐文件审阅。
