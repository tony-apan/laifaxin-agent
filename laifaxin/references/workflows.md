# 来发信业务流程索引

常规检索路径为：先按任务类型确定模块，再通过 `catalog`/`describe` 定位接口，随后查阅相关 `contracts/` 文件。下表路径是随包契约快照中的路径，不要求安装者拥有源码仓库。快照只作请求规则参考，不直接执行其中的 TypeScript。

| 用户任务 | catalog 搜索词 | 关键契约文件（位于 contracts/） |
| --- | --- | --- |
| AI 数据库、企业检索、推演方案、产品匹配 | refine | apps/web/src/api/refine.ts |
| 搜公司域名/名称、领英公司、批量搜索、客户保存记录 | prospect、linkedin、clues | apps/web/src/api/prospect.ts |
| 公司资料、邮箱、AI 评分、相似公司 | company-detail、rating | apps/web/src/api/company-detail.ts、rating.ts |
| 谷歌地图数据、标签、搜索邮箱、导出 | clouds、map-data | apps/web/src/api/clouds.ts、crm-export.ts |
| 联系人、公司、视图、批量操作、回收站 | contacts、views、recycle | packages/api-client/src/crm.ts、crm-contact.ts、crm-company.ts、crm-recycle.ts；packages/core/src/crm.ts |
| 跟进记录、待办任务、客户动态 | record、contact-history | packages/api-client/src/follow.ts、tasks.ts；apps/web/src/api/contact-history.ts |
| 客户导入和导出 | import、export | apps/web/src/api/crm-import.ts、crm-export.ts |
| 新邮件系统（优先）：收发邮件、全文/附件搜索、详情、草稿、定时/分别发送、发信队列、追踪时间线、新附件库、外贸/全渠道统计 | mails-v2 | apps/web/src/api/mail-v2.ts |
| 旧版邮件收发兼容（仅当 V2 未覆盖或站点未放行 V2 时回退）、翻译、邮件地址拉黑 | mails、mail | apps/web/src/api/mail.ts；packages/core/src/mail.ts、mail-address.ts、mail-reply.ts |
| 邮件群发、跟进计划、营销追踪和报告 | marketing、sequences、tasks/mass | apps/web/src/api/marketing.ts |
| 标签、字段、模板、短语、签名、附件库、产品档案、黑名单 | tags、fields、content、attachment、products、blacklist | apps/web/src/api/tags.ts、content.ts、attachment-library.ts、products.ts、blacklist.ts；packages/api-client/src/fields.ts |
| 邮箱账号、系统发信账号、发送时段 | sending、mailbox、schedule | apps/web/src/api/sending.ts |
| 企业、成员、角色、部门、配额、邀请 | enterprise | apps/web/src/api/enterprise*.ts；packages/api-client/src/workspace.ts、permissions.ts |
| 账户、个人资料、密码/绑定等安全设置 | account、personal、user | packages/api-client/src/account.ts、personal.ts、auth.ts；packages/core/src/auth.ts |
| 余额、充值订单、消费、优惠、福利、邀请奖励 | expenses、partner、growth | apps/web/src/api/expenses.ts、topbar.ts、partner.ts、growth-tasks.ts |
| 通知、我的后台任务、统计分析 | notifications、operation、reports | apps/web/src/api/notifications.ts、topbar.ts、reports.ts |
| 图片、附件、导入文件 | file | apps/web/src/api/upload.ts；packages/core/src/upload.ts |

## 搜客户 → 保存 → 联系人

1. 客户搜索依据目标国家、行业、公司关键词和数量条件，分别对应 AI 数据库、领英或域名搜索接口。筛选字段和操作符依对应模块而定，高级筛选表达式不可混用。
2. 搜索响应出现 `waiting` 时先查任务；额度用尽时保留 `dailyUsedUp/monthlyUsedUp` 信息。本包的约束包括：禁止自行开启额外扣点。
3. 联系人保存路径取决于来源，具体定义见 `packages/core/src/crm.ts` 中的 `SAVE_ENDPOINT` 和 `SaveContactsForm/Context`；企业详情主键与 CRM 公司 `c_id` 并非同一字段，不可混用。
4. 保存接口返回后台 ID 后，实际保存数量需通过查询该任务结果核实，而非以计划数量为准。领英 `relation:gte` 表示总数下限，最多可浏览 10,000 家，无法保证导出全部匹配结果。

## 列表与批量管理

- AI 数据库 `/refine/company-list` 的 `pageSize` 为 1–10，`current` 为 1–10000 的整数；脚本在发送前拦截超出范围或类型不符的已传入参数。其他分页接口的 `pageSize` 为 1–100。分页均从 `current: 1` 开始，按用户需要的数量逐页读取。
- 查询最新一条客户保存记录对应的接口为 `/clues/company-save-list`，请求体为 `{"current":1,"pageSize":1,"filter":{"status":"total"},"sort":{"create_time":-1}}`。若站点返回 422，后端提示中的字段和范围信息需原样保留。
- 标签、字段、负责人和对象 ID 都从当前工作区查询。字段编辑遵循该字段 dataIndex、类型和值域。
- CRM `viewId:'all'`，视图作用由 filters 表达；范围参数按 `baseParams` 生成。邮件、跟进计划和地图数据各自有对应的范围构造函数。
- 企业成员分页的 `data` 是数组、`total/current` 在信封顶层，当前页长度不代表全量总数。
- 批量范围为全部匹配时，执行前向用户报告筛选摘要和数量；范围未经确认时仅停留在预览阶段，不静默扩大范围。

## 邮件与营销

### 新邮件系统（`/mails-v2/*`，AI 优先使用）

来发信已上线新邮件系统（`/mails-v2/*`，共 45 个接口，完整契约见 `apps/web/src/api/mail-v2.ts`，参数全表见 `api-params.md` 第三十八章）。**AI 处理日常邮件收发、搜索、草稿、批量操作、发信队列追踪及外贸邮件统计时，应优先使用 `/mails-v2/*`**；发件人别名维护（`/mailbox/sender-*`）、邮件模板/短语/签名、群发任务（`/tasks/mass/*`）和智能跟进（`/sequences/*`）仍走对应模块；若目标站点对应用授权尚未放行 `/mails-v2/*`（返回 HTTP 403/404），再回退至下方旧版 `/mails/*` 并向用户说明。

