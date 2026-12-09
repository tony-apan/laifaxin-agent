# 连接与本机凭据

本包默认使用来发信网页授权，领取可单独撤销的应用凭据；业务操作仍调用现有 Web 接口并沿用账号权限。下列命令由用户在支持本机脚本的 AI 宿主或终端运行。`$LFX` 是已安装的 `scripts/laifaxin.py` 绝对路径。

## Muse 桌面应用环境

Muse 桌面应用属于可运行本机命令的宿主：其助手可在用户设备上执行终端命令。本包在该环境中的安装与连接路径与其他桌面宿主相同，区别只在权限开启方式：

- 权限前提：该应用按其自身的权限设置管理网络访问与命令执行。用户未在该应用的权限设置中允许相应网络协议时，助手无法读取 GitHub 仓库与接入站内容，安装会停在读取阶段，可能表现为以未获准访问为由拒绝。安装被以其他理由（包括文件内容安全检查）拒绝时，按本节「走不通时的分诊」依提示分别处理。
- 安装路径：安装使用官方安装命令 `npx skills add tony-apan/laifaxin-agent -g -y`，由助手在该应用的终端能力中运行；落盘位置与结果核对方式以接入站安装说明（`https://agent.laifa.xin/doc/skill-setup.md`）所载为准。
- 连接路径：安装完成后，连接即按本页「首次配置」的三步进行（`configure`、`login`、`status`），授权确认由用户在来发信网页完成。首次发起时已知该应用不会自动打开浏览器的，可用 `login --no-browser` 取得链接与用户码；已经运行过 `login` 并取得链接与用户码的，直接使用本次输出完成确认，确认后以 `login --resume` 领取凭据，不因浏览器未自动打开而重新发起授权。
- 走不通时的分诊：按助手给出的拒绝提示区分处理。提示为未获准访问或网络受限的，先核对该应用的权限设置；贸知事技能仓的安装救援指南（`https://skill.maozhishi.com/help/safety-block/`）记录了该应用中打开网络权限开关与新开对话重试的界面步骤，适用于这类网络权限情形。提示为文件内容安全检查的，先在 GitHub 仓库逐文件审阅公开源码，由用户决定是否继续安装；不继续或审阅后仍被拒绝的，保留拒绝提示并按安装说明所载客服渠道（客服邮箱 `help@zhijixinxi.com`、电话 `17091913071`）处理。

## 云端宿主环境（含云端 Muse）

在云端容器或无本地桌面浏览器的 AI 宿主中运行本包时，应按当前执行环境的实际能力边界办理，不以「不是用户个人电脑」或「另一台设备已授权」为由拒绝办理：

- **执行与存储前置核实**：先核实当前执行环境具备 Python 3、对 `https://api.laifaxin.com` 的出站 HTTPS 能力，以及受限配置目录（优先 `LAIFAXIN_CONFIG_DIR` 指向目录，否则 `~/.config/laifaxin-skill/`）。落盘前须核实该目录仅对当前用户私有（新建目录 `0700`、凭据文件 `0600`）、可跨轮持久保存且被排除在任何代码/备份仓库之外；不预设云端目录必然持久。
- **推荐发起命令（防重复覆盖 pending）**：AI 宿主统一优先运行 `python3 "$LFX" login --no-browser --no-wait` 发起授权并立即取回结构化返回。用户在页面点「允许」前，**禁止再次运行不带 `--resume` 的 `login`**（否则可能取消或覆盖旧的待确认请求）；确认后必须在同一执行环境与同一 `--profile` 下运行 `login --resume` 与 `status` 完成领取和回读。

## 授权入口与域名边界（防二次登录）

- **原样使用 CLI 返回链接**：设备码授权入口位于 API 域（`https://api.laifaxin.com/authorize`）。客户端会校验并输出服务端返回的 `url`（完整授权链接使用 `user_code` 查询参数）以及备用的 `verification_uri` + `user_code`。**必须原样打开或向用户交付 CLI 返回的 `url`**（无完整链接时走手输页 + `user_code`），**禁止手工改写或自行拼接 `?code=...` 参数**。
- **严禁让已有账号先登 `web.laifaxin.com`**：对于已有来发信账号的用户，**不要引导先打开 `https://web.laifaxin.com` 登录再跳转授权页**，应直接打开 CLI 返回的 `api.laifaxin.com` 授权链接（或交由云端/外部浏览器打开该链接）完成认证与授权确认。`https://web.laifaxin.com/regist` 仅用于无账号新用户自主注册。
- **冷登录回跳口径（待实证边界）**：未登录会话直接打开 `api.laifaxin.com` 授权链接时，不同登录方式（账号密码、微信扫码、验证码）完成登录后是否必然自动跳回同一授权确认页，**以真实账号实测结果为准**，不作必回跳承诺；若登录后未能停留在授权确认页，按上层引导流程执行恢复或重开，不要让用户空等。