1. **查邮箱账号、目录树与未读数**：
   - `POST /mails-v2/accounts`（`{}`，企业管理角色可带 `owners`、`includeDisabled`）返回当前可访问的全部邮箱与目录树（系统邮箱 `maid: "system"`，已绑定自有邮箱为真实 `maid`，含 `folders[]` 里的 `folderId`/`boxName`/`parent`/`totalCount`/`unseenCount`）。
   - 存储用量走 `POST /mails-v2/storage`（`{}`）；分类标签维度未读数走 `POST /mails-v2/tag-unread-counts`（`{}`）；触发单个自有邮箱立即增量同步走 `POST /mails-v2/account-sync`（`{"maid": "..."}`）。
   - 自动推荐 IMAP/SMTP 配置走 `/mails-v2/server-config`（`{"email": "..."}`）；连通性探测 `/mails-v2/account-probe` 及绑定/修改/停用 `/mails-v2/account-add|account-save|account-delete` 涉及邮箱密码或授权码，仅在用户明确授权并按安全规则提供凭据时操作，不向聊天回显密码。
2. **列表、全文/附件搜索与邮件详情**：
   - `POST /mails-v2/list`：支持跨邮箱聚合（省略 `maid`）或单箱查询（`maid: "system"` 或真实 `maid`），可按 `folderId`、`boxName`、`parent`、`direction`（`"in"|"out"|"draft"`）、`status`（`0` 未读 / `1` 已读 / `2` 已回复）、`hasAttach`、`tag`、`domain`、`toDomain`、`allAddr`、`fromAddr`、`toAddr`、`countryCode`（ISO 二字码）、`attachExt`、`minSizeBytes`/`maxSizeBytes`、`dateFrom`/`dateTo`（毫秒）筛选；全文检索支持 `keyword` + `searchScope`（`"all"|"mail"|"subject"|"body"|"attach_all"|"attach_name"|"attach"`）+ `matchMode`（`"exact"` 默认精准 / `"fuzzy"` 模糊）；分页传 `page`/`pageSize`（1–100）或游标 `cursor`（上页 `nextCursor`，深度翻页 O(1)）。
   - 搜索分面聚合（发件人/目录/时间桶/附件/已读数）走 `POST /mails-v2/search-facets`（复用 `list` 同套筛选键）。
   - `POST /mails-v2/detail`：传 `{"mailId": "...", "markSeen": false, "bodyMode": "inline"}`。**注意：`markSeen` 默认 `true` 会把未读邮件标为已读**，仅浏览摘要或核对状态时不改已读态请显式传 `markSeen: false`；AI 端推荐传 `bodyMode: "inline"` 直接读取服务端安全净化后的 `html`/`text`（若用 `presign` 且返回 `bodyUrl`，需在不携带来发信认证头的前提下直接 GET 该短期 OSS JSON 链接）。下载邮件附件先调 `POST /mails-v2/attachment-presign`（`{"mailId": "...", "attId": "..."}`）获取 10 分钟临时下载链接。
3. **单封 / 分别 / 定时发信（`POST /mails-v2/send`）**：

   最小请求体（无需先建模板或任务，支持立即或定时入队）：

   ```json
   {
     "maid": "system",
     "to": ["zhangsan@example.com"],
     "subject": "主题",
     "html": "<p>正文 HTML</p>",
     "sendSource": "ai_api",
     "clientRequestId": "lfx-20261227-001"
   }
   ```

   - **核心字段与与旧版差异**：
     - `maid`：取自 `/mails-v2/accounts`（系统邮箱为 `"system"`，自有邮箱为真实 `maid`）。系统邮箱可选传 `sender` 指定发信人别名（来源于 `/mailbox/sender-list`）；
     - `to` / `cc` / `bcc`：支持字符串数组（推荐，如 `["a@example.com"]`）或逗号分隔字符串，不必再强制 `<邮箱>` 包裹；
     - **`sendSource` 与 `clientRequestId`**：推荐 AI 显式传 `sendSource: "ai_api"`（便于全渠道统计准确归类 AI 发信）并附带唯一 `clientRequestId`（≤128 字符，防止弱网重试造成重复发信）；
     - `senderName`（可选，单行字符串，trim 后 ≤128 字符）与 `replyTo`（可选，单个回信地址，≤320 字符）；
     - **追踪**：默认开启打开追踪，可用 `track: true|false` 或细粒度 `trackOptions: {"open": true, "click": false}` 控制；
     - **分别发送**：`separate: true`（一人一封独立入队与追踪，单次上限 50 人，**与 `cc`/`bcc` 互斥**），可配合 `separateOverrides`（以小写收件人邮箱为 key 覆盖 `subject`/`html`/`text`）；
     - **定时发送**：传 `scheduledAt`（ISO 8601 字符串或正整数毫秒时间戳，**须晚于当前至少 1 分钟、最多提前 30 天**，不传则立即入队）和可选 `scheduledTimezone`（如 `"America/New_York"`）；
     - **回复/转发与优先级**：支持 `inReplyTo`（原邮件 `messageId`）、`references`（`Message-ID` 数组）、`urgent: true`、`requestReadReceipt: true`、`appendSent: true`、`draftId`（提交成功后自动删除对应 V2 草稿）；
     - **系统邮箱边界（重要）**：`maid: "system"` 在 `/mails-v2/send` 下**暂不支持附件**（`SYSTEM_MAILBOX_ATTACHMENT_UNSUPPORTED`，带附件需切换已绑定的自有邮箱）且继续禁发中国地区邮箱（`DOMESTIC_RECIPIENT_BLOCKED`）；系统邮箱提交时仅预检点数余额与企业成员配额，发送前原子扣点，取消定时或永久失败不扣点。
   - **新邮件附件库（自有邮箱发附件优先用）**：
     - 查库：`POST /mails-v2/attachments`（`{keyword?, category?, page, pageSize}`）；上传：`POST /mails-v2/attachments/upload`（`{filename, contentType?, contentBase64, source?: "upload"|"compose", maid?}`，单文件 ≤15MB，自动 SHA256 去重），拿到 `userAttId` 后在 `/mails-v2/send` 的 `attachments` 中传 `[{"userAttId": "..."}]`；转发/回复带原邮件附件可传 `{"sourceMailId": "...", "sourceAttId": "..."}`；预览下载/改名/删除走 `/mails-v2/attachments/presign|rename|delete`。
   - **发信队列状态、取消与重试**：
     - `/mails-v2/send` 为异步入队，单封返回 `jobId`（分别发送返回 `batchId` 与 `jobs[]`）。取得 `jobId` 后运行 `python3 "$LFX" send-job-status JOB_ID --wait 30`（或调用 `POST /mails-v2/send-job-status`）轮询，直至进入终态：`sent`（已发出）、`failed`（失败，查看 `errorCode`/`errorMessage`）、`uncertain`（投递状态待确认）、`cancelled`（已取消）。
     - 查队列列表走 `POST /mails-v2/send-jobs`（支持按 `maid`/`status`/`statuses` 筛选）；取消排队或未到点定时任务走 `POST /mails-v2/send-job-cancel`（`{"jobId": "..."}`）；重试失败任务走 `POST /mails-v2/send-job-retry`（`{"jobId": "..."}`）。**严禁对 `uncertain` 状态擅自传 `confirmUncertain: true` 重试**——必须先由用户确认是否重复投递后再执行。
4. **草稿箱与写信辅助**：
   - 草稿列表/保存/详情/删除：`POST /mails-v2/drafts`、`POST /mails-v2/draft-save`（新建省略 `draftId`、更新传 `draftId`，字段为 `maid`/`mode`/`sourceMailId`/`toAddrs`/`ccAddrs`/`bccAddrs`/`subject`/`html`/`attachments`/`inReplyTo`/`referencesIds`/`scheduledAt`/`scheduledTimezone`）、`POST /mails-v2/draft-get`、`POST /mails-v2/draft-delete`。
   - 收件人双源联想（CRM + 邮件往来）：`POST /mails-v2/recipient-suggest`（`{"keyword": "...", "limit": 12}`）；批量解析收件人 CRM 资料：`POST /mails-v2/contacts-resolve`（`{"emails": [...]}`，最多 50 个）。
5. **批量动作、大批量异步任务与分类反馈**：
   - 小批量（1–500 封）：`POST /mails-v2/action`（`{"mailIds": [...], "action": "mark_seen"|"mark_unseen"|"move"|"move_to_trash"|"delete_local"|"tags"|"set_tags"|"add_tags"|"remove_tags", "targetFolderId?": "...", "tags?": [...]}`；`action: "move"` 必传 `targetFolderId`，不得传旧版 `MailScope` 键）。
   - 按筛选条件大批量异步任务：`POST /mails-v2/batch-job`（按 `maid`/`folderId`/`boxName`/`parent`/`tag`/`status`/`hasAttach` 筛，返回 `async: false` 表示小批量同步完成，`async: true` 则轮询 `POST /mails-v2/batch-job-status` 并可经 `POST /mails-v2/batch-job-cancel` 取消）。
   - 智能分类纠错：`POST /mails-v2/sorting-report`（`{"mailId": "..."}`）。
6. **单封追踪与外贸/全渠道统计**：
   - 单封打开/点击/下载/回复计数与事件时间线：`POST /mails-v2/tracking`（`{"mailId": "...", "limit": 50}`）。
   - 核心外贸邮件统计（收发/SLA/客户生命周期/地理/账号健康度）：`POST /mails-v2/stats`（`range: "today"|"7d"|"30d"|"90d"|"1y"`，可选 `maid`/`owners`/`refresh`）；按国家下钻域名：`POST /mails-v2/stats/geo/country`（必传 `countryCode`）。
   - 全渠道统计（人工 / AI / 群发 / 智能跟进对比，支持 `sendVia: "all"|"own_mailbox"|"platform_relay"` 与 `filterMpp: true` 过滤代理打开）：`POST /mails-v2/stats/omnichannel`；群发营销统计与 A/B 主题变体：`POST /mails-v2/stats/campaigns`、`POST /mails-v2/stats/campaigns/detail`（必传 `gtid`）；智能跟进序列分步转化漏斗：`POST /mails-v2/stats/sequences`；团队查阅/下载审计日志：`POST /mails-v2/stats/team-access-logs`（`pageSize` 上限 50）；定时统计周报配置与测试发送：`POST /mails-v2/stats/digest-get`、`POST /mails-v2/stats/digest-save`、`POST /mails-v2/stats/digest-test`。

### 单封发送/定时（旧版 `/mails/*` 兼容）

> 优先使用上方 **新邮件系统（`/mails-v2/*`）**；仅当需要系统邮箱直发旧版附件、或目标站点应用授权尚未放行 `/mails-v2/*` 时使用本节旧版流程。

1. 真实的 `maid/sender` 需从邮箱账号、系统发信账号和可用发件人接口查询获得。发件邮箱地址不能直接充当 `maid`；系统通道可能消耗通用点数。
2. 邮件正文来源包括草拟与读取既有邮件，发信前的核对项包括完整正文、收件人/抄送/密送、主题、附件和发送时间。仅需列表摘要的场景不调用 `mail-open`（该接口会把未读邮件标为已读）。
3. HTML 只存在 `downloadUrl` 时，邮件完整正文可能在 EML 中，列表 `text` 摘要不等同于完整正文。邮件文件下载仅限于用户要求阅读的邮件，下载时不携带来发信认证头，也不自动加载邮件中的外部追踪图片；EML 可通过 Python 标准库 `email` 解析。
4. 正文图片和附件先通过 `upload` 上传，待 `/file/save-log` 登记成功后方可用于发信。本地附件引用使用返回的 URL/name/size；库附件使用选项中的 `value` 作为 `attIds`。
5. 发信请求体的构造规则见 `apps/web/src/api/mail.ts` 的 `composeBody`。`to/cc/bcc` 是逗号分隔字符串；`attNormal:true`；即时发送 `sendAtOnce:true`，定时发送则为 `false` 且带未来 90 天内的 `timeStart`。定时时间的展示形式为带时区的具体日期时间；`timeStart` 的单位严格为毫秒而非秒（两者相差 1000 倍，秒级时间戳不适用）。
6. 获得发送授权后调用的提交接口为 `/mails/sendmail-add`。取得 `sendId` 后，可通过 `send-status SEND_ID --wait 30` 查询发送状态；状态达到 `finished` 且核对总数一致后才算完成。若存在失败项，结果中会包含各失败项的 `to` 和后端 `message`，已成功的收件人不可重复发送。

**单发直发配方（直接设置收件人、主题、正文）**：单发与普通写信共用 `POST /mails/sendmail-add`，无需先建模板或任务。**适用范围**：以下结论在「仅系统账号、无绑定邮箱」的工作区实测；绑定自有邮箱后，`maid` 与 `sender` 以该账号在 `/mails/accounts-list` 的行与已发送记录为准（自有通道未逐项实测）。最小请求体（逐字段省略验证过，六个字段缺一不可）：

```json
{
  "maid": "system",
  "sender": "1804106008.z7pvxh",
  "to": "<zhangsan@example.com>",
  "subject": "主题",
  "html": "<p>正文 HTML</p>",
  "sendAtOnce": true
}
```