## 首次配置

Skill 默认连接 `https://api.laifaxin.com/api`，网页授权地址为 `https://api.laifaxin.com/authorize`，请求中的 `host` 为 `api.laifaxin.com`。首次配置与登录涉及以下三个子命令（依次用于保存本机连接设置、发起网页授权登录、检查当前连接状态）：

```sh
python3 "$LFX" configure
python3 "$LFX" login
python3 "$LFX" status
```

申请、轮询、取消和撤销统一发送 `client_id=laifaxin`，授权页应用名称为「来发信开放服务」。服务端需登记此 ID；客户端不会回退到旧 ID `laifaxin-skill`。升级前签发的旧 ID 凭据和待确认请求无法继续使用，也不适用通过 `login --resume` 延续；对应的替换方式是在网页「已授权应用」中撤销旧记录，再通过 `login` 重新授权。历史记录仍保留，未过期且未撤销的旧记录仍占凭据名额。

`configure` 只保存本机连接设置。`login` 默认打开服务端返回的 `verification_uri_complete` 一键授权链接，自动带入本次用户码。用户在网页完成登录，核对网页与客户端显示的用户码一致，再选择工作区、勾选核对确认并允许授权。打开链接不会自动批准授权。Skill 不读取网页会话，也不接触用户密码。

一次最多等待 30 秒；尚未确认时返回 `state:pending`，此时不代表已连接。`--no-wait` 选项表示发起网页授权并保存待确认状态后，不等待授权轮询，返回 `state:pending`。网页确认完成后的凭据领取由 `--resume` 选项继续处理。远程或无桌面的宿主环境可使用 `login --no-browser`，返回的 `url` 作为一键授权入口，同时附带 `user_code` 供核对；`device_code` 仅保存于本机，本包连接过程的约束包括：禁止对外展示 `device_code` 或将其复制到网页。

手动输入仅作备用：链接无法使用时，备用方式是由用户打开返回的 `verification_uri` 并输入同一 `user_code`（忽略大小写和连字符）完成核对和确认。若旧站点未返回完整链接，客户端直接打开手动输入页。`authorization_required` 和 `pending` 输出均包含 `url`、`user_code`、`verification_uri`，重试 `--resume` 沿用原请求，不重新申请或延长十分钟有效期。客户端会校验链接站点、路径和用户码；链接不匹配时停止连接。

新授权码由 10 位大写字母组成，每 5 位一组，共 2 组。旧版六组用户码不再接受；升级前尚未完成的请求需要通过 `login` 重新发起。授权请求 10 分钟内有效，独立凭据有效期 30 天，无自动续期，到期后需要重新 `login`。`logout` 子命令用于断开连接，会先在服务端撤销凭据，再清除本机配置；失败时保留配置并显示后端错误。网页的「个人设置 → 安全设置 → 已授权应用」也能随时撤销。

领取凭据时，`authorization_pending` 保持原间隔；`slow_down` 每次将轮询间隔增加 5 秒。网络超时、HTTP 5xx、429 和 HTTP 200 的“操作频繁”会等待后重试；临时故障的等待逐步增加，遵守 `Retry-After`。每次 `login` 只在 `--wait` 的时间预算内串行轮询，返回 `pending` 后保留原设备码、下次请求时间及原始到期时间，后续通过 `login --resume` 继续。拒绝、过期、无效请求及配置错误不会自动重试；过期后需要重新发起 `login`。等待中的连接尚未完成，不代表已成功。

每个账号最多 10 个有效凭据，跨应用、站点及工作区累计；已过期或已撤销的记录不占名额。遇到 `grant_limit_reached` 时，响应包含后端提示和 `manage_url` 供用户查看与处理；该场景不支持自动撤销其他授权，需由用户在授权所属站点撤销不再使用的记录，撤销后仍可在原请求的十分钟有效期内继续领取。本站列表仅显示本站记录。

访问凭据作为不透明字符串保存和发送，不依赖固定前缀或长度。当前服务端签发 `laifaxin_auth_` 凭据，有效期 30 天；旧客户端 ID 或旧前缀凭据需要重新授权。取消和撤销允许在 30 秒内重试同一请求，未确认撤销成功时保留本机凭据。以上重试仅限授权流程，不自动重试邮件发送、批量修改等业务写操作。

网页授权需要站点已部署配套的授权页面和后端接口。返回 404 表示尚未部署。本包连接过程的约束包括：返回 404 时禁止改用密码登录或读取浏览器凭据。已有连接设置不会被默认地址覆盖。

已有测试站或其他站点配置时，可用独立配置切换到 API 站点。之后的业务命令也使用 `--profile api`。

```sh
python3 "$LFX" --profile api configure
python3 "$LFX" --profile api login
```