- `maid` 取自 `/mails/accounts-list` 的账号行（系统账号为 `system`）；`sendAtOnce` **必填**，缺了后端会明确报错「需要明确 sendAtOnce」。其余字段（`single`、`track`、`senderName`、`replyTo`、`attNormal`、`attIds`、`attachments` 等）都可省略；`attNormal` 是网页端恒发 `true` 的固定字段，省略不影响发送（带附件时同样实测可省）。
- **发件人标识 `sender`（实测）**：该字段要求使用**完整标识**（形如 `1804106008.z7pvxh`），只填 `/mailbox/sender-items` 里的裸 `name`（如 `z7pvxh`）会被拒绝。**新号无已发记录时直接走 `/mailbox/sender-list`**——传 `{"current":1,"pageSize":20,"filter":{},"sort":{}}`（**必须传 `current`**，传 `{}` 会回 422 `"current" is required`），返回行自带完整 `name`（如 `z7pvkp.z7pvkp` 用于单发 `sender`）与 `_id`（用于跟进计划 `step-create` 的 `senders`），无需先跑通第一封或查看网页下拉。若同时按 `/mails/mails-list` 回读已发/收件/草稿列表，**`filter.parent` 必须传空串 `""`**（如 `{"maid":"system","parent":"","boxName":"OUTBOX","keyword":""}`，匹配 `/mails/accounts-list` 子节点实际 `"parent": ""`；实测传 `"parent": "/"` 会触发 `INBOX`/`OUTBOX` HTTP 524 超时并导致 `Drafts` 混出全箱 734 封）。
- **统计口径澄清（P-040 实测）**：`/mails/sendmail-add` 系统通道直发只计入 `OUTBOX` 与 `/mails/track-info`（传 `sid` 取邮件行 `ssid`），不自动归入群发任务列表或跟进计划效果分析。
- **报错对照（实测）**：「发送对象地址格式错误」＝收件人没按 `<邮箱>` 格式写；「需要明确 sendAtOnce」＝漏传 `sendAtOnce`。「该邮箱无法发送，请联系客服解锁发送」**一词三义**：① **收件人是中国地区邮箱**（QQ、163、126、新浪等）——平台配合反诈的禁发规则，系统通道与平台代发都禁（实测对照：同账号同通道发 email@zhijixinxi.com 成功、发 QQ 邮箱立刻回此错）；确需向国内邮箱发送时，需联系官方客服完成认证、申请加入白名单后再发；**测试发送的收件人仅限非国内邮箱，默认 email@zhijixinxi.com**。② `sender` 用了裸 `name` 而不是完整标识（实测对照：同账号裸 `name` 必报此错、换完整标识即发送成功）。③ 发件身份被停用。排查顺序依次为：核实收件人是否属于国内邮箱 → 核对发件标识 → 检查账号与身份状态；**该报错并不等同于「通道被锁」或「账号被锁」，不可作此表述**。
- **收件人格式（源码＋实测）**：`to/cc/bcc` 的每个地址必须是 `<邮箱>` 或 `显示名 <邮箱>` 形式，多人用英文逗号拼接；只写裸邮箱会被后端拒绝。网页端「快速发邮件」用的就是 `<邮箱>` 形式。`cc` 实测可正常投递；`bcc` 同格式（未单独实测投递）。
- `single`（实测）：`true` 为分别发送（每个收件人单独一封、互不可见，发送状态的总数＝收件人数）；`false` 为群发（一封同达所有收件人，收件端 To 头里能看到全部收件人，发送状态总数＝1）。**省略 `single` 时按群发处理**（实测），多人分别发送及给单个收件人直发时均需显式传入 `true`。
- **正文格式（实测）**：`html` 字段传 HTML，与网页编辑器产出一致——段落用 `<p>`、换行用 `<br>`、加粗用 `<strong>`；只传纯文本（带 \n）会连成一段。`text` 纯文本版可选（网页端从 HTML 自动提取；实测只传 `html` 时收件端段落完好）。
- **追踪（实测）**：`track: true` 会在正文末尾埋一个隐藏追踪像素（收件端 HTML 里可见 `0×0` 的 img，指向发信域名下的 `/center/r/<令牌>.png`），用于统计打开；`false` 则不埋。打开数据通过 `/mails/track-info` 查询，参数名是 `sid`，取值是已发送记录里的 `ssid` 字段——它就是像素网址里那串令牌（实测对应）；发送返回的 sendId 是另一个标识（发送会话号，与记录 `_id` 也不同），三者不可混用。接口本身实测可调通，但真实打开事件是否回录未端到端验通（测试环境拉不到像素图），查到空数组不等于没人打开；本条结论待后续实测进展更新。
- **定时（实测）**：`sendAtOnce: false` ＋ `timeStart`（毫秒时间戳）用于预约发送；提交成功返回的是邮件 `id`（不是 sendId），到点自动发出（实测准时）。改期 `/mails/change-timer`（`{id, timeStart}`）、取消 `/mails/cancel-timer`（`{id}`）均实测可调通；取消是幂等的（重复取消不报错），因此取消是否生效需通过 `mails-list` 回查确认——当 `_id` 与预约返回 `id` 完全一致的那条记录（记录编号与预约 id 是同一个，实测对照）落在 `Drafts` 箱且 `timeStart` 为 null 时，即代表取消生效。`timeStart` 必须是未来 90 天内的毫秒时间戳——缺失或超限时后端明确报错「定时发送需要未来 90 天内的毫秒时间戳 timeStart」（报错原文实证）。定时邮件到点发出后，打开数据同样走 `track-info`，`sid` 取已发送记录的 `ssid`。
- **发件人显示名称 `senderName`（可选，后端已支持）**：调用 `/mails/sendmail-add` 时可通过 `senderName` 为本封邮件临时指定发件人显示名称（参数名是 `senderName`，而非 `fromName` 或 `sendName`）。校验规则：字符串，trim 后最长 64 字符，不能包含换行或空字符（`\r`/`\n`/`\0`）；留空或省略时回退到账号默认名称。立即发送与定时发送均支持；定时邮件重新排期（带 `id`）时若未传或传空字符串会清空此前保存的 `senderName`。双通道表现：系统通道用 `senderName || 账号默认 fromName`（不改发件账号与域名）；自有 SMTP 通道覆盖 `From`、默认 `Reply-To` 与 `Disposition-Notification-To`（回退顺序：`senderName` → 账号 `mail_name` → 发件邮箱前缀）。修改账号级默认发件人名称的入口仍是网页端「设置 → 系统账号」或 `/mailbox/sender-save`（传 `{id, fromName}`；`name` 与 `domain` 创建后不可改）。
- **自定义回信邮箱 `replyTo`（可选，后端已支持）**：调用 `/mails/sendmail-add` 时可通过 `replyTo` 为本封邮件指定回信地址。格式与校验：单个地址字符串，支持纯邮箱（`reply@example.com`）、尖括号邮箱（`<reply@example.com>`）、`显示名 <邮箱>` 或 `"显示名" <邮箱>`；trim 后最长 320 字符（显示名最长 128 字符，未加引号的显示名不能含 `< > " , ; :`），不能包含换行或空字符，**不支持逗号分隔多个地址**（格式错误时后端返回「回信邮箱格式错误」）；留空或省略时使用默认回信地址。立即发送、定时发送（重排期带 `id` 且未传或传空时会清空原值）与 `single: true` 分别发送（逐封保留）均支持。双通道表现：系统通道下有显示名时格式化为 `"显示名" <邮箱>`、无显示名时传纯邮箱、留空不传；自有 SMTP 通道下带显式显示名时保留该显示名，仅传邮箱或 `<邮箱>` 时继承本封邮件的发件显示名（`senderName` 或账号默认名），同时 `From` 与已读回执头仍保持原发件人。
- **附件（实测）**：本地附件需先经 `upload --kind att <文件>` 拿到 `url/name/size` 再填入 `attachments`（`attIds` 是附件库引用，两者不可混用）；收件端可正常收到附件。
- **系统通道特性**：系统通道从公共轮换域名发出；实测样本中系统通道直发 Gmail 的邮件均进了垃圾箱（样本有限），正式给客户发送建议绑定自有邮箱或域名。`readReceipt`（已读回执）与 `priority`（优先级，`"1"|"2"|"3"`）在系统通道下不生效——网页端拼装请求时即剔除（源码口径），API 直发时传入也不保证产生效果；源码显示网页端仅在非系统通道才拼入这两个字段，自有通道下是否真生效未实测。
7. 定时提交成功只表示安排任务，不表示邮件已经送达。取消定时操作仅凭成功信封无法保证拦住已开始发送的邮件，实际结果需通过重新查询列表核对。

回复/转发需使用原邮件真实 ID 和 `replyId/forwardId`，`To/CC` 按回复语义确定，不能将所有原地址盲目加入。保存草稿的接口为 `/mails/mail-save`，与发送分离；新建有 ID，更新可能无 data。

**定时邮件的建立路径**：定时邮件只经 `/mails/sendmail-add` 的定时形态（`sendAtOnce: false` ＋ `timeStart`）建立，该形态整链实测正常（到点发出、改期、取消均可用）。`/mails/mail-save` 保存的草稿即使带 `timeStart`，其状态也不会被置为定时态，到点不发出，`change-timer` 对其改期回「设置定时时间失败」（平台已知缺陷，修复前长期有效，见 `api-params.md` 第十九章）。已用 `mail-save` 建成带 `timeStart` 的草稿时，该草稿不会到点发出，需提醒用户；补救方式为删除该草稿后改用 `sendmail-add` 定时形态重新提交。

### 邮件移动与删除

`mail-move` 只更新 boxName，不改 maid 或 parent，因此只移动到同一账号、同层的现有目录；回收站使用删除接口。删除普通目录邮件与彻底删除回收站邮件是不同动作。移动和取消定时存在恒成功信封，结果需通过列表读回核对，且不适用调用 `mail-open`（以免额外改变已读状态）。

### 群发和智能跟进

群发任务的前置查询包括目标人群、发信通道、模板、发送时段和额度，任务参数需先准备供核对。`/tasks/mass/add` 携带 `sendAtOnce/timeStart`，属于提交发送任务接口，不能当作纯草稿接口；用户仅要求“准备群发、先不要发”时，对应方式是保存本机方案或邮件模板，不提交这个接口。**建即跑安全护栏**：`/tasks/mass/add` 实测以 `sendAtOnce: false` 搭配 `timeStart: 0` 提交时，服务端会把 `timeStart` 改写为当前时间并将任务直接置为 `running` 立即发送（样本 1/1 已发）；随包客户端校验定时须传未来 `(now + 1s, now + 90d]` 正整数毫秒 `timeStart`（实测传入未来 +48h 返回 `{"success":true}` 并建立 `status:"schedule"` 任务，随后可通过 `/tasks/mass-info` `{"gtid":"..."}` 读回 67 键完整任务文档；清理注意：`/tasks/mass/delete` 仅移入回收站 `seat:"recycle"`，彻底删除用 `/tasks/mass/drop`）。请求体为 `SUBMIT_KEYS` 26 键：`name`, `mode`, `match`, `exclude`, `contentsIds`, `attIds`, `filters`, `logic`, `keyword`, `selectOption`, `selectSort`, `selectKeys`, `selectTotal`, `skipNum`, `limitNum`, `channel`, `senders`, `track`, `timeSleep`, `fromName`, `replyTo`, `proxy`, `attNormal`, `sendAtOnce`, `timeStart`, `aiGuard`（实测 `match`/`exclude` 须为数组、群发昵称键名为 `fromName`、`limitNum: 0` 表示不限量而非零封）。已有任务启动和跟进计划启用也属于发送授权。重发已有任务所需的输入来自 `/tasks/mass-info`，而不是统计用的 `/marketing/task-details`。往计划加入指定联系人使用 `/contacts/contacts/sequence-add`（`BaseParams` 9 键 + **`seqIds` 数组**，实测传单数 `seqId` 回 422 `"seqIds" is required`），按视图/标签整批加入使用 `/sequences/contact-add`（`{"seqId":"...","views":[],"tags":[]}`，返回的 `total` 恒为 `0`、仅 `add` 为实加条数）；给正在运行的计划加人也可能触发发送，计划的启用状态属于加入前的必查核对项。**退订/回复按联系人停发使用 `POST /sequences/contacts-status-change`**：`{"seqId":"...","current":1,"pageSize":10,"selectKeys":["<cid>"],"selectOption":"current","selectTotal":1,"filter":{},"sort":{"create_time":-1},"status":"delete"|"finished"|"paused"|"active"}`（实测 **必须传 `current` 与 `pageSize`**，缺 `current` 回 422 `"current" is required`；`delete` 仅移出本计划，不删联系人档案）。创建计划 `/sequences/sequence-create` 的 `channel` 必须为字符串 `"system"|"self"`、`POST /tasks/mass-count` 的 `mode` 必须为字符串 `"view"|"filter"`（传整数均回 422）。跟进计划建步 `POST /sequences/step-create` 请求体为 `{"seqId":"...","type":"auto_email","template_ids":["..."],"senders":["<发件人_id>"],"step":1,"wait_mode":"minute"|"hour"|"day","wait_time":0}`（实测回 `{id}`，**`template_ids` 必填**，缺回 422）——其中 **`senders` 须传 `/mailbox/sender-list` 返回行的 `_id`**（实测传 `name` 会报错「发送者错误」）。`/marketing/task-logs` 传 `{current, pageSize, keyword?, sort:{create_time:-1}, filter:{gtid, status}}`（实测 `gtid` 与 `status` 在 `filter` 内、顶层 `keyword` 不入 `filter`）；`/mailbox/templates-list` 内容页支持 `{current, pageSize, filter, sort, keyword?, foid?, owner}`（`owner` 支持 `"everyone"|"mine"|"team"`），营销侧拉全量时使用 `pageSize:100, filter:{}, sort:{_id:1}, owner:"everyone"`。本包群发过程的约束包括：群发只走接口，禁止引导用户使用网页端群发向导（向导在窄窗口（≤1100px）下「保存」按钮不显示，已报平台，用户照着点会卡住）。群发的收件人同样受禁发规则约束：中国地区邮箱（QQ、163、126、新浪等）发不出去，建任务前需先剔除或单独分组，拒收原因与白名单申请路径是建任务结果说明的组成部分。