其他站点可以用 `--base-url` 指定接口地址。本机模式需要先启动连接本机后端的开发网页。

```sh
python3 "$LFX" --profile production configure --base-url https://web.laifaxin.com/api
python3 "$LFX" --profile internal configure --base-url https://test.laifa.vip/api
python3 "$LFX" --profile local configure --base-url http://localhost:5175/api
```

多站点场景下，`login` 需搭配各自对应的配置名使用。每个站点管理自身签发的授权。持有旧版无域名凭据的用户，升级后需在对应站点重新登录授权。

- 兼容方式的启用条件为用户明确选择：`login --method password` 的密码登录沿用 `/user/login` 的 `username/password/host`；密码在交互式终端内隐藏输入，不放在参数、聊天或请求文件中。
- 邮箱验证码登录命令为 `python3 "$LFX" login --method email`，执行后会发送一次验证码，由用户在终端输入后完成登录。短信/微信/滑块等其他登录流程可在 Web 完成后使用用户主动导出的会话；人机验证流程不可绕过。
- Web 认证与 host 相关，兼容的密码/验证码登录可能影响同 host 的旧会话；默认网页授权的 Skill 凭据独立保存，可单独撤销。
- 配置存在用户本机 `~/.config/laifaxin-skill/default.json`，以 600 权限保存；不包含密码。`--profile 名称` 可隔离多个连接，放在子命令之前。`LAIFAXIN_CONFIG_DIR` 可指定本机配置目录。
- 凭据配置及带私密数据的临时请求文件仅限本机留存，不可提交、加入 Skill 压缩包或发送给其他人。

## 已有 Web 会话

用户主动提供的本机会话文件支持两种格式：

```json
{"accesstoken":"由用户本机保存的凭据","orgId":"工作区 ID"}
```

或 Web 主动导出的 `{"state":{"token":"…","orgId":"…"}}`。脚本不会读取浏览器数据库、Cookie 或 localStorage。

```sh
python3 "$LFX" import-session --file /用户本机/私密会话.json
```

`import-session` 会先读取 `/account/current` 验证，再保存配置，且仅输出连接状态。使用后额外的导出文件由用户删除，保留私密配置即可。上方示例中的占位字符串仅用于格式说明，不是真实凭据。

## 工作区与会话失效

```sh
python3 "$LFX" workspaces
python3 "$LFX" workspace 真实的uid
python3 "$LFX" status
python3 "$LFX" logout
```

工作区列表含个人账号和企业，通过 `uid` 与 `isOrg` 识别，正常状态的 `status` 为 `ok`。网页授权绑定一个工作区；列表只返回已授权工作区。切换工作区需要重新通过 `login` 由用户在网页选择目标工作区，`workspace UID` 不能突破授权范围。仅兼容密码/验证码会话支持直接切换已加入的工作区；切换后原工作区的业务对象 ID 不再适用，需在新工作区重新查询。

网页授权允许现有客户、邮件、营销、设置、企业、费用和报表业务接口，但不允许修改账号密码、绑定身份或管理授权。创建/加入其他企业属于网页端操作；个人资料修改、合伙人和提现等账号级操作需授权个人工作区。接口目录包含 Web 的全部契约，不等于当前授权可调用全部路径。部分旧接口尚未完成资源归属校验，网页授权会拒绝调用；遇到这类拒绝时，说明限制并引导用户回网页操作。本包连接过程的约束包括：禁止改用其他凭据绕过。

HTTP 401、403 或 HTTP 203 且 `success:false` 表示当前鉴权失败或权限不足，此时当前操作无法继续，需保留后端提示，恢复途径为重新登录或由企业管理员调整真实权限；不可通过不断尝试其他 `uid` 或绕过权限来继续。

## 请求和运行结果

```sh
python3 "$LFX" catalog contacts
python3 "$LFX" describe /contacts/contacts/show
python3 "$LFX" source packages/api-client/src/crm.ts
python3 "$LFX" request /contacts/contacts/show --body-file /本机/查询.json
python3 "$LFX" request /contacts/contacts/show --body-file /本机/查询.json --execute
```

`request` 默认只预览；加 `--execute` 才联网。此开关是防误运行机制，不代替用户授权，也不要求对已授权操作再问一次。请求体使用文件或 `--body-file -` 从 stdin 读取，避免 shell 拼接业务文本。

客户端不剥响应信封；某些企业接口的 `total/current` 与 `data` 同级。未知响应、业务失败保留后端错误数据并返回非零退出码。凭据字段在输出中遮盖。发信状态中 `state:pending` 表示仍在处理，不代表已发送成功。

本包以 Python 标准库为执行基础。只支持上传文件、不提供本机脚本运行或网络访问的聊天宿主，不能仅靠安装本包直接调用接口；需要该宿主的连接器或另行提供 MCP 服务。