**跟进计划子列表及待核列表接口请求体对照**（调用前核对参数，避免拿服务端错误当探针）：
- `/sequences/contact-list`（实测）：`{"seqId":"...","current":1,"pageSize":10,"filter":{},"sort":{"create_time":-1}}`（实测 **`filter:{}` 合计返回 `active + not_sent + paused + finished` 全部未移出成员**；按状态筛时 **`filter.status` 必须传数组**如 `["active"]` / `["not_sent"]`）。
- `/sequences/activity-list`（实测）：`{"seqId":"...","current":1,"pageSize":10,"filter":{},"sort":{"createAt":-1}}`（注意排序键是 `createAt`，与另两口 `create_time` 不同）
- `/sequences/email-list`（实测）：`{"seqId":"...","current":1,"pageSize":10,"filter":{},"sort":{"create_time":-1}}`
- `/refine/task-list`（实测 `{current:1, pageSize:10}` 成功，可传 `filter/sort`）与 `/expenses/orders/show`（`PageQuery`，`filter/sort` 可选）：推荐统一带齐 `{"current":1,"pageSize":10,"filter":{},"sort":{}}`（专属筛选/排序字段待核）。
- `/record/task-list`（`ListQuery` 普查 `{}` 成功，契约限制 `pageSize <= 100`）：推荐按 `ListQuery` 带 `{"current":1,"pageSize":10,"keyword":"","filters":[],"logic":"and","sort":{},"viewId":"all","filter":{}}`。

## 上传、导入、导出和任务

上传脚本采用与 Web 一致的三步：获取 STS → HTTPS 直传 OSS → 登记文件。`img` 用正文图片，`att` 用附件，`store` 用导入；单文件小于 10MB。三步中任一步失败，流程停在失败状态，后续发信不发生。

导入流程依次为：上传文件、调用预览、确认工作表、从 1 开始的表头行、列到字段映射和新增/更新策略，最后提交并查询进度。联系人和公司使用不同的导入路径和匹配字段，具体请求体依据 `crm-import.ts` 构造。

导出提交后的状态查询接口为 `/contacts/export-status`：1 完成，2 额度不足，3 无数据，9 失败，达到这四种状态均停止轮询。只有状态为完成且存在有效下载地址时，才具备可交付的下载结果。

通用后台任务查询接口 `/operation/backend-task-status` 需要原始 `type` 和 `id`，`backendId` 不足以猜出 type。名单接口只返回当前运行任务；列表中消失不是成功证据。`type` 取自对应领域的创建流程，任务 ID 需妥善保留，轮询频率最多每 30 秒一次；状态达到 finished/aborted/paused/poor 时即终止当前等待并说明对应状态。

单次等待 30–60 秒后仍未完成时，当前状态为处理中，结果说明中据此向用户报告。继续跟进当前任务可通过后续查询同一任务实现。本包结果跟进过程的约束包括：禁止为等待结果创建新的任务或自动化计划。

### 跨库筛选算子、AI 推演与评分分流

| 通道与端点 | 国家字段 | 算子体系与核心约束 | 动态字段/其他关键口 |
| --- | --- | --- | --- |
| AI 企业库 `POST /refine/company-list` | `country_code`（ISO 二字码；未知 `"unkown"` 属样本/契约口径） | 随包客户端校验 `pageSize` 1–10、`current` 1–10000；返回行主键为 `id`（非 `_id`）。**`filters` 元素键名必须为 `"property"`（禁用 `"field"`，客户端已硬拦，误传 `"field"` 会被服务端静默忽略导致 CN 排除失效）**；排除 CN/TW/HK/MO 标准示例：`{"keyword":"...","current":1,"pageSize":10,"logic":"and","filters":[{"property":"country_code","operator":"exclude","values":["CN","TW","HK","MO"],"valueType":"select"}],"sort":{},"filter":{"matchScore":[50,100]}}`（无关键词时 `filter:{}`，带与不带 `valueType` 实测均生效）。前端契约 `OPERATORS`：`select`（`include`/`exclude`/`all`/`eq`/`notNull`/`null`，带值多用 `values`，`email_size` 仅 `include`/`exclude`）；`text`（`include`/`exclude`/`beginWith`/`beginNotWith`/`endWith`/`endNotWith`/`regexp` 用 `values`；`eq`/`neq` 用 `value`；`notNull`/`null` 无值）；`digit`/`money`/`percent`（`eq`/`neq`/`gte`/`lte`/`gt`/`lt` 用 `value`、`notNull`/`null` 无值，无 `before`/`after`）；`date`/`dateTime`（`lt`/`gt`/`before`/`after`/`eq`/`neq` 用 `value`〔`before`/`after` 传天数〕、`notNull`/`null` 无值，无 `gte`/`lte`）；`boolean` 仅 `notNull`/`null`。 | `POST /views/view-fields` 传 `{"type":"companyDbSearch"}` 查动态字典；结果缺域名时补调 `/domain/base-info`（新域名耗 `+1` 查看额度、同域名复查 `+0`）；单公司邮箱清单走 `/clues/domain-email-list`（`{domain, current, pageSize, filter:{}, sort:{}}`） |
| 领英库 `POST /search/linkedin-company-v2-list` | `company_code`（ISO 二字码） | 契约 `ES_OPERATORS`：`text`/`textarea` 仅 `include`/`all`/`exclude`/`notNull`/`null`，`select` 仅 `include`/`exclude`/`notNull`/`null`，`digit` 仅 `range`/`notNull`/`null`，`boolean` 仅 `notNull`/`null`；**带值算子全部使用 `values` 数组**，无 `eq`/`neq`/`gte`/`lte` 等 Mongo 算子（本次样本对 `company_code` 传 `eq` 响应与无筛选基线一致）。 | 领英批量 AI 评分走 `/search/linkedin-company-rating`（需传产品档案 `_id`，实测返回双层嵌套 `{success:true, data:{success:true, data:{taskId}}}`，无域名可评时先扣 `costCount=-1` 并在完成时 `returnCount=1` 退回，轮询走 `/clues/rating-task-info`） |
| 谷歌地图 `POST /search/map-data-list`、`POST /search/map-data-search` | 独立地图字段 | 两口共用地图字段字典并复用通用 Mongo `OPERATORS`（不套用领英 `ES_OPERATORS`）；`map-data-search` 由 `batchBody` 组包发送 8 键 `{"viewId":"all","selectOption":"current","selectKeys":[...],"selectTotal":n,"selectSort":{},"filters":[],"keyword":"","logic":"and"}`（无 `selectAll` 或独立 `sort`，后端按域名建任务、契约注记上限 10,000 条）。 | — |

- **产品档案与 AI 推演双写骨架（严禁混用两套 ID）**：
  - 平台产品档案（**AI 评分三路 + 单域名评分必须用本档案 `id`**）：`POST /profile/product-list` 传分页体 `{"current":1,"pageSize":10,"keyword":"","sort":{"create_time":-1}}`；`POST /profile/product-add` / `POST /profile/product-save` 固定传 5 键 `{"product_name":"...","main_business":"...","core_value_proposition":"...","excluded_customer_types":"...","other_message":"..."}`（均经 `trim()`、未填可选键传空串 `""`，保存既有档案时附带 `id`；`product-add` 实测返回 `{id}`）。
  - AI 推演方案（**客群推演生成与读取专用推演 `product_id`**）：`POST /profile/inference-product-list`（`{}`，返回扁平数组）、`POST /profile/inference-product-add`（`{"product_name":"..."}`，返回 `{_id, product_id, product_name}`）、`POST /profile/inference-product-details`（`{"product_id":"..."}`）、**`POST /profile/inference-product-save` 服务端强制要求 `product_zh`、`product_en` 与 `product_desc_zh` 非空**（缺即回 422 `"product_zh"`/`"product_en"` is required，先调 `inference-product-details` 取回后连同 `product_exclusions` 一起提交 `{"product_id","product_zh","product_en","product_desc_zh","product_exclusions"}`）、`POST /profile/inference-segment-generate`（`{"product_id":"..."}`，实测返回 `{input_context, segments, thought_process}`）、`POST /profile/inference-segment-list`（`{"product_id":"..."}`，传档案 `id` 会返回空数组 `[]`；返回客群项的 `query_en` 为写回检索框字段）。**单推演产品下生成的客群不可单独删除（契约 `SEGMENT_LIMIT = 100`，无 `segment-delete` 接口）**：测试或临时探查请先用 `/profile/inference-product-add` 新建隔离推演产品，测完调 `/profile/inference-product-delete`（`{"product_id":"..."}`）整包清理，避免污染正式/共用推演产品的客群列表。
- **AI 评分任务分流与扣点退还实证**：`/clues/rating-task-list` / `rating-task-info` / `rating-task-start` / `rating-task-stop` / `rating-task-delete` / `rating-task-rename` / `rating-task-abort` 仅用于管理（实测 `/clues/rating-task-stop` 传 `{"taskId":"..."}` 返回 `{"success":true}` 并把任务状态切为 `"paused"`；`paused` 任务直接调 `rating-task-delete` 返回 `deletedCount: 0`，需先调 `/clues/rating-task-abort` 再 `rating-task-delete` 才可删除）；建评分四路按来源分流（**必须使用产品档案 `id`**，错传推演 `product_id` 会报「产品画像不存在」）：单家公司域名直评走 `POST /clues/domain-rating-create`（传 `{domain, productId}`，注意驼峰 `productId`），批量评分与重评走 `POST /refine/company-rating`（企业库）、`POST /search/linkedin-company-rating`（领英）或 `POST /clues/rating-result-rating-again`（结果页重评）；结果与入库走 `/clues/rating-result-list`（**必传 `taskId`**，`filter.scoreLevels` 可选、用于按分档过滤，缺 `taskId` 回 422〔提示可能为中文 `"taskId" 是必须的` 或英文 `"taskId" is required`，按 HTTP 422 与字段名判定〕）、`/clues/rating-result-save-contacts`（`selectKeys` 传公司域名串）、`/clues/rating-result-save-black`；`/clues/rating-result-rating-again` 的 `selectKeys` 同样传公司域名串。实测 `/refine/company-rating` 提交时先按选中总数扣 `costCount`，任务完成时对被排除企业通过 **`returnCount` 退还点数**（如 `selectTotal=2, exclude_count=2, costCount=-2, returnCount=2` 时净扣 0 点）。

### 主键/字段名对照、标签、黑名单与验证配方

- **高频主键与字段名对照表**：

| 业务接口 | 契约/实测参数与返回值要点 | 防混用与待核口径 |
| --- | --- | --- |
| `POST /contacts/company/add` | 客户端校验 `orgName` 必填；若 `countryCode` 命中国家表则同步写入 `countryCode` 与 `company_country`，其余创建字段可由 `/fields/field-index-list`（`{belongTo:"company", saveType:"create"}`）获取；实测返回含 `_id` 的完整公司对象 | 与列表别名 `name`/`country_code` 区分；同名或同域名去重策略待核 |
| `POST /contacts/company/save` | 主键键名 `id`（取公司 `_id`）叠加待更新字段 | 与 `_id` 键名区分；可更新字段及自定义字段写入口径待核 |
| `POST /contacts/companies/save` | `BaseParams` 九键（例：`{"selectAll":false,"selectOption":"current","selectKeys":["<_id>"],"selectTotal":1,"selectSort":{},"filters":[],"keyword":"","logic":"and","sort":{},"changeField":"short_description","changeType":"renew","changeValue":"..."}`）；`changeType` 为 `"renew"\|"renull"` | 实测同步返回 `{matchedCount, modifiedCount}`；公司系统字段注册表（`/fields/company-fields` `belongTo:"company", saveType:"read"`）不含系统 `remark` 字段；`renull` 时是否忽略 `changeValue` 待核（不因用户要求记备注而擅自调 `/fields/field/create` 改表结构；确需新增字段定义须先说明影响并获授权，自定义字段写入口径待核） |
| `POST /contacts/companies/show`、`POST /contacts/contacts/show` | 随包客户端固定注入 `viewId:"all"` 叠加 `ListQuery`（例：`{"current":1,"pageSize":10,"keyword":"","filters":[],"logic":"and","sort":{"create_time":-1,"_id":-1},"viewId":"all"}`） | 联系人精确反查示例采用 `pageSize:10` 及 `filters:[{"property":"email","operator":"eq","value":"...","valueType":"text"}]`；两口上下限边界待核 |
| `POST /contacts/contact/add` | 透传动态表单（如 `{email, first_name, c_id}`，`c_id` 为关联公司 `_id`）；单账号实测未返回 `cid` | 推荐通过 `/contacts/contacts/show`（`email eq`）或 `/contacts/people-search` 反查确认 `cid`（以回读为准） |
| `POST /contacts/contact/save` | 主键键名 `cid`（非 `_id`）叠加待更新字段 | 可更新字段白名单与只读字段边界待核，保存后均须回读核对（不可假定所有字段均可直接修改） |

- **标签四口骨架**：
  - 查列表：`POST /contacts/tags-list` → `{"type":"contacts"}`（`TagType` 取值：`"contacts" | "company" | "phone" | "extMap" | "clues" | "mail" | "extGoogleSearch"`）。
  - 新建标签：`POST /contacts/tags-add` → `{"type":"contacts","name":"...","color":"#1677ff","parent":"0","description":""}`（实测返回 `{id}`）。
  - 批量打/替换/删标签：`POST /contacts/contacts/tags`（`selectKeys` 为联系人 `cid`）与 `POST /contacts/companies/tags`（`selectKeys` 为公司 `_id`），按完整 `BaseParams` 九键（参考上表，必填 `selectOption`）叠加 `tagAction: "add" | "replace" | "del"` 与 `tagValues: [tagId...]`（实测返回 `{matchedCount, modifiedCount}`）。
- **黑名单骨架**：
  - 全局域名/邮箱黑名单：`POST /contacts/black/domains-list`（`{current:1, pageSize:10, filter:{}, sort:{create_time:-1}, keyword:""}`，返回含记录 `_id`；可按 `filter:{types:"search"|"send"}` 筛，**核对是否命中写入时必带 `"keyword": "<域名或完整邮箱>"` 精确反查**，避免列表超 100 行跨页漏看）、`POST /contacts/black/domains-count`（`{}` 返回 `{total, search, send}`）、**新增**必须走 `POST /contacts/black/domains-save`（`{"domains":["example.com"],"types":["send"],"comment":""}`，实测返回 `{saved:1}`）、**单条修改**走 `POST /contacts/black/domain-save`（`{"_id":"...","domain":"...","types":["send"],"comment":""}`；**缺 `_id` 虽回 `success:true` 但不建行，`v6.1.52` 客户端已硬拦缺失 `_id`**）、**批量改/删** `POST /contacts/black/domains-update` / `domains-delete`（`scopeBody` 6 键：`selectKeys`, `selectOption`, `selectTotal`, `filter`, `keyword`, `selectSort`；**`selectKeys` 必须传记录 `_id`，实测传域名字符串触发 HTTP 500**）。
  - 业务面拉黑：`POST /contacts/companies-black`、`POST /contacts/contacts-black`（`BaseParams` 去 `selectAll` 8 键 + `blackAction: "add" | "delete"`〔无 `"cancel"`〕、`blackTypes: ["search"|"send"]`〔移出按契约注记传 `[]`〕、`blackComment: ""`）；**邮件地址拉黑 `/mails/mails-address-black` 必须用 `MailScope`**（`{"ids":[...],"filter":{...},"owners":[],"selectOption":"current"|"all","blackAction":"add"|"delete","blackTypes":["send"],"blackComment":""}`；**`v6.1.53` 客户端已硬拦 `front`/`selectAll`/`selectTotal`、非法 `blackAction` 与空 `ids`**；仅对含真实 `From`/`Return-Path` 的 `INBOX` 收件有效（`OUTBOX` 自发信无发件字段不写行）；该接口写入 **`customerBlackDomain`（即 `/contacts/black/domains-list`，非 `mailBlacklist`）** 的为 `From`＋`Return-Path` 完整邮箱串，核对结果须用 `/contacts/black/domains-list` 传 `"keyword": "<发件完整邮箱>"` 检索，`blackAction:"delete"` 可同步删除）。
- **邮箱验证（异步）**：`POST /contacts/contacts/verify` 传 `{"selectAll":false,"selectOption":"current","selectKeys":[cid...],"selectSort":{},"selectTotal":n,"filters":[],"keyword":"","logic":"and","sort":{}}`，契约声明返回 `{backendId?}`（实测单账号样本回 `{backendId}`，缺 `backendId` 时不视为提交完成）；结果异步写回联系人 `verify_status`（契约六态字面值：`"valid"` / `"invalid"` / `"unkown"`〔少一个 `n`〕/ `"full"` / `"waiting"` / `""`）与 `verify_time`；`/tools/email-address-check` 不可替代联系人异步验证（该口仅证实会拒收格式错误邮箱，MX/SMTP 等校验深度待核）。

## 企业、账户和费用

成员/部门/角色/配额管理以当前权限为准，具体操作类型依据契约里的 `action` 确定，不能根据接口尾缀推断为只读。退出企业接口名为 `organize-exist`；个人工作区不是企业。

充值/订单/转账/提现/发票等仅在用户有明确指令时操作。生成支付链接或二维码不代表付款完成，支付结果以订单接口核对为准；第三方付款页由用户本人完成。权限、账单和后端额度以实时查询为准，旧缓存值不构成余额承诺。

- **AI 查看额度与自动扣点**：实时查额度走 `POST /benefits/refine-data`（`{}`；实测口径为**按当日去重后的独立查询页次 `+1`**——新词/新页 `/refine/company-list` 无论 `pageSize=10` 或 `3` 均计 `+1`、新域名 `/domain/base-info` 计 `+1`；**同条件同页重复请求、同域名重复查 `/domain/base-info`、`/domain/similar-list` 及 HTTP 422 参数错均为 `+0`**）；仅在用户明确同意开启或关闭月度超额查看自动扣点时调 `POST /benefits/refine-auto-charge`（`{"status": true | false}`）。
- **总余额、每月赠送权益与有效期区分（严禁混用）**：
  - **账号通用点数总余额**：看 `POST /account/current` 返回 `data.creditCount`（如 `748016`）；`data.vipTime` 仅是**会员到期时间**。
  - **OAuth 应用凭据有效期与工作空间**：看 `python3 "$LFX" status` 输出的 `expires_at` 与 `authorized_workspace`（不从 `/account/current.vipTime` 读取凭据到期）。
  - **每月赠送桶**（仅免费赠送部分，不是账号总余额）：走 `POST /expenses/give-status`（`{}`），其中 `creditCount` / `verifyCount` 为 `null`/`undefined` 表示本期未领、`0` 表示已领用完，均**不能等同于账号总余额为 0**；领取走 `POST /expenses/give-get`（`{"type": "creditCount" | "verifyCount"}`）；消费流水走 `POST /expenses/billing/show`（`{"current":1,"pageSize":20,"filter":{"source":"total"},"sort":{"create_time":-1}}`）。
