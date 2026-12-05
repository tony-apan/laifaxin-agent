# API 参数索引表

本表是来发信接口参数的真源索引。其他文档中的参数摘录与本表冲突时，以本表为准。表内每条参数均注明包内契约依据（路径指向随包 `references/contracts/` 契约快照；含实测结论的条目同时注明实测出处）。平台改版后照契约复核本表。

## 第一章 POST /refine/company-list（公司搜索）请求参数

### 静默失效

算子取值与静默丢弃行为以后端 `service/fields.ts`（`exFieldFilterToQuery`）为准：后端对 `filters` 中的 `operator` 按枚举分支匹配，不识别的算子直接 `return null`，该条条件被静默丢弃——不报错、不提示，返回结果反而变宽（契约转述出处：`references/contracts/packages/core/src/crm.ts` 契约注记，经 `references/contracts/apps/web/src/api/crm.ts` 导出）。`in` 不是合法算子，传入后该条条件被后端静默丢弃（仅契约转述依据，独立实测**待核**）。

按契约转述（`references/contracts/packages/core/src/crm.ts` 中 `valueArity`、`wireFilter` 注记），`select` 类字段的带值算子（`include`、`exclude`、`all`、`eq`）在后端（`service/fields.ts`）均读取 `values` 数组；实测确认 `country_code` 以 `eq` 搭配单值 `value` 提交时不报错且该条条件被静默丢弃，返回 `list` 与无筛选基线逐行全等（依据：发布线复测 retest 首轮）；其余 `select` 类字段及算子以单值 `value` 提交时的接口行为**待核**。

### 请求体结构

| 参数名 | 类型与取值 | 说明 | 契约依据 |
| --- | --- | --- | --- |
| `keyword` | `string` | 关键词；无关键词时传空字符串 `""` | `references/contracts/apps/web/src/api/refine.ts`（`CompanySearchQuery`、`searchCompanies`） |
| `current` | `number` | 页码，从 `1` 起（正整数；随包客户端 `scripts/laifaxin.py` 校验范围为 `1`–`10000`） | `references/contracts/apps/web/src/api/refine.ts`（文件头注记、`CompanySearchQuery`）；`scripts/laifaxin.py` |
| `pageSize` | `number` | 每页条数；契约按请求体透传 `pageSize`，发布线复测使用 `10`，服务端上限边界**待核**（随包客户端 `scripts/laifaxin.py` 本地校验范围为 `1`–`10` 正整数） | `references/contracts/apps/web/src/api/refine.ts`（`CompanySearchQuery`、`searchCompanies`）；发布线复测 retest 首轮；`scripts/laifaxin.py` |
| `logic` | `"and" \| "or"` | 多条筛选条件的组合逻辑；客户端组包（`refine.ts` `searchCompanies`）缺省填充 `"and"`，服务端省略该键时的行为**待核** | `references/contracts/apps/web/src/api/refine.ts`（`SearchLogic`、`searchCompanies` 客户端组包规则） |
| `filters` | `FilterCondition[]` | 筛选条件数组，元素结构见下节；客户端组包（`refine.ts` `searchCompanies`）缺省填充 `[]`，服务端省略该键时的行为**待核** | `references/contracts/apps/web/src/api/refine.ts`（`CompanySearchQuery`、`searchCompanies` 客户端组包规则）；`references/contracts/packages/core/src/crm.ts`（经 `references/contracts/apps/web/src/api/crm.ts` 导出） |
| `sort` | `object` | 排序对象，现行传 `{}` | `references/contracts/apps/web/src/api/refine.ts`（`searchCompanies`） |
| `filter` | `object` | 匹配度条件 `matchScore`；按客户端组包规则（`refine.ts` `searchCompanies`），有关键词时传 `{"matchScore": [下限, 上限]}`（`50`–`100` 整数区间，默认 `[50, 100]`），无关键词时传 `{}`（契约注记称空搜索带匹配度条件会筛过全库）；上述传递规则属客户端组包口径，服务端实测**待核** | `references/contracts/apps/web/src/api/refine.ts`（`MATCH_MIN`、`MATCH_MAX`、`DEFAULT_MATCH`、`searchCompanies` 客户端组包规则） |
| `refineTaskId` | `string`（条件键） | 仅当 `refineTaskId` 非空时随请求体发送；用于限定查看单个任务产出的企业，单键承载批量搜索任务 `_id` 或客户保存记录 `_id`（客户端组包规则，服务端实测**待核**） | `references/contracts/apps/web/src/api/refine.ts`（`CompanySearchQuery.refineTaskId`、`searchCompanies`） |
| `isCharge` | `boolean`（条件键） | 仅当 `isCharge` 为真值时随请求体发送 `true`；用于额度用尽后确认继续查看并按点扣费（客户端组包规则，服务端实测**待核**） | `references/contracts/apps/web/src/api/refine.ts`（`CompanySearchQuery.isCharge`、`searchCompanies`） |
| `autoCharge` | `boolean`（条件键） | 仅当 `autoCharge` 为真值时随请求体发送 `true`；用于开启本月超额自动扣点（客户端组包规则，服务端实测**待核**） | `references/contracts/apps/web/src/api/refine.ts`（`CompanySearchQuery.autoCharge`、`searchCompanies`） |

### FilterCondition 结构

单条筛选条件的字段集合为 `{ property, operator, values, value, valueType }`：多值算子使用 `values` 数组，单值算子使用 `value`，无值算子（`notNull`、`null`）不携带有效筛选值（契约依据：`references/contracts/packages/core/src/crm.ts` 中 `FilterCondition`、`MULTI_VALUE_OPERATORS`、`VALUELESS_OPERATORS`、`valueArity`、`wireFilter`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）。

| 键名 | 类型 | 说明 | 契约依据 |
| --- | --- | --- | --- |
| `property` | `string` | 筛选属性名，对应字段字典中的 `dataIndex` | `references/contracts/packages/core/src/crm.ts`（`FieldItem`、`FilterCondition`，经 `references/contracts/apps/web/src/api/crm.ts` 导出） |
| `operator` | `string` | 筛选算子名，按字段所属类取值见下节算子表 | `references/contracts/packages/core/src/crm.ts`（`OPERATORS`、`operatorsFor`，经 `references/contracts/apps/web/src/api/crm.ts` 导出） |
| `values` | `string[]` | 多值算子（以及 `select` 类全部带值算子）使用的取值数组 | `references/contracts/packages/core/src/crm.ts`（`FilterCondition`、`valueArity`，经 `references/contracts/apps/web/src/api/crm.ts` 导出） |
| `value` | `string \| number` | 单值算子使用的取值；数字类字段传数值类型 | `references/contracts/packages/core/src/crm.ts`（`FilterCondition`、`wireFilter` 内 `wireValue`，经 `references/contracts/apps/web/src/api/crm.ts` 导出） |
| `valueType` | `string` | 字段值类型（如 `select`、`text`、`digit`），取自字段字典 | `references/contracts/packages/core/src/crm.ts`（`ValueType`、`wireFilter`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/fields.ts`（经 `references/contracts/apps/web/src/api/fields.ts` 导出） |

### 算子表（按字段类）

| 字段类 | 合法算子 | 取值键与形态 | 契约依据 |
| --- | --- | --- | --- |
| `select` 类 | `include` / `exclude` / `all` / `eq` / `notNull` / `null` | `include` / `exclude` / `all` / `eq` 使用 `values` 数组（`eq` 搭配 `values` 数组是否生效**待核**）；`notNull` / `null` 无值 | 算子集合出自契约 `references/contracts/packages/core/src/crm.ts`（`OPERATORS.select`、`valueArity`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）、`references/contracts/packages/core/src/fields.ts`（`VALUE_TYPES`，经 `references/contracts/apps/web/src/api/fields.ts` 导出）；仅 `include` 搭配 `values` 于 `country_code` 经发布线复测确认生效，`eq` 搭配 `values` 及 `exclude` / `all` / `notNull` / `null` 的服务端行为**待核** |
| `text` 类 | `include` / `exclude` / `eq` / `neq` / `beginWith` / `beginNotWith` / `endWith` / `endNotWith` / `regexp` / `notNull` / `null` | `include` / `exclude` / `beginWith` / `beginNotWith` / `endWith` / `endNotWith` / `regexp` 使用 `values` 数组；`eq` / `neq` 使用 `value`；`notNull` / `null` 无值 | 算子集合出自契约 `references/contracts/packages/core/src/crm.ts`（`OPERATORS.text`、`MULTI_VALUE_OPERATORS`、`valueArity`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）、`references/contracts/packages/core/src/fields.ts`（`VALUE_TYPES`，经 `references/contracts/apps/web/src/api/fields.ts` 导出）；服务端行为**待核** |
| 数字类 | `eq` / `neq` / `gte` / `lte` / `gt` / `lt` / `notNull` / `null` | `eq` / `neq` / `gte` / `lte` / `gt` / `lt` 使用数值型 `value`；`notNull` / `null` 无值 | `references/contracts/packages/core/src/crm.ts`（`NUMBER_OPERATORS`、`OPERATORS.digit`/`money`/`percent`、`VALUELESS_OPERATORS`、`wireFilter` 内 `wireValue`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/fields.ts`（`VALUE_TYPES`，经 `references/contracts/apps/web/src/api/fields.ts` 导出）；接口实测**待核** |
| 日期类（`date` / `dateTime`） | `lt` / `gt` / `before` / `after` / `eq` / `neq` / `notNull` / `null` | `before` / `after` 使用数值型 `value`（收天数，非日期）；`lt` / `gt` / `eq` / `neq` 使用数值型 `value`（毫秒时间戳）；`notNull` / `null` 无值 | `references/contracts/packages/core/src/crm.ts`（`DATE_OPERATORS`、`OPERATORS.date`/`dateTime`、`VALUELESS_OPERATORS`、`valueInput`、`wireFilter` 内 `wireValue`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/fields.ts`（`VALUE_TYPES`，经 `references/contracts/apps/web/src/api/fields.ts` 导出）；接口实测**待核** |

反直觉算子名对照（契约依据：`references/contracts/packages/core/src/crm.ts` 契约注记）：

| 语义 | 合法算子名 | 常见误写（非合法算子） |
| --- | --- | --- |
| 不包含 | `exclude` | `notInclude` |
| 为空 | `null` | `isNull` |
| 开头是 | `beginWith` | `startWith` |
| 正则 | `regexp` | `regex` |
| 不等于 | `neq` | `notEq` |

### 可筛字段清单

下表收录见于返回行与包内字段契约的 `POST /refine/company-list` 筛选 `property` 与所属类（`country_code` 已经发布线复测确认筛选生效；`email_size` 见于返回行与字段契约，以其作筛选条件的实际效果**待核**）：

| `property` | 所属类 | 说明 | 依据文件 / 实测出处 |
| --- | --- | --- | --- |
| `country_code` | `select` | 国家/地区代码，采用 ISO alpha-2 二字码（如 `"DE"`）；空或 `"unkown"` 表示未知（拼写少一个 `n`） | `references/contracts/apps/web/src/api/refine.ts`（`CompanyRow.country_code`）；`references/contracts/apps/web/src/data/sentinels.ts`；`references/contracts/apps/web/src/data/countries.ts`；发布线复测 retest 首轮 |
| `email_size` | `select`（特例） | 邮箱数量预设区间多选；在 `companyDbSearch` 下仅支持 `include` / `exclude`，不适用通用 `select` 算子集；发布线复测返回行中观察到 `"0"`、`"1-10"`、`"11-50"` 三个样本值，完整区间枚举**待核**，`POST /views/view-fields` 动态字段接口是否返回该枚举**未确认**，以该字段作筛选条件的实际效果**待核** | `references/contracts/packages/core/src/crm.ts`（`operatorsFor` 中 `type === 'companyDbSearch' && property === 'email_size'`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；发布线复测 retest 首轮（返回行样本 `"0"`、`"1-10"`、`"11-50"`）；完整区间枚举与筛选实测**待核** |
| 其余可筛字段（完整清单，**待核**） | **待核**（运行时由 `valueType` 决定） | 可筛字段完整清单由 `POST /views/view-fields`（请求体 `{"type": "companyDbSearch"}`）动态返回 `FieldItem[]`，包内契约未静态枚举 | `references/contracts/apps/web/src/api/refine.ts`（`VIEW_TYPE_COMPANY`）；`references/contracts/packages/api-client/src/crm.ts`（`listFilterFields`）；`references/contracts/packages/core/src/crm.ts`（`FieldItem`）；动态返回清单**待核** |

字段字典来源事实：

- 包内契约未静态枚举 `POST /refine/company-list` 的全部可筛字段及选项值域。运行时完整可筛字段清单由 `POST /views/view-fields`（请求体 `{"type": "companyDbSearch"}`）返回 `FieldItem[]`，其中 `dataIndex` 对应筛选条件的 `property` 名，`valueType` 对应所属字段类，`options` / `items` 对应候选值域（依据：`references/contracts/apps/web/src/api/refine.ts` 中 `VIEW_TYPE_COMPANY`；`references/contracts/packages/api-client/src/crm.ts` 中 `listFilterFields`；`references/contracts/packages/core/src/crm.ts` 中 `FieldItem`）。
- 列字段接口 `POST /fields/field-list`（`belongTo: "dbSearchCompany"`）与筛选字段接口 `POST /views/view-fields` 系独立接口（接口定义见契约），两接口实际返回字段与值域是否相同未经并列实测、**待核**；`references/contracts/apps/web/src/api/fields.ts` 与 `references/contracts/packages/api-client/src/fields.ts` 对应客户管理（`contact` / `company`）的字段设置接口，不包含企业库筛选字段静态列表（依据：`references/contracts/packages/api-client/src/crm.ts`；`references/contracts/packages/core/src/crm.ts`；`references/contracts/packages/api-client/src/fields.ts`；`references/contracts/packages/core/src/fields.ts`）。
- `CompanyRow`（`references/contracts/apps/web/src/api/refine.ts`）为响应行结构，其键名不等同于筛选 `property` 名（例如响应行邮箱数量字段名为 `emailsCount`，而筛选属性名为 `email_size`）；未经字段字典或实测核实的其余响应行键名未列入本表。

### 返回总数（`total` 与 `relation`）

无筛选基线实测返回 `total=10000`、`relation="gte"`，即接口自报该 `total` 值为下限读法（依据：发布线复测 retest 首轮；`references/contracts/apps/web/src/api/refine.ts` 中 `CompanySearchData` 另含 `all` 表示全库企业总数）。`total` 不作筛选生效判据，筛选是否生效的判据为返回行字段抽样（依据：发布线复测 retest 首轮）。

### 正反例（依据：发布线复测 retest 首轮）

- **基线（无筛选混排）**：

```json
{"filters": []}
```

无筛选条件时，返回结果中各行 `country_code` 呈多国混排，实测返回 `total=10000`、`relation="gte"`（依据：发布线复测 retest 首轮）。

- **正例（筛选生效）**：

```json
{"property": "country_code", "operator": "include", "values": ["DE"], "valueType": "select"}
```

返回行（首 10 行抽样）的 `country_code` 全为 `DE`，条件生效（依据：发布线复测 retest 首轮）。排除条件在契约中对应 `operator` 取值 `"exclude"`（仅契约与单线记录，未纳入发布线复测 retest 首轮，实测**待核**）。

- **反例（静默丢弃）**：

```json
{"property": "country_code", "operator": "eq", "value": "DE", "valueType": "select"}
```

对 `country_code` 以 `eq` 搭配单值 `value` 提交，该条条件被后端（`service/fields.ts`）静默丢弃，返回 `list` 与无筛选基线逐行全等（依据：发布线复测 retest 首轮；与 `references/contracts/packages/core/src/crm.ts` 中 `select` 类带值算子读取 `values` 数组的契约转述一致；其余 `select` 类字段及算子以 `value` 提交的行为**待核**）。

## 第二章 POST /refine/company-list-by-name（公司名/域名输入联想）请求参数

### 请求体结构

| 参数名 | 类型与取值 | 说明 | 契约依据 |
| --- | --- | --- | --- |
| `name` | `string` | 公司名称或域名关键词；客户端在 `usePreviewCompanies` 中先做 `trim()`，并按 `3`–`512` 字符长度门限控制是否发起请求（契约注记称「少于 3 字符不发 —— 后端也拦」）；实测确认 `name="ab"` 返回 `422`（提示长度至少 `3`）、缺 `name` 返回 `422`（提示 `name is required`）（依据：发布线实测记录）；其余边界（空串 `""`、`> 512` 字符及未去首尾空格输入）的服务端实际拦截与返回行为**待核**（以上单例实测不扩写为全称验证） | `references/contracts/apps/web/src/api/prospect.ts`（`KEYWORD_MIN`、`KEYWORD_MAX`、`ProspectMode`、`previewCompanies`）；`references/contracts/apps/web/src/api/hooks.ts`（`usePreviewCompanies`）；发布线实测记录 |

### 筛选与查询参数说明

契约中 `POST /refine/company-list-by-name` 仅定义单键 `{ name }`，不含 `filters`、`logic`、`current`、`pageSize`、`sort` 等筛选或分页参数，无算子体系（契约依据：`references/contracts/apps/web/src/api/prospect.ts` 中 `previewCompanies`）。服务端是否接受契约未声明的附加参数**待核**。

返回体口径（契约依据：`references/contracts/apps/web/src/api/prospect.ts` 中 `PreviewCompany`、`PreviewResult`、`previewCompanies`；实测依据：发布线实测记录）：接口无分页信封，服务端原始返回 `data` 在契约中声明为 `{ list?: PreviewCompany[], domain?: string } | undefined`（两键均为可选），客户端 `previewCompanies` 对缺省键补默认值收敛为 `PreviewResult`（`{ list: data?.list ?? [], domain: data?.domain ?? '' }`）。其中 `domain` 按契约注记为后端从关键词解析出的域名（非空表示输入被解析为域名），`list` 行在契约 `PreviewCompany` 中混用下划线键 `company_name`、`country_code`、`summary_zh` 与驼峰键 `emailCount`。实测确认 `name="siemens.com"` 时 `domain` 解析为 `"siemens.com"` 且 `list` 为空；`name="siemens"` 时返回行键含 `id` 与 `_score`（其中 `_score` 为实测观察键，契约 `PreviewCompany` 类型未声明）。以上仅限本次单例观察，不扩写为全称验证；返回条数上限与一般性域名解析规则**待核**。

### 正反例（部分实测，其余待核）

- **正例（公司名或域名输入）**：

```json
{"name": "siemens"}
```

```json
{"name": "siemens.com"}
```

长度处于客户端 `KEYWORD_MIN`（`3`）至 `KEYWORD_MAX`（`512`）区间内，符合 `previewCompanies` 组包结构。实测确认：`{"name": "siemens"}` 返回结果行键含 `id` 与 `_score`（`_score` 为实测观察键、`PreviewCompany` 类型未声明）；`{"name": "siemens.com"}` 返回 `domain` 解析为 `"siemens.com"` 且 `list` 为空（依据：发布线实测记录；契约依据：`references/contracts/apps/web/src/api/prospect.ts` 中 `KEYWORD_MIN`、`KEYWORD_MAX`、`previewCompanies`；`references/contracts/apps/web/src/api/hooks.ts` 中 `usePreviewCompanies`）。以上仅对应本次单例输入，返回条数上限与通用域名解析规则**待核**。

- **反例（长度不足或缺失 `name` 键）**：

```json
{"name": "ab"}
```

```json
{"keyword": "siemens"}
```

实测确认：`{"name": "ab"}` 服务端返回 `422`（提示长度至少 `3`）；缺失 `name` 键（如误传 `{"keyword": "siemens"}`）服务端返回 `422`（提示 `name is required`）（依据：发布线实测记录；客户端 `usePreviewCompanies` 在去首尾空格后少于 `3` 字符时不发起请求，契约依据：`references/contracts/apps/web/src/api/prospect.ts` 中 `previewCompanies`；`references/contracts/apps/web/src/api/hooks.ts` 中 `usePreviewCompanies`）。其余边界（空串 `""`、超过 `512` 字符及未去首尾空格输入）的服务端实际处理**待核**（单例实测不扩写为全称验证）。

### 证据状态

- **实测已核**：`name="ab"` 返回 `422`（长度至少 `3`）；缺 `name` 返回 `422`（`name is required`）；`name="siemens.com"` 时 `domain` 解析为 `"siemens.com"` 且 `list` 为空；`name="siemens"` 返回行键含 `id` 与 `_score`（`_score` 为实测观察键、`PreviewCompany` 类型未声明）（出处：发布线实测记录；仅限本次单例实测，不扩写为全称验证）。
- **契约有据**：请求路径 `POST /refine/company-list-by-name`、唯一请求键 `name`、客户端长度常量 `KEYWORD_MIN = 3` / `KEYWORD_MAX = 512` 与 `trim()` 门限、服务端原始返回 `{ list?: PreviewCompany[], domain?: string } | undefined` 与客户端 `PreviewResult` 补默认值收敛逻辑、`PreviewCompany` 声明字段（出处：`references/contracts/apps/web/src/api/prospect.ts` 中 `ProspectMode`、`KEYWORD_MIN`、`KEYWORD_MAX`、`PreviewCompany`、`PreviewResult`、`previewCompanies`；`references/contracts/apps/web/src/api/hooks.ts` 中 `usePreviewCompanies`）。
- **实测待核**：空串、超过 `512` 字符及未去首尾空格输入的服务端处理；返回条数上限与一般性域名解析规则；是否存在未写入契约的可选参数。

## 第三章 POST /domain/similar-list（相似企业列表）请求参数

### 请求体结构

| 参数名 | 类型与取值 | 说明 | 契约依据 |
| --- | --- | --- | --- |
| `domain` | `string` | 目标企业域名；客户端在 `useSimilarCompanies` 中仅当 `domain` 非空时发起请求；实测确认带 `https://www.` 的 URL 形态（`https://www.siemens.com`）与裸域名（`siemens.com`）返回结果逐字节一致（依据：发布线实测记录）；大写域名、其他协议/路径形态或公司 `id`（对照 `getCompanyDetail` 明确注记接受域名或公司 `id`，本接口契约未作此注记）的服务端兼容行为**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`listSimilarCompanies`）；`references/contracts/apps/web/src/api/hooks.ts`（`useSimilarCompanies`）；发布线实测记录 |

### 筛选与查询参数说明

契约中 `POST /domain/similar-list` 仅定义单键 `{ domain }`，不含 `filters`、`logic`、`current`、`pageSize`、`sort` 等筛选或分页参数，无算子体系（契约依据：`references/contracts/apps/web/src/api/prospect.ts` 中 `listSimilarCompanies`）。服务端是否接受未在契约中声明的分页或扣费键**待核**。

返回体口径（契约依据：`references/contracts/apps/web/src/api/prospect.ts` 中 `SimilarCompany`、`CompanyDetail`、`listSimilarCompanies`；实测依据：发布线实测记录）：客户端对 `postEnvelope` 返回的 `data` 同时兼容两种形态——直接数组 `SimilarCompany[]` 或包装对象 `{ list?: SimilarCompany[] }`，元素结构在 `CompanyDetail` 基础上附加 `_score?: number`。实测确认裸域名输入返回 `data` 为 `{ list }` 对象形态（本次返回 `10` 行）；单次实测不证明服务端在全部场景下仅返回该对象形态，客户端双形态兼容口径仍以契约为准。条数上限、`_score` 区间及是否消耗额度**待核**。

### 正反例（部分实测，其余待核）

- **正例（裸域名与带 `https://www.` 的 URL 形态）**：

```json
{"domain": "siemens.com"}
```

```json
{"domain": "https://www.siemens.com"}
```

符合 `listSimilarCompanies` 组包结构。实测确认：`{"domain": "siemens.com"}` 返回 `data` 为 `{ list }` 对象形态（`10` 行）；`{"domain": "https://www.siemens.com"}` 与裸域名响应逐字节一致（依据：发布线实测记录；契约依据：`references/contracts/apps/web/src/api/prospect.ts` 中 `listSimilarCompanies`、`SimilarCompany`）。单次实测不证明服务端永远仅返回 `{ list }` 对象形态，返回条数上限与 `_score` 取值区间**待核**。

- **反例（空值或键名误用）**：

```json
{"domain": ""}
```

```json
{"name": "siemens.com"}
```

`domain` 为空串时 `useSimilarCompanies` 客户端不发请求，直调服务端行为**待核**；传入大写域名、其他 URL 形态或公司 `id` 是否被服务端归一化或拒识**待核**；误用 `name` 等非契约键或缺失 `domain` 时服务端行为**待核**（契约依据：`references/contracts/apps/web/src/api/prospect.ts` 中 `listSimilarCompanies`；`references/contracts/apps/web/src/api/hooks.ts` 中 `useSimilarCompanies`）。

### 证据状态

- **实测已核**：裸域名 `siemens.com` 返回 `data` 为 `{ list }` 对象形态（`10` 行）；带 `https://www.` 的 URL 形态（`https://www.siemens.com`）与裸域名响应逐字节一致（出处：发布线实测记录；单次实测不证明服务端永远只返回该对象形态）。
- **契约有据**：请求路径 `POST /domain/similar-list`、唯一请求键 `domain`、客户端非空门限、响应兼容形态（`SimilarCompany[]` 或 `{ list?: SimilarCompany[] }`）与元素类型 `SimilarCompany`（出处：`references/contracts/apps/web/src/api/prospect.ts` 中 `CompanyDetail`、`SimilarCompany`、`listSimilarCompanies`；`references/contracts/apps/web/src/api/hooks.ts` 中 `useSimilarCompanies`）。
- **实测待核**：返回条数上限与 `_score` 区间；`domain` 传入大写域名、其他 URL 形态或公司 `id` 时的归一化与兼容行为；空串、未知域名或缺失 `domain` 键时的响应；是否消耗额度或存在未声明可选键。

## 第四章 POST /contacts/company-search（跟进关联公司检索）请求参数

### 请求体结构

| 参数名 | 类型与取值 | 说明 | 契约依据 |
| --- | --- | --- | --- |
| `keyword` | `string` | 客户管理（CRM）内公司检索关键词；契约未对长度设下限，亦未做正则转义；实测确认无匹配词时返回空数组（`keyword` 过滤有效），缺失 `keyword` 键时不报错且返回与 `keyword="a"` 逐行一致（限本次缺键时的默认结果表现，不推论为服务端忽略未知键的一般规则；依据：发布线实测记录）；服务端匹配字段范围、大小写敏感性、空串及特殊字符处理**待核** | `references/contracts/packages/api-client/src/follow.ts`（`createFollowApi` 内 `searchCompanies`，经 `references/contracts/apps/web/src/api/follow.ts` 导出）；发布线实测记录 |

### 筛选与查询参数说明

契约中 `POST /contacts/company-search` 仅定义单键 `{ keyword }`，不含 `filters`、`logic`、`current`、`pageSize`、`sort` 等筛选或分页参数，无算子体系（契约依据：`references/contracts/packages/api-client/src/follow.ts` 中 `searchCompanies`）。本接口用于跟进记录关联公司检索，与企业库搜索 `POST /refine/company-list` 及客户公司分页列表 `POST /contacts/companies/show` 属不同接口（契约依据：`references/contracts/packages/api-client/src/follow.ts`；`references/contracts/packages/api-client/src/crm.ts` 中 `listCompanies`；`references/contracts/apps/web/src/api/refine.ts` 中 `searchCompanies`）。

返回体口径（契约依据：`references/contracts/packages/api-client/src/follow.ts` 中 `searchCompanies`；`references/contracts/packages/core/src/follow.ts` 中 `Relation`）：返回对象数组 `Record<string, unknown>[]`，客户端读取每项 `_id` 作为关联主键 `id`，并按 `orgName || domain || _id` 生成展示标签 `label`。服务端返回条数上限与完整字段集**待核**。

### 正反例（部分实测，其余待核）

- **正例（关键词检索）**：

```json
{"keyword": "Siemens"}
```

符合 `createFollowApi.searchCompanies` 组包结构。实测确认无匹配词返回空数组（`keyword` 过滤有效；依据：发布线实测记录）；实际命中范围（`orgName` / `domain` / 其他字段）与返回条数上限**待核**（契约依据：`references/contracts/packages/api-client/src/follow.ts` 中 `searchCompanies`）。

- **反例（空串、正则特殊字符、缺键或键名误用）**：

```json
{"keyword": ""}
```

```json
{"keyword": "a(b)"}
```

```json
{"name": "Siemens"}
```

实测确认缺失 `keyword` 键时不报错且返回与 `keyword="a"` 逐行一致（限本次缺键时的默认结果表现，不作服务端忽略未知键的一般性结论；依据：发布线实测记录）；契约未对 `keyword` 做非空拦截或 `escapeRegExp` 转义，空串、极短串、含正则元字符输入及误用 `name` 等非契约键在服务端的响应与是否报错**待核**（契约依据：`references/contracts/packages/api-client/src/follow.ts` 中 `searchCompanies`）。

### 证据状态

- **实测已核**：无匹配词返回空数组（`keyword` 过滤有效）；缺失 `keyword` 键时不报错且返回与 `keyword="a"` 逐行一致（限本次缺键时的默认结果表现，不作服务端忽略未知键的一般性结论）（出处：发布线实测记录）。
- **契约有据**：请求路径 `POST /contacts/company-search`、唯一请求键 `keyword`、响应数组及客户端读取键 `_id` / `orgName` / `domain` 到 `Relation` 的映射（出处：`references/contracts/packages/api-client/src/follow.ts` 中 `createFollowApi.searchCompanies`；`references/contracts/apps/web/src/api/follow.ts` 导出；`references/contracts/packages/core/src/follow.ts` 中 `Relation`）。
- **实测待核**：服务端匹配字段范围、是否模糊匹配、大小写敏感性及返回条数上限；`keyword` 为空串、极短串或含正则特殊字符时的响应与报错行为；响应元素完整字段结构；传入未声明键时的服务端行为。

## 第五章 POST /contacts/people-search（跟进关联联系人检索）请求参数

### 请求体结构

| 参数名 | 类型与取值 | 说明 | 契约依据 |
| --- | --- | --- | --- |
| `keyword` | `string` | 客户管理（CRM）内联系人检索关键词；契约未对长度设下限，亦未做正则转义；实测确认无匹配词时返回空数组（`keyword` 过滤有效），缺失 `keyword` 键时不报错且返回与 `keyword="a"` 逐行一致（限本次缺键时的默认结果表现，不推论为服务端忽略未知键的一般规则；依据：发布线实测记录）；服务端匹配字段范围、大小写敏感性、空串及特殊字符处理**待核** | `references/contracts/packages/api-client/src/follow.ts`（`createFollowApi` 内 `searchContacts`，经 `references/contracts/apps/web/src/api/follow.ts` 导出）；发布线实测记录 |

### 筛选与查询参数说明

契约中 `POST /contacts/people-search` 仅定义单键 `{ keyword }`，不含 `filters`、`logic`、`current`、`pageSize`、`sort` 等筛选或分页参数，无算子体系（契约依据：`references/contracts/packages/api-client/src/follow.ts` 中 `searchContacts`）。契约注记明确将本接口与发信收件人补全接口 `POST /contacts/mail-to-options` 区分开来（契约依据：`references/contracts/apps/web/src/api/mail.ts` 中 `mailToOptions` 注释）。

返回体口径（契约依据：`references/contracts/packages/api-client/src/follow.ts` 中 `searchContacts`；`references/contracts/packages/core/src/follow.ts` 中 `Relation`；`references/contracts/apps/web/src/api/mail.ts` 中 `mailToOptions` 注释；实测依据：发布线实测记录）：返回对象数组 `Record<string, unknown>[]`，客户端契约映射读取每项业务主键 `cid`（非 `_id`）作为关联主键 `id`，并按 `email || cid` 生成展示标签 `label`；实测返回元素中另观察到 `_id`、`first_name`（标为实测观察键，契约映射读取键为 `cid`、`email`）。服务端返回条数上限与完整字段集**待核**。

### 正反例（部分实测，其余待核）

- **正例（关键词检索）**：

```json
{"keyword": "john@example.com"}
```

```json
{"keyword": "john"}
```

符合 `createFollowApi.searchContacts` 组包结构。实测确认无匹配词返回空数组（`keyword` 过滤有效），命中返回元素除契约映射读取键 `cid`、`email` 外还观察到 `_id`、`first_name`（实测观察键）（依据：发布线实测记录）；实际匹配字段范围（仅 `email` 或同时匹配姓名等字段）与返回条数上限**待核**（契约依据：`references/contracts/packages/api-client/src/follow.ts` 中 `searchContacts`）。

- **反例（空串、正则特殊字符、缺键或键名误用）**：

```json
{"keyword": ""}
```

```json
{"keyword": "a+b"}
```

```json
{"email": "john@example.com"}
```

实测确认缺失 `keyword` 键时不报错且返回与 `keyword="a"` 逐行一致（限本次缺键时的默认结果表现，不作服务端忽略未知键的一般性结论；依据：发布线实测记录）；契约未对 `keyword` 做非空拦截或 `escapeRegExp` 转义，空串、极短串、含正则元字符输入及误用 `email` / `name` 等非契约键在服务端的响应与是否报错**待核**（契约依据：`references/contracts/packages/api-client/src/follow.ts` 中 `searchContacts`）。

### 证据状态

- **实测已核**：无匹配词返回空数组（`keyword` 过滤有效）；缺失 `keyword` 键时不报错且返回与 `keyword="a"` 逐行一致（限本次缺键时的默认结果表现，不作服务端忽略未知键的一般性结论）；返回行观察到 `_id`、`first_name`（标为实测观察键，契约映射读取键为 `cid`、`email`）（出处：发布线实测记录）。
- **契约有据**：请求路径 `POST /contacts/people-search`、唯一请求键 `keyword`、响应数组及客户端读取键 `cid` / `email` 到 `Relation` 的映射、与 `/contacts/mail-to-options` 的接口区分注记（出处：`references/contracts/packages/api-client/src/follow.ts` 中 `createFollowApi.searchContacts`；`references/contracts/apps/web/src/api/follow.ts` 导出；`references/contracts/packages/core/src/follow.ts` 中 `Relation`；`references/contracts/apps/web/src/api/mail.ts` 中 `mailToOptions` 注释）。
- **实测待核**：服务端匹配字段范围、大小写敏感性及返回条数上限；`keyword` 为空串、极短串或含正则特殊字符时的响应与报错行为；响应元素完整字段结构；传入未声明键时的服务端行为。

## 第六章 POST /search/linkedin-company-v2-list（领英公司列表）请求参数

### 静默失效与 ES 算子体系差异

按契约注记（`references/contracts/packages/core/src/crm.ts` 中 `ES_OPERATORS`、`esView`、`isFilterComplete`，经 `references/contracts/apps/web/src/api/crm.ts` 导出；`references/contracts/apps/web/src/api/prospect.ts` 中 `linkedinFilters`、`COMPANY_SIZES`），领英库对应视图类型 `linkedinCompany`，后端走 ES 检索，其算子集合 `ES_OPERATORS` 与第一章 Mongo 侧 `OPERATORS` 仅部分重合：无 `eq`、`neq`、`gte`、`lte`、`gt`、`lt`、`before`、`after` 等算子，数值类仅定义 `range`、`notNull`、`null`。契约注记称向 ES 接口发送 Mongo 算子不会报错，而是静默返回不符预期的结果；`values` 传空数组或 `range` 仅填单边边界时后端会按匹配空值处理。实测确认本次请求对 `company_code` 改用 `eq` 时服务端不报错，响应与无筛选基线逐行全等（该样本未观察到筛选效果，服务端内部如何处理**待核**；依据：发布线实测记录）；该结论限定本次请求与返回行，不扩展为全部 ES 字段与算子已验证，其余 ES 算子及空数组/`range` 单边边界的静默失效表现仍属契约转述、**待核**。

### 请求体结构

契约注记简单模式与高级模式共用同一接口与以下 9 个请求键（`references/contracts/apps/web/src/api/prospect.ts` 中 `LinkedinMode`、`LinkedinQuery`、`linkedinCriteria`、`linkedinBody`、`searchLinkedin`）：

| 参数名 | 类型与取值 | 说明 | 契约依据 |
| --- | --- | --- | --- |
| `viewId` | `string` | 视图 ID；客户端透传 `q.viewId`；服务端对 `"all"`、空串或省略该键时的行为**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`LinkedinQuery`、`linkedinCriteria`、`linkedinBody`） |
| `logic` | `"and" \| "or"` | 多条 `filters` 条件之间的单层扁平逻辑组合（契约注记无嵌套分组）；服务端省略该键时的行为**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`LinkedinQuery`、`linkedinCriteria`）；`references/contracts/packages/core/src/crm.ts`（`Logic`，经 `references/contracts/apps/web/src/api/crm.ts` 导出） |
| `keyword` | `string` | 搜索关键词；客户端 `linkedinKeyword` 先 `trim()`，精准匹配（`exact: true`）且非空、首尾未被英文双引号包裹时包一层 `"..."`；客户端上限常量 `LINKEDIN_KEYWORD_MAX = 128`；服务端对双引号精准匹配及超长串的实际行为**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`LINKEDIN_KEYWORD_MAX`、`LinkedinQuery`、`linkedinKeyword`、`linkedinCriteria`） |
| `keyword_fields` | `LinkedinKeywordField[]` | 关键词匹配目标字段数组；契约枚举 `LINKEDIN_KEYWORD_FIELDS` 为 `"name"`、`"domain"`、`"short_description"`、`"specialties"`；空数组、省略该键或非枚举值时的服务端行为**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`LINKEDIN_KEYWORD_FIELDS`、`LinkedinKeywordField`、`linkedinCriteria`） |
| `filter` | `object` | 客户端 `linkedinCriteria` 固定发送 `{}`，契约注记称「恒空的死字段,后端还在读」；服务端省略该键或传非空对象时的行为**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`linkedinCriteria`） |
| `filters` | `FilterCondition[]` | 筛选条件数组，元素结构与 ES 算子见下节；简单模式下客户端 `linkedinFilters` 将行业、国家、规模三个快捷多选分别展开为 `industry`、`company_code`、`company_size` 的 `include` 条件，且空数组条件整条不发；本次实测确认 `company_code` 使用 `include` 搭配 `["DE"]` 返回行全为 `DE`、改用 `eq` 时响应与无筛选基线逐行全等（该样本未观察到筛选效果，服务端内部如何处理**待核**；限定本次请求与返回行）；服务端对空数组条件及省略 `filters` 键的行为**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`LinkedinQuery`、`linkedinFilters`、`linkedinCriteria`）；`references/contracts/packages/core/src/crm.ts`（`FilterCondition`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；发布线实测记录 |
| `current` | `number` | 页码；起止边界及深分页（超过 `LINKEDIN_TOTAL_CAP = 10000`）时的服务端响应**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`LinkedinQuery`、`linkedinBody`、`LINKEDIN_TOTAL_CAP`） |
| `pageSize` | `number` | 每页条数；契约常量 `LINKEDIN_PAGE_SIZES` 为 `10`、`20`、`50`、`100`；服务端上限及越界行为**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`LINKEDIN_PAGE_SIZES`、`LinkedinQuery`、`linkedinBody`） |
| `sort` | `Record<string, 1 \| -1>` | 排序对象（字段名映射 `1` 升序或 `-1` 降序）；允许排序字段清单与非法键行为**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`LinkedinQuery`、`linkedinBody`） |

### FilterCondition 结构

单条筛选条件沿用 `FilterCondition` 键集 `{ property, operator, values, value, valueType }`（契约依据：`references/contracts/packages/core/src/crm.ts` 中 `FilterCondition`、`valueArity`、`wireFilter`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）。按契约 `ES_OPERATORS` 与 `valueArity`，ES 侧所有带值算子均为多值（`multi`）或范围（`range`），客户端 `wireFilter` 将其取值写入 `values` 数组并将 `value` 置空串 `""`；无值算子（`notNull`、`null`）不携带有效筛选值。简单模式 `linkedinFilters` 构造的条件仅含 `{ property, operator, values }` 三个键，未附带 `value` 与 `valueType`，两形态在服务端的等价性**待核**（契约依据：`references/contracts/apps/web/src/api/prospect.ts` 中 `linkedinFilters`；`references/contracts/packages/core/src/crm.ts` 中 `wireFilter`）。

### 算子表（按字段类，ES_OPERATORS）

| 字段类 | 合法算子 | 取值键与形态 | 契约依据 |
| --- | --- | --- | --- |
| `text` / `textarea` 类 | `include` / `all` / `exclude` / `notNull` / `null` | `include` / `all` / `exclude` 使用 `values` 数组（契约注记 `all` 语义为「同时包含」，其一般语义与单次查询下观察到的 `total` 数值分开表述）；`notNull` / `null` 无值 | `references/contracts/packages/core/src/crm.ts`（`ES_OPERATORS.text`/`textarea`、`esView`、`operatorsFor`、`valueArity`、`wireFilter`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；服务端实测**待核**（`all` 算子无本批实测记录，任何后续单例 `total` 数值仅作单例观察值） |
| `select` 类 | `include` / `exclude` / `notNull` / `null` | `include` / `exclude` 使用 `values` 数组；`notNull` / `null` 无值 | `references/contracts/packages/core/src/crm.ts`（`ES_OPERATORS.select`、`esView`、`operatorsFor`、`valueArity`、`wireFilter`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；仅 `company_code` 使用 `include` 搭配 `["DE"]` 经本次实测确认返回行全为 `DE`（运行时 `valueType` 仍待动态字段字典核实），其余字段与算子服务端实测**待核** |
| `digit` 类 | `range` / `notNull` / `null` | `range` 使用 `values` 两元素数组 `[下界, 上界]`（契约 `isFilterComplete` 注记两头均需填写，缺一头按与空值比大小处理；元素传数值或数字字符串在服务端的行为**待核**）；`notNull` / `null` 无值 | `references/contracts/packages/core/src/crm.ts`（`ES_OPERATORS.digit`、`RANGE_OPERATOR`、`esView`、`operatorsFor`、`valueArity`、`isFilterComplete`、`wireFilter`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；服务端实测**待核** |
| `boolean` 类 | `notNull` / `null` | 无值 | `references/contracts/packages/core/src/crm.ts`（`ES_OPERATORS.boolean`、`VALUELESS_OPERATORS`、`esView`、`operatorsFor`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；服务端实测**待核** |

注：`ES_OPERATORS` 未单独列出 `date`、`dateTime`、`money`、`percent` 键（`operatorsFor` 对未命中键回退至 `ES_OPERATORS.text`）；领英库字段字典中是否包含上述类型及其服务端可用算子**待核**（契约依据：`references/contracts/packages/core/src/crm.ts` 中 `ES_OPERATORS`、`operatorsFor`）。

### 可筛字段清单

下表收录契约中静态明确出现的 `POST /search/linkedin-company-v2-list` 筛选 `property`（均来自客户端简单模式条件展开；其中 `company_code` 使用 `include` 搭配 `["DE"]` 经本次实测确认返回行全为 `DE`，同字段用 `eq` 时响应与无筛选基线逐行全等、该样本未观察到筛选效果、服务端内部如何处理**待核**，限定本次请求与返回行；其余字段筛选效果与完整字段字典仍**待核**）：

| `property` | 所属类 | 说明 | 依据文件 / 实测出处 |
| --- | --- | --- | --- |
| `industry` | **待核**（运行时由字段字典 `valueType` 决定；简单模式用 `include`＋`values`） | 行业筛选；契约未静态枚举行业取值表，完整取值域**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`linkedinFilters`）；完整值域与筛选实测**待核** |
| `company_code` | **待核**（运行时由字段字典 `valueType` 决定；简单模式用 `include`＋`values`） | 国家/地区代码，采用 ISO alpha-2 二字码（如 `"DE"`）；契约注记领英库国家字段名为 `company_code`，区别于英文国名字段 `company_country` 与 `/refine/company-list` 的 `country_code`；本次实测确认 `include` `["DE"]` 返回行全为 `DE`，同字段用 `eq` 时响应与无筛选基线逐行全等（该样本未观察到筛选效果，服务端内部如何处理**待核**；限定本次请求与返回行） | `references/contracts/apps/web/src/api/prospect.ts`（`LinkedinCompany.company_code`、`linkedinFilters`）；`references/contracts/apps/web/src/data/countries.ts`；发布线实测记录 |
| `company_size` | **待核**（运行时由字段字典 `valueType` 决定；简单模式用 `include`＋`values`） | 公司规模预设区间；契约 `COMPANY_SIZES` 静态枚举 9 档：`"1"`、`"2-10"`、`"11-50"`、`"51-200"`、`"201-500"`、`"501-1,000"`、`"1,001-5,000"`、`"5,001-10,000"`、`"10,001+"`；契约注记千位逗号属于取值本身，去掉无法匹配（仍属契约注记，筛选实测**待核**） | `references/contracts/apps/web/src/api/prospect.ts`（`COMPANY_SIZES`、`LinkedinCompany.company_size`、`linkedinFilters`）；筛选实测**待核** |
| 其余可筛字段（完整清单，**待核**） | **待核**（运行时由 `valueType` 决定） | 运行时完整可筛字段清单由 `POST /views/view-fields`（请求体 `{"type": "linkedinCompany"}`）返回 `FieldItem[]`，包内契约未静态枚举；`LinkedinCompany` 响应行其余键（如 `name`、`domain`、`company_country`、`company_state`、`company_city`、`keywords`、`black`）是否可筛及对应 `property` 名**待核** | `references/contracts/packages/core/src/crm.ts`（`ViewType` 中 `'linkedinCompany'`、`FieldItem`）；`references/contracts/packages/api-client/src/crm.ts`（`listFilterFields`）；`references/contracts/apps/web/src/api/prospect.ts`（`LinkedinCompany`）；动态返回清单**待核** |

### 返回总数（`total`、`all` 与 `relation`）

契约 `LinkedinResult` 定义返回 `{ list?: LinkedinCompany[], total?: number, all?: number, relation?: 'eq' | 'gte' }`，其中 `all` 为全库总数，`relation: "gte"` 表示 `total` 仅为下限；`LINKEDIN_TOTAL_CAP = 10000` 为契约记录的结果封顶值（契约注记超过后仅回下限且后续翻页无数据）；行主键为 `id`（非 `_id`），`highlight` 含后端包裹 `<em>` 标签的命中片段（契约依据：`references/contracts/apps/web/src/api/prospect.ts` 中 `LinkedinCompany`、`LinkedinResult`、`LINKEDIN_TOTAL_CAP`、`linkedinDisplayTotal`、`highlightParts`）。无筛选基线实测确认返回 `total=10000`、`relation="gte"`（单例观察值，依据：发布线实测记录）。无筛选基线实测中，基线响应字段 `all`（全库总数）的单例观察值为 `38742264`（出处：发布线实测记录）。本批未实测 `ES_OPERATORS` 中的筛选算子 `all`，没有该算子对应的 `total` 观察值，算子 `all` 的一般语义仍按契约转述、**待核**。此外，深分页翻页上限及 `highlight` 片段形态**待核**。

### 正反例（部分实测，其余待核）

- **基线（无筛选）**：

无筛选条件请求实测返回 `total=10000`、`relation="gte"`（单例观察值，依据：发布线实测记录）。

- **正例（`company_code` 筛选生效与常规组合请求形态）**：

```json
{
  "viewId": "all",
  "logic": "and",
  "keyword": "solar",
  "keyword_fields": ["name", "short_description"],
  "filter": {},
  "filters": [
    {"property": "company_code", "operator": "include", "values": ["DE"]},
    {"property": "company_size", "operator": "include", "values": ["501-1,000"]}
  ],
  "current": 1,
  "pageSize": 20,
  "sort": {}
}
```

本次实测确认 `company_code` 使用 `include` 搭配 `["DE"]` 时返回行全为 `DE`（依据：发布线实测记录；限定本次请求与返回行，不扩展为全部 ES 字段与算子已验证）。精准匹配时客户端将 `keyword` 包裹英文双引号，如 `"\"solar inverter\""`（契约依据：`references/contracts/apps/web/src/api/prospect.ts` 中 `linkedinBody`、`linkedinKeyword`、`linkedinFilters`、`COMPANY_SIZES`）。组合示例中的 `keyword`、`keyword_fields`、`company_size`、精准匹配双引号及 `viewId: "all"` 合法性仍**待核**。

- **反例（误用 Mongo 算子、去掉千位逗号、国家键名混用或空值条件）**：

```json
{"property": "company_code", "operator": "eq", "values": ["DE"]}
```

```json
{"property": "company_size", "operator": "include", "values": ["501-1000"]}
```

```json
{"property": "country_code", "operator": "include", "values": ["DE"]}
```

```json
{"property": "industry", "operator": "include", "values": []}
```

实测确认对 `company_code` 误用 `eq`（不在 `ES_OPERATORS` 内）时服务端不报错，响应与无筛选基线逐行全等（该样本未观察到筛选效果，服务端内部如何处理**待核**；依据：发布线实测记录；限定本次请求与返回行，不扩展为全部 ES 字段与算子已验证）。其余三类仍属契约注记、服务端实测**待核**：`company_size` 去掉千位逗号按契约注记无法匹配；领英库国家属性为 `company_code` 而非 `country_code`；`values` 为空数组按契约注记会被后端当成匹配空值（契约依据：`references/contracts/packages/core/src/crm.ts` 中 `ES_OPERATORS`、`isFilterComplete`；`references/contracts/apps/web/src/api/prospect.ts` 中 `COMPANY_SIZES`、`linkedinFilters`）。

### 证据状态

- **实测已核**：无筛选基线返回 `total=10000`、`relation="gte"`（单例观察值）；基线响应字段 `all`（全库总数）的单例观察值为 `38742264`（无筛选基线实测，出处：发布线实测记录）；`company_code` 使用 `include` 搭配 `["DE"]` 返回行全为 `DE`；同字段用 `eq` 时响应与无筛选基线逐行全等（该样本未观察到筛选效果，服务端内部如何处理**待核**）（出处：发布线实测记录；限定本次请求与返回行，不扩展为全部 ES 字段与算子已验证）。另注：本批未实测筛选算子 `all`，没有该算子对应的 `total` 观察值，算子 `all` 的一般语义仍按契约转述、**待核**。
- **契约有据**：请求路径 `POST /search/linkedin-company-v2-list`、9 个请求体键、`LINKEDIN_KEYWORD_FIELDS` 4 项枚举、`LINKEDIN_KEYWORD_MAX = 128`、`LINKEDIN_PAGE_SIZES`、`LINKEDIN_TOTAL_CAP = 10000`、`COMPANY_SIZES` 9 档枚举（含去千位逗号无法匹配之契约注记）、`ES_OPERATORS` 算子表、`esView('linkedinCompany')`、`industry` / `company_code` / `company_size` 三个简单模式条件及返回结构 `LinkedinResult` / `LinkedinCompany`（出处：`references/contracts/apps/web/src/api/prospect.ts`；`references/contracts/packages/core/src/crm.ts`；`references/contracts/packages/api-client/src/crm.ts`；`references/contracts/apps/web/src/api/crm.ts`）。
- **实测待核**：`POST /views/view-fields`（`{"type": "linkedinCompany"}`）完整动态字段字典及各字段 `valueType` / 选项值域；其余 `ES_OPERATORS` 字段与算子（含 `digit` 的 `range` 取值类型与双边界）的服务端实际效果与静默失效表现；`viewId`、`filter`、`keyword_fields`、`sort` 省略或边界取值时的服务端行为；精准匹配双引号、`company_size` 去千位逗号及翻页上限的实测结果。

## 第七章 POST /search/map-data-list（谷歌地图云端数据列表，并注 POST /search/map-data-search）请求参数

### 并入说明：`POST /search/map-data-search`（同参数体系）

契约 `references/contracts/apps/web/src/api/clouds.ts`（`ENDPOINTS.map`、`CloudQuery`、`CloudBatchScope`、`listCloudData`、`batchBody`、`searchMapData`）显示，`POST /search/map-data-search`（地图商家按域名创建批量搜索任务，契约注记后端上限 10,000 条）与 `POST /search/map-data-list` 共用同一套查询与筛选参数体系（`viewId`、`keyword`、`filters`、`logic` 及排序对象），故并入本章一并登记，差异键在下方请求体表中单独标明。`POST /search/map-data-search` 属创建后台任务的写接口、可能消耗额度，本轮未直调（契约依据：`references/contracts/apps/web/src/api/clouds.ts` 中 `searchMapData`）。

### 请求体结构

#### 1. `POST /search/map-data-list` 请求体键

| 参数名 | 类型与取值 | 说明 | 契约依据 |
| --- | --- | --- | --- |
| `viewId` | `string` | 视图 ID；客户端 `listCloudData` 缺省填充 `"all"`（表示不限视图）；服务端省略该键时的行为**待核** | `references/contracts/apps/web/src/api/clouds.ts`（`CloudQuery`、`listCloudData`） |
| `current` | `number` | 页码，从 `1` 起（客户端 `Math.max(1, Math.trunc(q.current) || 1)`）；服务端对 `<= 0` 或非整数的行为**待核** | `references/contracts/apps/web/src/api/clouds.ts`（`CloudQuery`、`listCloudData`） |
| `pageSize` | `number` | 每页条数，三层口径分列如下：（1）**客户端**：经官方客户端（`scripts/laifaxin.py`）传 `500` 时，客户端本地校验先行拦截（`pageSize` 须为 `1`–`100` 的整数、本地抛错、请求未发出）；（2）**服务端**：绕过客户端发出的原始请求实测 `pageSize=500` 返回 `422` 校验错误（要求数值小于或等于 `100`），`pageSize=15.7` 返回 `200` 成功且回显 `15.7`（未对 `15.7` 这一非整数样本限定整数），上述样本未静默回落；基线请求 `pageSize=20` 响应回显 `pageSize=20`（依据：发布线实测记录）；（3）**契约注记**：Web 客户端存在 `clampCloudPageSize` 本地裁剪（入参大于 `0` 且不超过 `100` 时取整、否则返回 `15`）；契约注记（称后端静默回落 `15`）**与上述服务端实测不符**；其余边界值（如 `<= 0`）的服务端行为**待核** | `references/contracts/apps/web/src/api/clouds.ts`（`CLOUD_PAGE_MAX`、`clampCloudPageSize`、`CloudQuery`、`listCloudData`）；`scripts/laifaxin.py`；发布线实测记录 |
| `keyword` | `string` | 关键词；客户端缺省填充 `""`；契约注记称后端按地图字段集做模糊匹配，具体参与模糊匹配的字段集合**待核** | `references/contracts/apps/web/src/api/clouds.ts`（`CloudQuery`、`listCloudData`） |
| `filters` | `FilterCondition[]`（契约 `CloudQuery` 标注 `unknown[]` 原样透传） | 高级筛选条件数组；客户端缺省填充 `[]`；服务端省略该键时的行为**待核** | `references/contracts/apps/web/src/api/clouds.ts`（`CloudQuery`、`listCloudData`） |
| `logic` | `"and" \| "or"` | 多条 `filters` 条件的组合逻辑；客户端缺省填充 `"and"`；服务端省略该键时的行为**待核** | `references/contracts/apps/web/src/api/clouds.ts`（`CloudQuery`、`listCloudData`） |
| `sort` | `Record<string, 1 \| -1>` | 排序对象；客户端缺省填充 `{}`；允许排序字段及非法键行为**待核** | `references/contracts/apps/web/src/api/clouds.ts`（`CloudQuery`、`listCloudData`） |

#### 2. `POST /search/map-data-search` 差异与共用键

`POST /search/map-data-search` 由 `batchBody(scope, q)` 组包：共用上述 `viewId`（缺省 `"all"`）、`keyword`（缺省 `""`）、`filters`（缺省 `[]`）、`logic`（缺省 `"and"`）四键，不含分页键 `current` 与 `pageSize`，排序键名由 `sort` 改为 `selectSort`，并增加 3 个批量作用范围键（契约依据：`references/contracts/apps/web/src/api/clouds.ts` 中 `CloudBatchScope`、`batchBody`、`searchMapData`；`references/contracts/packages/core/src/crm.ts` 中 `SelectOption`、`BaseParams`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）。该接口为写接口、创建任务可能耗额度，本轮未直调，下表各键服务端行为均**待核**：

| 参数名 | 类型与取值 | 说明 | 契约依据 |
| --- | --- | --- | --- |
| `selectOption` | `"current" \| "front" \| "all"` | 批量作用范围口径：按契约注记，`"current"` 按 `selectKeys` 勾选行作用，`"front"` 按 `filters` 取前 `selectTotal` 条，`"all"` 按 `filters` 全量作用（后端上限 10,000 条）；因属写接口、创建任务可能耗额度，本轮未直调，服务端实测**待核** | `references/contracts/apps/web/src/api/clouds.ts`（`CloudBatchScope`、`batchBody`、`searchMapData`）；`references/contracts/packages/core/src/crm.ts`（`SelectOption`、`BaseParams`） |
| `selectKeys` | `string[]` | `selectKeys` 取自 `scope.keys`，即 `current` 范围下用户勾选的行；契约快照未包含 `keys` 的构造代码，其元素是否即原始 `_id` **待核**；`selectOption` 为 `"front"` 或 `"all"` 时与 `selectTotal` 可不相等；因属写接口、创建任务可能耗额度，本轮未直调，服务端实测**待核** | `references/contracts/apps/web/src/api/clouds.ts`（`CloudBatchScope`、`batchBody`） |
| `selectTotal` | `number` | 作用条数（`selectOption: "front"` 时用于取前 N 条）；因属写接口、创建任务可能耗额度，本轮未直调，服务端实测**待核** | `references/contracts/apps/web/src/api/clouds.ts`（`CloudBatchScope`、`batchBody`） |
| `selectSort` | `Record<string, 1 \| -1>` | 排序对象（客户端取自 `q.sort ?? {}`，与列表接口 `sort` 同义）；因属写接口、创建任务可能耗额度，本轮未直调，服务端实测**待核** | `references/contracts/apps/web/src/api/clouds.ts`（`batchBody`） |

### 筛选参数与算子体系

视图类型 `extMap` 归属通用 Mongo 侧算子体系（`references/contracts/packages/core/src/crm.ts` 中 `ViewType` 含 `'extMap'`、`esView('extMap') === false`，经 `operatorsFor(valueType, 'extMap')` 落入 `OPERATORS`）：

- `FilterCondition` 键集 `{ property, operator, values, value, valueType }` 与 `select`、`text` / `textarea`、数字类（`digit` / `money` / `percent`）、日期类（`date` / `dateTime`）算子表同第一章 `OPERATORS`、`MULTI_VALUE_OPERATORS`、`VALUELESS_OPERATORS`、`valueArity`、`wireFilter`（契约依据：`references/contracts/packages/core/src/crm.ts`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；普通 `OPERATORS` 的 `boolean` 类算子为 `notNull` 与 `null`（均无值，契约依据：`references/contracts/packages/core/src/crm.ts` 中 `OPERATORS.boolean`、`VALUELESS_OPERATORS`，经 `references/contracts/apps/web/src/api/crm.ts` 导出），地图端执行效果**待核**。
- `clouds.ts` 对 `filters` 仅声明 `unknown[]` 原样透传，契约注记称后端由 `getQueryFromAdvancedFilter` 解析高级筛选与批量范围；`OPERATORS` 各算子在 `/search/map-data-list` 上的实际生效与静默丢弃表现**待核**，在 `/search/map-data-search` 上因属写接口、创建任务可能耗额度，本轮未直调，亦**待核**。

### 可筛字段清单

| `property` | 所属类 | 说明 | 依据文件 / 实测出处 |
| --- | --- | --- | --- |
| 全部可筛字段（完整清单，**待核**） | **待核**（运行时由 `valueType` 决定） | 包内契约未静态枚举 `extMap` 的可筛字段清单；运行时由 `POST /views/view-fields`（请求体 `{"type": "extMap"}`）动态返回 `FieldItem[]`；原始响应行中的 `_id`、`id`、`create_time` 经 `clouds.ts` 的 `base()` 映射为客户端归一化结构 `CloudRowBase` / `MapRow` 的 `id`、`seq`、`createTime`，`MapRow` 其余归一化字段另含 `domain`、`tags`、`lang`、`name`、`logo`、`website`、`phone`、`rating`、`commentCount`、`category`、`fullAddress`、`countryCode`、`province`、`city`、`district`、`zipCode`、`placeId`、`placeCid`、`emails`、`whatsapp`、`facebook`、`linkedin`、`twitter`、`instagram`、`youtube` 等；原始响应键名与客户端归一化键名均不等同于可筛 `property` 名，未直接列作可筛字段 | `references/contracts/packages/core/src/crm.ts`（`ViewType` 中 `'extMap'`、`FieldItem`）；`references/contracts/packages/api-client/src/crm.ts`（`listFilterFields`）；`references/contracts/apps/web/src/api/clouds.ts`（`CloudRowBase`、`MapRow`、`base`、`normalizeMapRow`）；动态返回清单与筛选实测**待核** |

### 分页与返回结构口径

基线实测确认 `POST /search/map-data-list` 服务端原始返回信封含 `data.{ list, current, total, pageSize }`（行数组位于 `data.list` 内，未摊平到顶层信封；本次实测 `total=6752`、`pageSize` 回显 `20`；依据：发布线实测记录）。Web 客户端 `listCloudData` 将原始 `data.list` 映射为客户端结构 `CloudPage.rows`（`{ rows, total, current, pageSize }`），两者分属原始响应与客户端归一化结构，互不等同；行级字段上，原始响应行的 `_id`、`id`（插件本地生成的序号，非主键）、`create_time` 经 `clouds.ts` 的 `base()` 映射为客户端 `id`、`seq`、`createTime`（本地序号对应原始 `id`，归一化后为 `seq`）；批量勾选 `selectKeys` 取自 `scope.keys`，即 `current` 范围下用户勾选的行，契约快照未包含 `keys` 的构造代码，其元素是否即原始 `_id` **待核**（契约依据：`references/contracts/apps/web/src/api/clouds.ts` 中 `CloudPage`、`CloudRowBase`、`CloudBatchScope`、`base`、`batchBody`、`listCloudData`）。`total` 是否存在上限封顶**待核**。

### 正反例（部分实测，其余待核）

- **正例（`POST /search/map-data-list` 基础分页与关键词请求）**：

```json
{
  "viewId": "all",
  "current": 1,
  "pageSize": 20,
  "keyword": "",
  "filters": [],
  "logic": "and",
  "sort": {}
}
```

符合 `listCloudData('map', q)` 组包结构。基线实测返回信封 `data.{ list, current, total, pageSize }`（`total=6752`、`pageSize` 回显 `20`；依据：发布线实测记录；契约依据：`references/contracts/apps/web/src/api/clouds.ts` 中 `listCloudData`、`CloudQuery`），`total` 是否存在封顶**待核**。

- **正例（`POST /search/map-data-search` 按勾选行创建任务请求形态）**：

```json
{
  "viewId": "all",
  "selectOption": "current",
  "selectKeys": ["<selected_row_key>"],
  "selectTotal": 1,
  "selectSort": {},
  "filters": [],
  "keyword": "",
  "logic": "and"
}
```

符合 `searchMapData` / `batchBody` 组包结构；该接口为写接口、创建任务可能耗额度，本轮未直调，服务端返回体形态与 10,000 条上限行为**待核**（契约依据：`references/contracts/apps/web/src/api/clouds.ts` 中 `batchBody`、`searchMapData`）。

- **反例（`pageSize` 越界拦截与校验报错、`selectKeys` 元素口径待核或误用非法算子）**：

```json
{
  "viewId": "all",
  "current": 1,
  "pageSize": 500,
  "keyword": "",
  "filters": [],
  "logic": "and",
  "sort": {}
}
```

`pageSize` 越界与非整数行为按三层口径区分：（1）**客户端**：经官方客户端（`scripts/laifaxin.py`）传入 `pageSize: 500` 时，客户端本地校验先行拦截（`pageSize` 须为 `1`–`100` 的整数、本地抛错、请求未发出）；（2）**服务端**：绕过客户端的原始请求实测 `pageSize=500` 返回 `422` 校验错误（要求数值小于或等于 `100`），`pageSize=15.7` 返回 `200` 成功且回显 `15.7`（未对 `15.7` 这一非整数样本限定整数），上述样本未静默回落（依据：发布线实测记录）；（3）**契约注记**：Web 客户端存在 `clampCloudPageSize` 本地裁剪（入参大于 `0` 且不超过 `100` 时取整、否则返回 `15`）；契约注记（称后端静默回落 `15`）**与上述服务端实测不符**。`POST /search/map-data-search` 因属写接口、创建任务可能耗额度，本轮未直调，`selectKeys` 取自 `scope.keys`（即 `current` 范围下用户勾选的行；契约快照未包含 `keys` 的构造代码，其元素是否即原始 `_id` **待核**），以及在 `filters` 传入 `OPERATORS` 以外算子时的服务端行为均**待核**（契约依据：`references/contracts/apps/web/src/api/clouds.ts` 中 `CLOUD_PAGE_MAX`、`clampCloudPageSize`、`CloudBatchScope`、`batchBody`；`scripts/laifaxin.py`；`references/contracts/packages/core/src/crm.ts` 中 `OPERATORS`）。

### 证据状态

- **实测已核**：`POST /search/map-data-list` 基线返回原始信封 `data.{ list, current, total, pageSize }`（`total=6752`、`pageSize` 回显 `20`）；`pageSize` 三层实测与对照结论——第一层经官方客户端（`scripts/laifaxin.py`）传 `500` 时客户端本地校验先行拦截（`pageSize` 须为 `1`–`100` 的整数、本地抛错、请求未发出），第二层绕过客户端原始请求实测 `pageSize=500` 返回 `422` 校验错误（要求数值小于或等于 `100`）、`pageSize=15.7` 返回 `200` 成功且回显 `15.7`（未对 `15.7` 这一非整数样本限定整数，上述样本未静默回落），第三层 Web 客户端存在 `clampCloudPageSize` 本地裁剪（入参大于 `0` 且不超过 `100` 时取整、否则返回 `15`）；契约注记（称后端静默回落 `15`）**与上述服务端实测不符**（出处：发布线实测记录）。
- **契约有据**：请求路径 `POST /search/map-data-list` 与 `POST /search/map-data-search`、两接口共用查询键与批量范围差异键（其中 `selectKeys` 取自 `scope.keys`，即 `current` 范围下用户勾选的行；契约快照未包含 `keys` 的构造代码，其元素是否即原始 `_id` **待核**）、Web 客户端 `CLOUD_PAGE_MAX = 100` 与 `clampCloudPageSize` 本地裁剪（入参大于 `0` 且不超过 `100` 时取整、否则返回 `15`；契约注记与上述服务端实测不符）、原始响应 `data.list` 未摊平分页信封经 `listCloudData` 映射为客户端 `CloudPage.rows`（两结构互不等同）、原始行 `_id` / `id` / `create_time` 经 `base()` 归一化为客户端 `id` / `seq` / `createTime`（本地序号对应原始 `id` 即归一化 `seq`）、视图类型 `extMap` 归属通用 `OPERATORS`（含 `boolean` 类算子 `notNull` / `null`，均无值）及动态字段接口 `POST /views/view-fields`（`{"type": "extMap"}`）（出处：`references/contracts/apps/web/src/api/clouds.ts`；`references/contracts/packages/core/src/crm.ts`；`references/contracts/packages/api-client/src/crm.ts`；`references/contracts/apps/web/src/api/crm.ts`；`scripts/laifaxin.py`）。
- **实测待核**：`POST /views/view-fields`（`{"type": "extMap"}`）动态返回的可筛字段完整清单与值域；`keyword` 模糊匹配涉及的字段范围；`pageSize` 其余边界值（如 `<= 0`）与 `OPERATORS` 各算子（含 `boolean` 类 `notNull` / `null` 在地图端的执行效果）的服务端实测行为；`POST /search/map-data-list` 的 `total` 是否封顶；`POST /search/map-data-search` 三种 `selectOption` 口径、`selectKeys`（取自 `scope.keys`）元素是否即原始 `_id`、10,000 条上限与返回体结构（该接口为写接口、创建任务可能耗额度，本轮未直调）。

## 第八章 发信（`POST /mails/sendmail-add`、`POST /mails/sendmail-status`、发件人配置与邮箱账号配置面）

本章覆盖单发／普通写信提交与状态轮询、平台托管发信通道账号（`/mailbox/sender-*`）及自有 IMAP/SMTP 邮箱账号配置面（`/mails/accounts-*`、`/mails/account-assign`）。其中 `/mails/sendmail-add`、`/mails/sendmail-status`、`/mailbox/sender-list`、`/mailbox/sender-domains`、`/mailbox/sender-items`、`/mails/accounts-list`、`/mails/accounts-show`、`/mails/account-assign` 已有单账号样本实测观察（详见各节与章末证据状态）；其余接口及已观察接口未覆盖的参数、错误码与边界行为仍按各行标**待核**（单次成功或失败观察不覆盖整个接口的全部行为）。

### `POST /mails/sendmail-add`（写信提交／立即发送与定时发送）

单发与普通写信共用 `POST /mails/sendmail-add`（契约依据：`references/contracts/apps/web/src/api/mail.ts` 中 `ComposeDraft`、`composeBody`、`SendTicket`、`sendMail`、`validateCompose`、`validateSchedule`、`SYSTEM_SEND_MAX`、`isSystemSender`；随包客户端校验：`scripts/laifaxin.py` 中 `validate_sensitive_body`、`valid_single_mail_address`）。

#### 请求体全键

| 参数名 | 类型与取值 | 说明 | 契约依据 |
| --- | --- | --- | --- |
| `maid` | `string` | 发信邮箱账号主键；系统发信账号取 `"system"`，自有邮箱取 `/mails/accounts-list` 账号节点的 `maid`；`scripts/laifaxin.py` 校验为非空字符串；服务端校验与缺失行为**待核** | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft`、`composeBody`）；`references/contracts/packages/core/src/mail.ts`（`MailNode`）；`scripts/laifaxin.py`（`validate_sensitive_body`） |
| `sender` | `string` | 发信身份标识；契约注记称不含 `@` 的 `sender` 走系统通道（`isSystemSender` 判 `!sender.includes('@')`）并消耗通用点数；`scripts/laifaxin.py` 校验为非空字符串；单账号系统通道实测在 `maid="system"` 且 `sender` 取 `/mailbox/sender-list` 行 `name` 值（样本占位 `"<sender-list.name>"`，发信身份已脱敏）时发送成功；随包文档 `references/workflows.md` 另有 `"<uid>.<name>"` 形态配方，该形态本轮未实测；`references/workflows.md` 所记裸 `name` 拒绝规则与上述含点号分段 `sender-list.name` 成功样本存在区分，不笼统归结为所有列表行 `name` 均被拒绝；其余身份格式及不同通道的服务端行为仍**待核** | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.sender`、`composeBody`、`isSystemSender`）；`scripts/laifaxin.py`（`validate_sensitive_body`） |
| `to` | `string` | 主收件人列表，客户端 `composeBody` 将 `string[]` 以英文逗号 `","` 拼接为字符串下发；客户端 `validateCompose` 校验非空且逐项通过地址格式校验；单账号系统通道实测中，传入裸地址被服务端以「发送对象地址格式错误」拒绝，传入尖括号式地址（示例格式／实测样本 `"<user@example.com>"`，地址已脱敏）发送成功；该样本仅覆盖这两组具体输入，所有通道与收件人组合的格式要求、显示名格式及 `cc`/`bcc` 服务端格式规则仍**待核**；契约注记称系统通道单次收件人上限 `SYSTEM_SEND_MAX = 20`、自有邮箱不受限（服务端实际计数口径与上限**待核**）；`scripts/laifaxin.py` 校验为非空字符串 | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.to`、`composeBody`、`validateCompose`、`SYSTEM_SEND_MAX`）；`scripts/laifaxin.py`（`validate_sensitive_body`） |
| `cc` | `string`（条件键） | 抄送收件人列表，客户端 `composeBody` 仅在非空时以英文逗号 `","` 拼接下发；客户端 `validateCompose` 限制最多 `20` 个地址；服务端格式规则、上限与空串行为**待核** | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.cc`、`composeBody`、`validateCompose`） |
| `bcc` | `string`（条件键） | 密送收件人列表，客户端 `composeBody` 仅在非空时以英文逗号 `","` 拼接下发；客户端 `validateCompose` 限制最多 `20` 个地址；服务端格式规则、上限与空串行为**待核** | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.bcc`、`composeBody`、`validateCompose`） |
| `subject` | `string` | 邮件主题；客户端 `validateCompose` 与 `scripts/laifaxin.py` 均校验 `trim()` 非空；回复／转发场景下客户端 `subjectPrefix` 使用 `Re: ` 与 `Fw: ` 前缀（保留 `Fw:` 拼法并去重）；服务端长度上限**待核** | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.subject`、`composeBody`、`subjectPrefix`、`validateCompose`）；`scripts/laifaxin.py`（`validate_sensitive_body`） |
| `html` | `string` | HTML 正文；客户端 `hasContent` 要求包含非空白文本或带非空 `src` 的 `<img>`；`scripts/laifaxin.py` 拦截 `data:image/` 与 `blob:` 内联图片并校验非空正文；服务端清洗与大小上限**待核** | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.html`、`composeBody`、`hasContent`、`validateCompose`）；`scripts/laifaxin.py`（`validate_sensitive_body`） |
| `single` | `boolean` | 分别发送开关；`true` 表示每个收件人单独成封；服务端与 `cc`/`bcc` 组合行为**待核** | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.single`、`composeBody`） |
| `track` | `boolean` | 邮件打开／点击追踪开关；服务端缺省行为**待核** | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.track`、`composeBody`） |
| `attNormal` | `boolean` | 附件模式标识；客户端 `composeBody` 恒发 `true`；服务端省略或传 `false` 时的行为**待核** | `references/contracts/apps/web/src/api/mail.ts`（`composeBody`） |
| `attIds` | `string[]` | 附件库选取的附件标识数组；契约注记称该数组元素取自 `/mailbox/attachment-options` 响应项的 `value` 字段而非 `id`（OSS 文件 ID），并称误传 `id` 会导致静默无附件（属契约注记口径，非本轮服务端验证）；服务端实际校验与行为**待核** | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.attIds`、`composeBody`、`AttachmentOption`、`listAttachmentOptions`） |
| `attachments` | `{ url: string; name: string; size: number }[]` | 本地直传 OSS 后的普通附件对象数组；前置上传流程为 `/file/get-auth` → 直传 OSS → `/file/save-log`；客户端 `checkUploadFile` 本地校验文件 `< 10MB`（`MAX_UPLOAD_BYTES`）并拦截 `exe/bat/cmd/com/scr/msi/dll/sh` 后缀（属客户端校验规则，非已证实的服务端限制）；服务端文件大小与后缀限制、单封附件数量与总大小上限**待核** | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.attachments`、`composeBody`）；`references/contracts/packages/core/src/upload.ts`（`UploadedFile`、`MAX_UPLOAD_BYTES`、`checkUploadFile`） |
| `readReceipt` | `boolean` | 已读回执开关；契约注记称仅自有邮箱分支写入 SMTP 头，系统通道下发不生效；服务端实测**待核** | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.readReceipt`、`composeBody`） |
| `sendAtOnce` | `boolean` | 立即发送开关；客户端 `composeBody` 按 `d.timeStart == null` 计算（`true` 为立即发送，`false` 为定时发送）；`scripts/laifaxin.py` 校验为布尔型；服务端缺省报错行为**待核** | `references/contracts/apps/web/src/api/mail.ts`（`composeBody`）；`scripts/laifaxin.py`（`validate_sensitive_body`） |
| `timeStart` | `number`（条件键） | 定时发送时间戳（毫秒）；客户端仅在 `timeStart != null` 时下发；上界存在两项口径：契约注记（`mail.ts` L507）称后端要求 `> now + 1s` 且严格 `< now + 90 天`，而前端 `validateSchedule`（`mail.ts` L512–L517，`SCHEDULE_MAX_DAYS = 90`，以 `>` 比较）与随包脚本 `scripts/laifaxin.py`（`validate_sensitive_body` L644，以 `<=` 比较）校验区间均为 `now + 1000 < timeStart <= now + 90 天`（恰好 90 天可通过前端与脚本校验）；契约注记称定时邮件存于草稿箱并以 `status: 9` 标识（属契约口径，本轮未实测）；服务端实际边界校验（含恰好 90 天）与落库行为**待核** | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.timeStart`、`composeBody`、`SCHEDULE_MAX_DAYS`、`validateSchedule`、L507 注记、`status: 9` 注记）；`scripts/laifaxin.py`（`validate_sensitive_body` L641–L645） |
| `senderName` | `string`（条件键） | 本封邮件临时发件人显示名称（可选）；客户端校验与契约注记规则：字符串，`trim()` 后最长 `64` 字符，不含 `\r`/`\n`/`\0`；契约注记称留空或省略时回退账号默认名称、适用于立即发送与定时发送、且定时重排期（传 `id`）未传或传空会清空原值（均属契约／客户端规则，本轮未实测服务端行为，**待核**） | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.senderName`、`composeBody`）；`scripts/laifaxin.py`（`validate_sensitive_body`） |
| `replyTo` | `string`（条件键） | 本封邮件自定义回信地址（可选）；客户端校验（`valid_single_mail_address`）与契约注记规则：单个地址字符串，允许纯邮箱、`<邮箱>`、`显示名 <邮箱>` 或 `"显示名" <邮箱>`，`trim()` 后最长 `320` 字符（显示名最长 `128` 字符，未加引号的显示名不含 `< > " , ; :`），不含 `\r`/`\n`/`\0`，不支持逗号分隔多个地址；契约注记称留空或省略时回退默认回信地址、适用于立即发送／定时发送（重排期未传或传空清空原值）与 `single: true`（均属契约／客户端规则，本轮未实测服务端行为，**待核**） | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.replyTo`、`composeBody`）；`scripts/laifaxin.py`（`validate_sensitive_body`、`valid_single_mail_address`） |
| `priority` | `"1" \| "2" \| "3"`（条件键） | 邮件优先级；客户端仅在非空时下发；契约注记称仅自有邮箱分支写入 SMTP 头，系统通道下发不生效；三档数字与高／中／低映射关系及服务端实测**待核** | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.priority`、`composeBody`） |
| `id` | `string`（条件键） | 草稿或已定时邮件的 `_id`；客户端仅在 `id` 非空时下发（用于由草稿发送或定时邮件重排期）；服务端实测**待核** | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.id`、`composeBody`） |
| `replyId` | `string`（条件键） | 被回复原邮件的 `_id`；客户端 `composeBody` 仅在非空时下发 `replyId`；`ComposeDraft.replyId` 注记称服务端在发送后将原邮件置为 `status: 2`（已回复）；服务端实际回写行为**待核** | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.replyId`、`composeBody`） |
| `forwardId` | `string`（条件键） | 被转发原邮件的 `_id`；客户端仅在非空时下发，对应 `status: 5`（已转发）；契约注记指出后端 `service/mail.ts:2455` 存在 `if (forwardId && isObjectId(replyId))` 误判缺陷，仅转发不回复时原邮件状态更新不生效（该缺陷现况**待核**） | `references/contracts/apps/web/src/api/mail.ts`（`ComposeDraft.forwardId`、`composeBody`） |

返回体口径（契约依据：`references/contracts/apps/web/src/api/mail.ts` 中 `SendTicket`、`sendMail`）：`data` 契约声明为 `{ sendId?: string; id?: string } | undefined`。单账号立即发送样本实测返回 `{ sendId }`（用于后续轮询发送进度）；契约口径称定时发送保存到草稿箱后返回草稿邮件 `id`（本轮未实测，**待核**）。服务端在异常或部分失败时的完整返回体结构继续**待核**。

### `POST /mails/sendmail-status`（发信状态查询）

| 参数名 | 类型与取值 | 说明 | 契约依据 |
| --- | --- | --- | --- |
| `sendId` | `string` | `POST /mails/sendmail-add` 返回的发送批次票据 ID | `references/contracts/apps/web/src/api/mail.ts`（`getSendStatus`）；`scripts/laifaxin.py`（`wait_send`） |

返回体口径（契约依据：`references/contracts/apps/web/src/api/mail.ts` 中 `SendStatus`、`getSendStatus`；随包脚本：`scripts/laifaxin.py` 中 `valid_send_status`、`wait_send`）：前端 `getSendStatus` 以 `Partial<SendStatus> | undefined` 读取原始响应并对缺失字段补齐默认值（`status` 回落 `""`、四项计数回落 `0`、`results` 回落 `[]`）；随包脚本 `valid_send_status` 与 `wait_send` 对返回结构与计数关系作本地校验与轮询判定；单账号单封成功样本实测观察到六键结构，返回 `status="finished"`、`total=1`、`finished=1`、`success=1`、`failed=0`、`results=[{ to: "<user@example.com>", success: true, message: null }]`（地址已脱敏）；该单封成功样本不覆盖进行中与失败场景的计数与明细行为。

| 返回字段 | 类型与取值 | 说明 | 契约依据 |
| --- | --- | --- | --- |
| `status` | `"" \| "running" \| "finished"` | 发送批次状态；契约 `SendStatus` 声明该三值联合（`getSendStatus` 对缺失值回落 `""`）；随包脚本 `valid_send_status`（`scripts/laifaxin.py` L924）接受此三值，`wait_send`（L948–L952）仅将 `"finished"` 判为完成态、其余合法值（`""` 与 `"running"`）判为未完成态；单账号成功样本实测观察到 `"finished"`，未完成态实测**待核** | `references/contracts/apps/web/src/api/mail.ts`（`SendStatus`、`getSendStatus`）；`scripts/laifaxin.py`（`valid_send_status` L924、`wait_send` L948–L952） |
| `total` | `number` | 收件人总数；契约 `SendStatus` 声明为 `number`（`getSendStatus` 缺失回落 `0`）；随包脚本 `valid_send_status`（`scripts/laifaxin.py` L927–L931）校验为正整数（`> 0`）；单账号成功样本实测为 `1` | `references/contracts/apps/web/src/api/mail.ts`（`SendStatus`、`getSendStatus`）；`scripts/laifaxin.py`（`valid_send_status` L927–L931） |
| `finished` | `number` | 已处理数；契约 `SendStatus` 声明为 `number`（`getSendStatus` 缺失回落 `0`）；随包脚本 `valid_send_status`（`scripts/laifaxin.py` L927–L932）校验为非负整数且满足 `finished === success + failed`、`finished <= total`、`status === "finished"` 时 `finished === total`；单账号成功样本实测 `finished = 1`，多收件人进行中与失败场景计数关系**待核** | `references/contracts/apps/web/src/api/mail.ts`（`SendStatus`、`getSendStatus`）；`scripts/laifaxin.py`（`valid_send_status` L927–L932） |
| `success` | `number` | 成功数；契约 `SendStatus` 声明为 `number`（`getSendStatus` 缺失回落 `0`）；随包脚本 `valid_send_status`（`scripts/laifaxin.py` L927、L937）校验为非负整数且等于 `results` 中成功项数；单账号成功样本实测为 `1` | `references/contracts/apps/web/src/api/mail.ts`（`SendStatus`、`getSendStatus`）；`scripts/laifaxin.py`（`valid_send_status` L927、L937） |
| `failed` | `number` | 失败数；契约 `SendStatus` 声明为 `number`（`getSendStatus` 缺失回落 `0`），契约注记强调键名为 `failed` 而非 `fail`；随包脚本 `valid_send_status`（`scripts/laifaxin.py` L927）校验为非负整数；单账号成功样本实测为 `0`，失败场景计数值**待核** | `references/contracts/apps/web/src/api/mail.ts`（`SendStatus.failed`、`getSendStatus`）；`scripts/laifaxin.py`（`valid_send_status` L927） |
| `results` | `{ to: string; success: boolean; message?: string }[]`（契约 `SendStatus` 声明 `message?: string`；脚本 `valid_send_status` 允许 `string \| null`；实测仅观察到 `null`） | 逐收件人发送结果明细数组；契约 `SendStatus` 声明项为 `{ to: string; success: boolean; message?: string }`（`getSendStatus` 对非数组回落 `[]`）；随包脚本 `valid_send_status`（`scripts/laifaxin.py` L933–L937）校验数组长度等于 `finished`、项内 `to` 为字符串、`success` 为布尔、`message` 为 `string \| null` 且成功项数等于 `success`；单账号成功样本实测项为 `{ to: "<user@example.com>", success: true, message: null }`（地址已脱敏，本次实测仅观察到 `message: null`）；失败项 `message` 形态与多收件人结果明细**待核** | `references/contracts/apps/web/src/api/mail.ts`（`SendStatus.results`、`getSendStatus`）；`scripts/laifaxin.py`（`valid_send_status` L933–L937） |

服务端 `sendId` 过期时长、无效 `sendId` 返回形态及超长批次轮询行为**待核**。

### 发件人配置面（`/mailbox/sender-*`，平台托管发信通道账号）

平台托管发信身份（Sender）的主键在读响应中为 `_id`、在写请求中为 `id`；共享域名池哨兵值为 `"public"`，客户端 `isPublicDomain` 将空值与 `"public"` 视为等价（契约依据：`references/contracts/apps/web/src/api/sending.ts` 中 `PUBLIC_DOMAIN`、`isPublicDomain`、`SenderRow`、`SENDER_NAME_RE`、`validateSender`、`SenderItem`、`senderLabel`）。

| 接口路径 | 请求体键与取值 | 返回结构与口径 | 契约依据 |
| --- | --- | --- | --- |
| `POST /mailbox/sender-list` | `current`（`number`）、`pageSize`（`number`）、`filter`（`{ keyword?: string }`，无关键词传 `{}`）、`sort`（`Record<string, 1 \| -1>`，客户端默认 `{ create_time: -1 }`） | 分页信封 `data: { list, total, current }`；客户端 `listSenderRows` 以原始字典（`Record<string, unknown>`）读取列表行，再经 `toSenderRow` 归一化为 `SenderRow`（映射读取键含 `_id`→归一主键 `id`、`name`（`@` 前本地部分，创建后不可改）、`fromName`（发件人显示名，唯一创建后可改字段）、`domain`（缺失时客户端回落 `"public"`）、`userid`、`create_time`）；单账号实测观察到原始行字段含 `_id`、`domain: "public"`、`name`、`fromName`、`status`（契约另读取字段不因本次记录未列出而断言不存在）；`pageSize` 上限与排序白名单**待核** | `references/contracts/apps/web/src/api/sending.ts`（`ListQuery`、`DEFAULT_SORT`、`SenderRow`、`toSenderRow`、`listSenderRows`） |
| `POST /mailbox/sender-domains` | `{}`（空对象） | `string[]` 可选域名白名单（纯域名字符串数组，不带状态或验证信息）；单账号本轮实测返回 `[]`，未观察到 `"public"`；其他账号或自配域名配置下是否包含 `"public"` 及返回元素格式仍**待核** | `references/contracts/apps/web/src/api/sending.ts`（`listSenderDomains`） |
| `POST /mailbox/sender-check` | `name`（`string`，本地部分）、`domain`（`string`，域名或 `"public"`） | 重名校验；契约注记称 `success === false` 时 `message` 为冲突错误文案；`data` 形态与正则校验边界**待核** | `references/contracts/apps/web/src/api/sending.ts`（`checkSenderName`） |
| `POST /mailbox/sender-add` | `name`（`string`，客户端 `trim()` 且校验匹配 `/^[a-z0-9]+(?:\.[a-z0-9]+)*$/i`）、`fromName`（`string`，客户端 `trim()` 非空）、`domain`（`string`） | 响应 `unknown`；服务端是否返回新建 `_id`、配额上限及 `name` 长度限制**待核** | `references/contracts/apps/web/src/api/sending.ts`（`addSender`、`SENDER_NAME_RE`、`validateSender`） |
| `POST /mailbox/sender-save` | `id`（`string`，取自列表 `_id`）、`fromName`（`string`，客户端 `trim()` 非空） | 响应 `unknown`；契约注记称后端仅收 `fromName`，`name` 与 `domain` 创建后不可改、传入亦会被后端丢弃；服务端实测**待核** | `references/contracts/apps/web/src/api/sending.ts`（`saveSender`） |
| `POST /mailbox/sender-items` | `{}`（空对象） | `SenderItem[]` 精简下拉清单，元素含 `_id?`、`name?`、`fromName?`、`domain?`；客户端 `senderLabel` 在公域拼 `${name}(${fromName})`、自域拼 `${name}@${domain}(${fromName})`；单账号实测三行均观察到 `_id`、`name`、`fromName`、`domain` 四键；「该接口不返回完整 `sender` 标识」属契约与随包文档 `references/workflows.md` 口径，仅凭本次三行样本不能证明所有情况下均不返回完整 `sender`，完整字段全集与其余场景仍**待核** | `references/contracts/apps/web/src/api/sending.ts`（`SenderItem`、`listSenders`、`senderLabel`） |

### 邮箱账号配置面（`/mails/accounts-*` 与 `/mails/account-assign`，自有 IMAP/SMTP 个人邮箱）

自有邮箱账号主键在服务端接口中统一为 `maid`（客户端 `toMailRow` 将原始字典中的 `maid` 归一为 `MailAccountRow.id`）。连接状态在不同接口与层次存在四类口径：（1）账号列表归一化枚举（`sending.ts` `MailStatus`）：`"success" | "error" | "failed" | "unknown"`，转换函数 `mailStatus` 亦接受布尔输入（`true`→`"success"`、`false`→`"error"`）并将其他值归一为 `"unknown"`；（2）连接检测与新增失败结果（`sending.ts` `MailVerifyResult`）：`re_status?: boolean`、`se_status?: boolean`；（3）账号目录树节点（`POST /mails/accounts-list` 的 `MailNode.status`）：后端状态字符串（契约注记称可为 `"success"` / `"failed"` / `"unkown"`）；（4）保存接口显式写入值（`POST /mails/accounts-save`）：客户端写入 `"success"` 或 `"unkown"`（拼写少一个 `n`）（契约依据：`references/contracts/apps/web/src/api/sending.ts` 文件头注记、`MailStatus`、`mailStatus`、`MailVerifyResult`、`saveMailAccount`；`references/contracts/packages/core/src/mail.ts` 中 `MailNode.status` 注记）。

| 接口路径 | 请求体键与取值 | 返回结构与口径 | 契约依据 |
| --- | --- | --- | --- |
| `POST /mails/accounts-list` | `owners`（`string[]`，缺省 `[]`） | 返回 `MailNode[]` 账号与目录树；账号层 `parent === "/"`、`boxName` 为邮箱地址、`maid === "system"` 代表平台系统账号、`status` 为收信连接状态字符串（后端可能返回 `"success"` / `"failed"` / `"unkown"`，其中 `"unkown"` 少一个 `n`）；目录层 `parent` 为父目录 `boxName`、`children` 为子节点数组；单账号实测观察到系统节点 `maid="system"`、`status="success"`；自有邮箱节点形态与服务端 `owners` 权限边界**待核** | `references/contracts/packages/api-client/src/mail.ts`（`createMailApi.listMailAccounts`）；`references/contracts/packages/core/src/mail.ts`（`MailNode`、`isAccountBroken`） |
| `POST /mails/accounts-show` | `current`（`number`）、`pageSize`（`number`）、`filter`（`{ keyword?: string }`，无关键词传 `{}`）、`sort`（`Record<string, 1 \| -1>`，默认 `{ create_time: -1 }`） | **特殊分页信封**：`total`、`current` 位于信封顶层、与 `data`（行数组）平级（非 `data.list`），单账号实测仅观察到该平级信封及空数组 `data: []`（前述非空系统节点实测样本属于 `/mails/accounts-list`）；客户端 `listMailAccountRows` 以原始字典（`Record<string, unknown>[]`）读取行并经 `toMailRow` 归一为 `MailAccountRow`（映射读取键含 `maid`→归一主键 `id`、`mail_acc`、`mail_addr`（契约注记称是否返回待后端确认，缺失时客户端回落 `mail_acc`）、`mail_name`、`re_status`、`se_status`（均经 `mailStatus` 归一为 `MailStatus`）、`totalSize`（占用字节数）、`userid`（归属人）、`creator`、`create_time`）；空列表不能验证账号行字段及 `mail_addr` 是否返回，行字段、`pageSize` 上限与 `filter.keyword` 匹配字段仍**待核** | `references/contracts/apps/web/src/api/sending.ts`（`MailAccountRow`、`MailStatus`、`mailStatus`、`toMailRow`、`listMailAccountRows`） |
| `POST /mails/accounts-config` | `maid`（`string`） | 客户端 `loadMailAccount` 以原始字典读取单个账号配置键并应用回落规则：必填 `mail_addr`（缺失抛错），其余读取键为 `mail_pass`（缺失时 `savedCredential` 留 `undefined`，历史注记仅提及旧项目曾回填加密占位串）、`mail_acc`、`mail_name`、`re_sync`（缺省 `true`）、`re_time`（缺省回落 `defaultSyncTime()`）、`re_server`、`re_port`（缺省 `993`）、`re_ssl`（缺省 `true`）、`se_server`、`se_port`（缺省 `465`）、`se_ssl`（缺省 `true`）；契约注记明确该接口**不返回** `re_proto`、`se_proto`、`maid`；服务端是否返回凭据、凭据表示形式及完整返回键仍**待核** | `references/contracts/apps/web/src/api/sending.ts`（`loadMailAccount`、`MailAccountDraft`、`emptyMailAccount`） |
| `POST /mails/accounts-poste-config` | `email`（`string`） | 契约 `PosteConfig` 声明可选键：`authType?: string`（客户端 `authTypeOf` 归一为 `AuthType`：`"appSpecific" \| "authCode" \| "password"`）、`authUrl?`、`mail_addr?`、`re_server?`、`re_port?`、`re_ssl?`、`se_server?`、`se_port?`、`se_ssl?`；`probeMailConfig` 在缺失数据时回落返回 `{}`（契约注记称未识别服务商时 `data` 可为 `{}`）；`isMicrosoftHost` 客户端按 `/office365\|outlook/i` 识别微软主机，契约注记称微软邮箱后端暂不支持（属注记级证据）；服务端实测与实际限制**待核** | `references/contracts/apps/web/src/api/sending.ts`（`PosteConfig`、`AuthType`、`authTypeOf`、`probeMailConfig`、`hasServerConfig`、`isMicrosoftHost`） |
| `POST /mails/accounts-add` | 公共 12 键：`mail_addr`、`mail_acc`、`re_sync`（`boolean`）、`re_time`（毫秒时间戳，客户端默认三个月前）、`re_proto`（恒 `"imap"`）、`re_server`、`re_port`（`1`–`65535` 整数，SSL 默认 `993`／明文 `143`）、`re_ssl`（`boolean`）、`se_proto`（恒 `"smtp"`）、`se_server`、`se_port`（SSL 默认 `465`／明文 `25`）、`se_ssl`（`boolean`）；叠加 `mail_pass`（客户端校验长度 `>= 2`）、`mail_name`（客户端按 `mail_addr` 的 `@` 前缀生成）、`skip_error`（`boolean`，默认 `false`） | 契约声明响应为 `MailVerifyResult \| undefined`（`{ check?, re_status?: boolean, se_status?: boolean, re_error?, se_error?, message? }`），客户端 `addMailAccount` 在缺失数据时回落返回 `{}`（服务端是否返回空对象**待核**）；契约注记称新增时连接失败位于 `success: false` 响应的 `data` 内（含 `re_status: false` 或 `se_status: false`），而配额／权限错误仍作常规错误抛出；`check` 字段语义与 `skip_error: true` 行为**待核** | `references/contracts/apps/web/src/api/sending.ts`（`MAIL_PORTS`、`defaultSyncTime`、`mailAccountBody`、`MailVerifyResult`、`addMailAccount`、`validateMailAccount`） |
| `POST /mails/accounts-check` | 同 `mailAccountBody(d, { verify: false })`：上述 12 个公共键叠加 `mail_pass`（`mailAccountBody` 仅在存在新输入或已加载 `savedCredential` 时组入该键，`saveMailAccount` 在发起检测或保存前校验其存在，属**客户端调用前必需**）、`verify: false`、`maid`、`mail_name` | 客户端以 `MailVerifyResult \| undefined` 读取（`re_status?: boolean`、`se_status?: boolean`、`re_error?`、`se_error?`）；任一检测状态明确为 `false` 时回传检测结果，其余未达两项均为 `true` 的情况由客户端抛出（`sending.ts` L290–L294）；客户端在 `saveMailAccount(..., verify = true)` 保存前先调此接口并要求两项均为 `true`；服务端凭据校验、不传 `maid` 或新增前直调行为**待核** | `references/contracts/apps/web/src/api/sending.ts`（`mailAccountBody`、`MailVerifyResult`、`saveMailAccount`） |
| `POST /mails/accounts-save` | 上述 `mailAccountBody(d, { verify: false })` 全键（含 `maid`、`mail_name`、`mail_pass`（客户端调用前必需）、`verify: false`），叠加 `re_status`（`"success"` 或 `"unkown"`，`"unkown"` 的拼写少一个 `n`）、`se_status`（`"success"` 或 `"unkown"`）、`re_error`（`""`）、`se_error`（`""`） | 契约注记称旧 `verify: true` 分支仅拦截「收发两项均失败」、单项失败仍会写入正常，故新客户端改由 `accounts-check` 预检后以 `verify: false` 提交并显式写入状态；契约声明响应为 `MailVerifyResult \| undefined`，客户端 `saveMailAccount` 在缺失数据时回落返回 `{}`（服务端是否返回空对象与实际响应结构**待核**） | `references/contracts/apps/web/src/api/sending.ts`（`mailAccountBody`、`saveMailAccount`） |
| `POST /mails/accounts-delete` | `maid`（`string`） | 响应 `unknown`；删除后已同步历史邮件的保留／清理行为**待核** | `references/contracts/apps/web/src/api/sending.ts`（`deleteMailAccount`） |
| `POST /mails/account-assign`（路径差异注记） | `maid`（`string`）、`owner`（`string`，目标归属人 `userid`；契约注记称列表展示读 `userid`、提交键名为 `owner`） | **路径核对与实测**：包内契约快照实际声明路径为单数 `/mails/account-assign`；单数路径 `/mails/account-assign` 空体请求实测返回 HTTP 422（`"maid" is required`），表明请求到达服务端参数校验；复数路径 `/mails/accounts-assign` 在本次测试条件下返回 HTTP 404，未表现为单数路径的等价入口；有效分配、权限校验与成功返回体结构仍**待核** | `references/contracts/apps/web/src/api/sending.ts`（`assignMailAccount`） |

### 证据状态

- **实测已核**：`POST /mails/sendmail-add` 系统通道（`maid="system"`、`sender` 取 `sender-list` 行 `name` 占位 `"<sender-list.name>"`（发信身份已脱敏）、`sendAtOnce=true`）中，`to` 传裸地址被拒（提示「发送对象地址格式错误」）、传 `"<user@example.com>"`（地址已脱敏）成功并返回 `{ sendId }`；`POST /mails/sendmail-status` 轮询返回六键结构（`status="finished"`、`total=finished=success=1`、`failed=0`、`results=[{ to: "<user@example.com>", success: true, message: null }]`，地址已脱敏，本次实测仅观察到 `message: null`）；`POST /mailbox/sender-list` 原始行含 `_id`/`domain="public"`/`name`/`fromName`/`status`；`POST /mailbox/sender-domains` 本账号返回 `[]`；`POST /mailbox/sender-items` 三行均含 `_id`/`name`/`fromName`/`domain`；`POST /mails/accounts-list` 观察到系统节点 `maid="system"`、`status="success"`；`POST /mails/accounts-show` 观察到 `total`/`current` 与 `data` 平级信封且 `data=[]`；`POST /mails/account-assign` 空体返回 422（`"maid" is required`），复数 `/mails/accounts-assign` 在本次测试条件下返回 HTTP 404（出处：发布线实测记录；仅限单账号单样本观察，不外推为全通道或全场景定论）。
- **契约有据**：`POST /mails/sendmail-add` 21 键请求体结构（含条件键、`attIds` 取 `value` 非 `id` 注记、客户端上传校验 `< 10MB` 与拦截后缀、`senderName`/`replyTo` 格式与定时重排期清空规则、`mail.ts` L507 严格 `< now + 90 天` 注记与前端 `validateSchedule`／脚本 `validate_sensitive_body` 接受恰好 90 天两口径、`status: 9` 注记、`replyId` 下发与服务端回写 `status: 2` 注记、`forwardId` 后端校验缺陷注记）、`POST /mails/sendmail-status` 请求键与 6 键返回体（`SendStatus` 声明、`getSendStatus` `Partial` 补齐、`failed` 非 `fail`、脚本 `valid_send_status`／`wait_send` 计数与未完成态判定）、`/mailbox/sender-*` 6 个接口请求体与原始读取键→`SenderRow.id` 归一口径、`/mails/accounts-*` 与单数路径 `/mails/account-assign` 的请求体、分页信封差异（`accounts-show` 顶层 `total`）、四类状态表示区分及客户端回落规则（出处：`references/contracts/apps/web/src/api/mail.ts`；`references/contracts/apps/web/src/api/sending.ts`；`references/contracts/packages/api-client/src/mail.ts`；`references/contracts/packages/core/src/mail.ts`；`references/contracts/packages/core/src/upload.ts`；`scripts/laifaxin.py`）。
- **实测待核**：其余未直调接口（`/mailbox/sender-check`/`sender-add`/`sender-save`、`/mails/accounts-config`/`accounts-poste-config`/`accounts-add`/`accounts-check`/`accounts-save`/`accounts-delete`）的服务端实际校验、错误码与返回体形态；已观察接口未覆盖的参数、边界、错误与部分失败场景（`sendmail-add` 系统通道与自有邮箱双通道差异、其他 `to`/`cc`/`bcc` 地址与显示名格式、其他 `sender` 身份格式、定时发送返回草稿 `id`、国内邮箱禁发边界、收件人／附件上限及 `forwardId` 缺陷现况；`sendmail-status` 未完成态／失败态与 `sendId` 有效期；`sender-domains` 其他账号是否含 `"public"`、`sender-items` 其他场景字段全集；`accounts-show` 非空账号行字段与 `mail_addr` 实际返回情况；`account-assign` 有效分配、权限与成功返回体）。

## 第九章 邮箱验证（`POST /contacts/contacts/verify` 与验证结果口径）

### `POST /contacts/contacts/verify`（联系人邮箱批量验证）

该接口为异步批量写接口，采用客户管理通用批量信封 `BaseParams`，契约声明提交后返回后台任务 ID `{ backendId?: string }`；`verifyContacts` 契约注记（`references/contracts/packages/api-client/src/crm.ts` L114）称额度不足时返回 `success: false` 与错误 `code`（属契约注记口径，服务端实际响应与错误码**待核**）（契约依据：`references/contracts/packages/api-client/src/crm.ts` 中 `verifyContacts`，经 `references/contracts/apps/web/src/api/crm.ts` 导出；`references/contracts/packages/core/src/crm.ts` 中 `BaseParams`、`SelectOption`、`baseParams`、`FRONT_MAX`、`verifyCost`）。单账号实测以 `selectOption: "current"`、`selectKeys: ["<联系人 cid>"]` 提交返回 `{ backendId }`，随后该联系人读回 `verify_status: "valid"` 且 `verify_time` 更新；其余范围模式、批量上限、额度不足错误码、异常返回体与实际扣费规则仍**待核**。

| 参数名 | 类型与取值 | 说明 | 契约依据 |
| --- | --- | --- | --- |
| `selectOption` | `"current" \| "front" \| "all"` | 批量作用范围（`core/crm.ts` `SelectOption`／`BaseParams` 契约语义）：`"current"` 按 `selectKeys` 勾选联系人作用（本轮实测仅覆盖 `"current"` 单联系人样本）；`"front"` 按 `filters`/`keyword`/`logic` 取前 `selectTotal` 条（客户端上限常量 `FRONT_MAX = 10000`）；`"all"` 按筛选条件全量作用；本轮未实测 `"front"`/`"all"` 两类请求，服务端上限与边界行为仍**待核** | `references/contracts/packages/core/src/crm.ts`（`SelectOption`、`BaseParams`、`FRONT_MAX`） |
| `selectAll` | `boolean` | 客户端 `baseParams()` 恒填 `false`（实际范围由 `selectOption` 控制）；服务端对 `selectAll` 的读取行为**待核** | `references/contracts/packages/core/src/crm.ts`（`BaseParams`、`baseParams`） |
| `selectKeys` | `string[]` | 正常联系人列表勾选的业务主键 `cid` 数组（非行主键 `_id`）；单账号实测传 `["<联系人 cid>"]` 提交成功；`selectOption` 为 `"front"` 或 `"all"` 时其长度与 `selectTotal` 可不相等；服务端误传 `_id` 行为**待核** | `references/contracts/packages/core/src/crm.ts`（文件头主键注记、`SelectionState`、`BaseParams`、`ContactRow`） |
| `selectTotal` | `number` | 作用条数（`"front"` 模式下用于取前 N 条） | `references/contracts/packages/core/src/crm.ts`（`BaseParams`、`clampFrontCount`） |
| `selectSort` | `Record<string, 1 \| -1>` | 批量排序对象（客户端与 `sort` 取同值，用于 `"front"` 取前 N 条的排序一致） | `references/contracts/packages/core/src/crm.ts`（`BaseParams`、`baseParams`） |
| `filters` | `FilterCondition[]` | 高级筛选条件数组（结构同第一章 `FilterCondition`）；按 `core/crm.ts` `SelectOption`／`BaseParams` 契约语义，`"front"` / `"all"` 范围下后端据此重跑筛选（本轮未实测两类请求，**待核**） | `references/contracts/packages/core/src/crm.ts`（`BaseParams`、`FilterCondition`） |
| `keyword` | `string` | 列表关键词 | `references/contracts/packages/core/src/crm.ts`（`BaseParams`） |
| `logic` | `"and" \| "or"` | 多条 `filters` 的组合逻辑 | `references/contracts/packages/core/src/crm.ts`（`BaseParams`、`Logic`） |
| `sort` | `Record<string, 1 \| -1>` | 列表排序对象 | `references/contracts/packages/core/src/crm.ts`（`BaseParams`） |

批量与计费／轮询口径（契约依据：`references/contracts/packages/core/src/crm.ts` 中 `verifyCost`；`references/contracts/apps/web/src/api/hooks.ts` L559、L570–L571）：

- **计费试算口径**：契约函数 `verifyCost(count, freeLeft)` 记述客户端／旧项目试算规则为 `freeLeft >= count ? 0 : Math.floor(count / 10)`——免费额度足以覆盖整批时为 `0` 点，不足时按整批总数计算 `floor(count / 10)` 而非仅计超出免费额度的差值；本轮未审计账号余额，服务端现行实际扣点数、重复验证是否免扣、额度不足错误码与批量上限均未由本次成功请求证明，仍**待核**。
- **异步入队与轮询口径**：单账号单联系人实测观察到提交返回 `{ backendId }`、随后该联系人读回 `verify_status: "valid"` 且 `verify_time` 更新；入队后先置为 `"waiting"` 中间态及客户端轮询机制（列表存在 `verify_status === "waiting"` 行时每 `15` 秒刷新、详情页每 `5` 秒刷新直至状态脱离 `"waiting"`）仍属契约与客户端口径，本轮记录未观察到 `"waiting"` 中间态，亦未验证单批验证耗时上限与任务失败回写状态，相关行为仍**待核**。

### 验证结果取值全集与可发性口径

包内契约在 `VerifyStatus` 中声明 `verify_status` 的 6 种取值全集为：`'valid' | 'invalid' | 'unkown' | 'full' | 'waiting' | ''`（本轮实测仅验证观察到其中 `"valid"` 一项；契约依据：`references/contracts/packages/core/src/crm.ts` 文件头注记、`VerifyStatus`、`ContactRow.verify_status`，经 `references/contracts/apps/web/src/api/crm.ts` 导出；`references/contracts/apps/web/src/data/sentinels.ts` 中 `UNKNOWN`、`isUnknown`；`references/contracts/apps/web/src/api/marketing.ts` 中 `SEQ_CONTACT_VERIFY`、`SeqRules.notSentInvalid`）。

**拼写口径**：本地哨兵常量 `UNKNOWN = 'unkown'`（`references/contracts/apps/web/src/data/sentinels.ts` L14）与 `isUnknown` 实现（L17，对空串、`undefined`、`null` 或 `'unkown'` 返回真）均使用少一个 `n` 的 **`unkown`**，误拼为 `unknown` 不匹配该客户端判等；`sentinels.ts` L8–L12、`core/crm.ts` L16、L476–L477、L574–L575 与 `prospect.ts` L9 注记称前端、后端与数据库三方一致使用 `unkown`（属注记级口径，服务端过滤实际表现**待核**）。

**定版业务口径**：**只有 `invalid` 不发，`unkown` 可发**（来源：已定版业务口径）。本轮单账号实测仅观察到验证回写 `"valid"`，未测试各发信通道对上述状态的实际放行或拦截；包内契约快照未包含服务端逐状态放行矩阵，仅提供跟进计划选项与联系人保存筛选两处间接线索，各通道逐状态执行与 `"full"` 含义仍**待核**。

| `verify_status` 取值 | 契约中的含义与出处 | 契约可发性依据与待核状态 |
| --- | --- | --- |
| `"valid"` | 有效邮箱（契约 `core/crm.ts` `VerifyStatus` 6 值全集之一，本轮单联系人验证实测观察到 `"valid"`；契约依据：`references/contracts/packages/core/src/crm.ts` 中 `VerifyStatus`、`COST_VALID`、`SaveContactsForm.contactVerifyStatus`；`references/contracts/apps/web/src/api/marketing.ts` 中 `SEQ_CONTACT_VERIFY`） | 本轮验证结果观察到 `"valid"`，未测试发信放行；契约未声明针对该状态的发信拦截，单发／群发／跟进计划各发信通道实际可发性仍**待核** |
| `"invalid"` | 无效邮箱（契约依据：`references/contracts/packages/core/src/crm.ts` 中 `VerifyStatus`；`references/contracts/apps/web/src/api/marketing.ts` 中 `SEQ_CONTACT_VERIFY`、`SeqRules.notSentInvalid`） | 已定版业务口径为「只有 `invalid` 不发，`unkown` 可发」；契约仅提供间接线索：跟进计划选项 `SeqRules.notSentInvalid?: boolean` 注记为「不发给无效邮箱」（`references/contracts/apps/web/src/api/marketing.ts` L743–L744），联系人保存筛选 `SaveContactsForm.contactVerifyStatus` 仅提供 `'valid' \| 'unkown'` 不含 `'invalid'`（`references/contracts/packages/core/src/crm.ts` L575）；单发 `/mails/sendmail-add`、群发或跟进计划关闭 `notSentInvalid` 时服务端是否强制拦截 `"invalid"` 在契约中无据，**待核** |
| `"unkown"` | 未知／未明确判定的邮箱状态（拼写少一个 `n`；`sentinels.ts` L14 声明 `UNKNOWN = 'unkown'`、L17 `isUnknown` 将空串、`undefined`、`null` 与 `"unkown"` 归类为未知；`core/crm.ts` `SaveContactsForm.contactVerifyStatus` 联系人保存筛选允许勾选 `'unkown'`） | 已定版业务口径为「只有 `invalid` 不发，`unkown` 可发」；契约中 `SeqRules` 未声明针对 `"unkown"` 的禁发开关及 `contactVerifyStatus` 允许 `'unkown'` 仅属间接线索，契约快照**未包含**服务端单发／群发／跟进计划放行 `"unkown"` 的显式代码依据，服务端各通道实际放行及 `aiGuard` 联动行为**待核** |
| `"full"` | 出现在 `core/crm.ts` `VerifyStatus` 类型联合中（L477），未出现在 `SEQ_CONTACT_VERIFY`（`marketing.ts` L841）；包内契约未对 `"full"` 的具体业务语义作注释说明（具体含义**待核**） | 契约无据，可发性与服务端是否归入可发或拦截**待核** |
| `"waiting"` | 验证任务已入队、等待验证结果返回（契约依据：`references/contracts/packages/core/src/crm.ts` L477；`references/contracts/apps/web/src/api/hooks.ts` L559、L570–L571；`references/contracts/apps/web/src/api/marketing.ts` L841） | 契约无据，验证进行中发起单发／群发／跟进计划时服务端是否放行或跳过**待核** |
| `""`（空串） | 未验证／空值；客户端 `sentinels.ts` L17 `isUnknown()` 将空串、`undefined`、`null` 与 `"unkown"` 同归类为未知（仅说明客户端分类；契约依据：`references/contracts/packages/core/src/crm.ts` L477；`references/contracts/apps/web/src/data/sentinels.ts` L14、L17；`references/contracts/apps/web/src/api/marketing.ts` L841） | 契约无据，服务端发信链路是否与 `"unkown"` 同等待遇放行**待核** |

### 证据状态

- **实测已核**：单账号以 `selectOption: "current"`、`selectKeys: ["<联系人 cid>"]` 调用 `POST /contacts/contacts/verify` 返回 `{ backendId }`，随后该联系人读回 `verify_status: "valid"` 且 `verify_time` 更新（出处：发布线实测记录；单联系人样本不覆盖 `"waiting"` 中间态、其余 5 种状态、发信放行、任务耗时／失败回写、批量上限及扣费规则）。
- **契约有据**：`POST /contacts/contacts/verify` 请求体 `BaseParams` 9 键（`selectKeys` 使用 `cid`、`SelectOption`／`BaseParams` 筛选语义）、异步返回 `{ backendId?: string }` 及 `verifyContacts`（`packages/api-client/src/crm.ts` L114）额度不足注记、客户端／旧项目计费试算 `verifyCost` 与 `"waiting"` 轮询机制、`core/crm.ts` `VerifyStatus` 6 值全集（含 `"unkown"` 拼写）、`sentinels.ts` `UNKNOWN`（L14）与 `isUnknown`（L17）客户端归类及 `SeqRules.notSentInvalid`／`SaveContactsForm.contactVerifyStatus` 两处间接线索（出处：`references/contracts/packages/api-client/src/crm.ts`；`references/contracts/packages/core/src/crm.ts`；`references/contracts/apps/web/src/api/crm.ts`；`references/contracts/apps/web/src/data/sentinels.ts`；`references/contracts/apps/web/src/api/hooks.ts`；`references/contracts/apps/web/src/api/marketing.ts`）。
- **实测待核**：`POST /contacts/contacts/verify` 服务端批量上限、额度不足错误码、实际扣点数与重复验证是否免扣；`"waiting"` 中间态、任务耗时上限与失败回写状态；`"full"` 的确切业务语义；单发／群发／跟进计划服务端对 `"valid"` / `"invalid"` / `"unkown"` / `"full"` / `"waiting"` / `""` 六种状态逐项的可发性判定矩阵（含「只有 `invalid` 不发、`unkown` 可发」的服务端执行）。

## 第十章 联系人新建（新建／保存与文件导入）

本章覆盖单条联系人新建／保存、单条与批量公司新建／保存，以及联系人文件导入预览与提交 7 个接口。其中 `POST /contacts/contact/add`、`POST /contacts/contacts/import-file`、`POST /contacts/contacts/import-save`（及配套进度查询 `POST /contacts/contacts/import-status`）已有单账号样本实测观察；其余 4 个目标接口及未覆盖的必填键全集、重复处理策略、错误码与边界行为仍**待核**。

### 主键与字段命名差异口径

包内契约在客户管理模块标注了多套主键与别名差异（契约依据：`references/contracts/packages/core/src/crm.ts` 文件头主键注记；`references/contracts/packages/core/src/crm-company.ts` 中 `companyFields`）：

- **联系人主键**：行主键为 `_id`，业务主键为 `cid`；正常联系人单条保存（`/contacts/contact/save`）使用 `cid`，回收站恢复使用 `_id`。
- **公司主键**：行主键为 `_id`，但单条公司保存（`/contacts/company/save`）与单条详情（`/contacts/company-info`）的请求参数名为 `id`（非 `_id`）。
- **公司新建／导入字段名**：契约注记称列表的历史别名 `name` 与 `country_code` 不适用于公司新建（`/contacts/company/add`）与文件导入接口，客户端经 `companyFields` 映射为 `orgName` 与 `countryCode`（`references/contracts/packages/core/src/crm-company.ts` L3–L17；服务端实测**待核**）。
- **导入任务主键**：导入预览与提交使用全小写 `iid`（非 `id` 或 `_id`）。

### 单条与批量新建／保存接口

| 接口路径 | 请求体与必填键口径 | 重复处理与返回体口径 | 契约依据 |
| --- | --- | --- | --- |
| `POST /contacts/contact/add` | 透传 `Record<string, unknown>` 动态表单对象；可配置创建字段列表由 `POST /fields/field-index-list`（`{ belongTo: "contacts", saveType: "create" }`）获取；`findContactByEmail` 注记表明 `email` 为唯一精确反查键，但契约未在 `createContact` 中静态声明必填键集合；单账号实测提交 `{ email, first_name }` 成功（服务端完整必填键列表与格式校验仍**待核**） | 契约注记称旧新建接口不返回 `cid`，契约客户端方法为新建后经 `POST /contacts/contacts/show` 以 `email` 的 `eq` 条件（`pageSize: 10`）精确反查 `cid`；单账号实测提交 `{ email, first_name }` 返回 `{ success: true }`、无 `data`（支持本次响应未返回 `cid`，单样本不能证明所有成功响应均不含 `cid`），本轮实际经 `POST /contacts/people-search` 以邮箱反查获得 `cid`（测试联系人已清理）；重复 `email` 提交时服务端是报错拒绝、静默忽略抑或更新原记录仍**待核** | `references/contracts/packages/api-client/src/crm-contact.ts`（`createContact`、`findContactByEmail`、`getContactCreateFields`，经 `references/contracts/apps/web/src/api/crm-contact.ts` 导出） |
| `POST /contacts/contact/save` | 必填业务主键 `cid`（`string`，非 `_id`）叠加待更新字段键值（支持单字段 `{ cid, [dataIndex]: value }` 或一次多字段 `Record<string, unknown> & { cid: string }`）；可更新字段白名单与只读字段边界**待核** | 契约注记称成功响应不带更新后的联系人资料（`unknown`）；修改 `email` 与现有联系人冲突时的服务端处理**待核** | `references/contracts/packages/api-client/src/crm-contact.ts`（`saveContact`，经 `references/contracts/apps/web/src/api/crm-contact.ts` 导出）；`references/contracts/packages/api-client/src/crm.ts`（`saveContactField`） |
| `POST /contacts/company/add` | 客户端 `companyCreateBody` 校验 `orgName`（`trim()` 后非空且长度 `<= 1024`）为必填键；`domain` 经 `companyDomain` 归一化为小写裸域名（允许粘贴 `http(s)://` 官网地址，空串合法，非空为无账号密码的合法域名）；`countryCode` 命中国家表时同时写入 `countryCode`（ISO alpha-2）与 `company_country`（英文名）；其余创建字段由 `POST /fields/field-index-list`（`{ belongTo: "company", saveType: "create" }`）获取（经 `companyFields` 将 `name`→`orgName`、`country_code`→`countryCode`）；上述字段别名转换与服务端必填校验属契约口径，未由联系人导入实测覆盖，仍**待核** | 契约声明返回类型为 `CompanyRow \| undefined`；服务端是否实际返回新建公司 `_id`、以及同名 `orgName` 或同 `domain` 重复新建时的去重／覆盖／报错策略在契约中无据，**待核** | `references/contracts/packages/api-client/src/crm-company.ts`（`createCompany`、`getCompanyCreateFields`）；`references/contracts/packages/core/src/crm-company.ts`（`companyFields`、`companyCreateBody`）；`references/contracts/apps/web/src/api/crm-company.ts`（`companyDomain`、`companyCreateBody`、`createCompany`） |
| `POST /contacts/company/save` | 必填键 `id`（`string`，即客户公司 `_id`，参数名非 `_id`）叠加待更新字段键值（如 `saveCompanyTags` 发送 `{ id, tags }`）；可更新字段范围与自定义字段写入口径**待核** | 契约注记称后端仅返回 `success`，不返回更新后的公司记录（`unknown`）；修改 `orgName`/`domain` 触发重复时的行为**待核** | `references/contracts/packages/api-client/src/crm-company.ts`（`saveCrmCompany`，经 `references/contracts/apps/web/src/api/crm-company.ts` 导出）；`references/contracts/apps/web/src/api/company-detail.ts`（`saveCompanyTags`） |
| `POST /contacts/companies/save` | 批量修改公司字段（区别于单条 `/contacts/company/save`）；请求体为客户管理通用 `BaseParams`（`selectAll`、`selectKeys`（公司 `_id` 数组）、`selectSort`、`selectTotal`、`selectOption`、`filters`、`keyword`、`logic`、`sort`）叠加 3 个变更键：`changeField`（`string`，目标字段 `dataIndex`）、`changeType`（`"renew" \| "renull"`，更新或置空）、`changeValue?`（`unknown`，`changeType === "renew"` 时的新值） | 契约声明异步后台任务接口返回 `{ backendId?: string }`；`changeField` 白名单、`changeType === "renull"` 时是否忽略 `changeValue` 及并发修改行为**待核** | `references/contracts/packages/api-client/src/crm.ts`（`modifyCompanies`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`BaseParams`、`SelectionState`） |

### 文件导入接口（`POST /contacts/contacts/import-file` 与 `POST /contacts/contacts/import-save`）

联系人导入走 `/contacts/contacts/import-file` 与 `/contacts/contacts/import-save`；公司导入改走通用路径 `/file/import-file`（附 `dataType: "company"`）与 `/file/import-save`（附 `dataType: "company"` 与 `updateByFields`）（契约依据：`references/contracts/apps/web/src/api/crm-import.ts` L35–L47、L137–L187）。

#### 导入文件上传与预览：`POST /contacts/contacts/import-file`

客户端先上传并登记文件，预览接口提交由 `UploadedFile` 展开的对象；前置三段式上传流程为：（1）`POST /file/get-auth` 获取阿里云 STS 临时凭证；（2）直传 OSS；（3）`POST /file/save-log` 登记并获得 `UploadedFile` 对象（客户端 `checkUploadFile` 本地校验文件体积 `< 10MB`（`MAX_UPLOAD_BYTES`）并拦截 `exe/bat/cmd/com/scr/msi/dll/sh` 后缀，属客户端校验规则而非已实测的服务端硬限制），再将该对象展开透传给 `POST /contacts/contacts/import-file`；单账号实测 CSV 文件经三段式上传并提交 `UploadedFile` 成功，直接提交文件二进制本体的服务端处理无实测记录（**待核**）（契约依据：`references/contracts/packages/core/src/upload.ts` 中 `UploadKind`、`UploadAuth`、`UploadedFile`、`MAX_UPLOAD_BYTES`、`checkUploadFile`；`references/contracts/apps/web/src/api/crm-import.ts` 中 `ImportPreview`、`importFile`、`PREVIEW_ROWS`）。

| 参数名 | 类型与取值 | 说明 | 契约依据 |
| --- | --- | --- | --- |
| `id`、`iid`、`name`、`url`、`filePath`、`filename`、`bucket`、`region`、`dirName`、`uid`、`fileType`、`type`、`size` | `UploadedFile` 全部字段（`size` 为 `number`，其余为 `string`，其中 `type` 属 `UploadKind`） | 由 `/file/save-log` 返回并透传；契约注记称 `filePath` 为真实 OSS object key（非 `filename`）；单账号实测**至少 CSV（`.csv`）可导入**；前端注记称导入文件为 Excel，`.xlsx`、`.xls`、服务端完整允许格式白名单与最大行数上限仍**待核** | `references/contracts/packages/core/src/upload.ts`（`UploadedFile`、`UploadKind`）；`references/contracts/apps/web/src/api/crm-import.ts`（文件头注记、`importFile`） |

返回体口径（`ImportPreview`）：`{ iid: string, sheetNames: string[], workbook: { sheetName: string, sheetValue: unknown[][] }[] }`。单账号两行 CSV 样本实测返回 `iid`、`sheetNames: ["Sheet1"]` 及包含完整两行的 `workbook.sheetValue`；该两行样本不能断言大表一律不截断，契约注记称后端对大表 `sheetValue` 是否截断无定论，客户端以 `PREVIEW_ROWS = 10` 限制预览渲染行数；大表实际返回行数与超时行为仍**待核**。

#### 导入映射与提交：`POST /contacts/contacts/import-save`

| 参数名 | 类型与取值 | 说明 | 契约依据 |
| --- | --- | --- | --- |
| `iid` | `string` | 导入预览返回的任务主键（全小写 `iid`） | `references/contracts/apps/web/src/api/crm-import.ts`（`ImportDraft`、`importBody`） |
| `importSheet` | `string` | 选中的工作表名称（取自 `sheetNames`） | `references/contracts/apps/web/src/api/crm-import.ts`（`ImportDraft`、`importBody`） |
| `importBegin` | `number` | 表头所在行号，**从 `1` 开始**（1-based，客户端默认 `1`）；数据行取 `sheetValue.slice(importBegin)`；单账号实测传 `1` 成功 | `references/contracts/apps/web/src/api/crm-import.ts`（`headerOf`、`bodyOf`、`emptyImportDraft`、`importBody`） |
| `importFields` | `(string \| null)[]` | 列到目标字段 `dataIndex` 的映射数组，长度与表头列数一致，索引即列号，`null` 表示该列不导入，同一字段不可重复映射到多列；联系人导入客户端 `validateImport` 要求至少一列非空且**包含唯一键 `"email"`**（`KEY_FIELD = "email"`）；单账号实测传 `["email", "first_name"]` 成功 | `references/contracts/apps/web/src/api/crm-import.ts`（`FieldMapping`、`KEY_FIELD`、`setMapping`、`validateImport`、`importBody`） |
| `importType` | `1 \| 2 \| 3` | **重复处理策略（契约定义）**：`IMPORT_TYPES` 定义 `1` = 仅新增、`2` = 仅更新、`3` = 新增并更新（客户端默认 `1`）；`KEY_FIELD = "email"` 注记称联系人以邮箱为唯一键判新增或更新；`IMPORT_ERROR_CODES` 另定义日志码 `-1` 为「联系人已存在」（契约快照未将 `importType === 1` 的重复邮箱请求无条件绑定至该码）；本轮仅实测 `importType: 1` 新增成功，未验证重复邮箱处理，`importType` 各档重复处理、错误码触发条件、`importType === 2` 遇不存在邮箱及空单元格是否覆盖原值等服务端细节仍**待核** | `references/contracts/apps/web/src/api/crm-import.ts`（`IMPORT_TYPES`、`ImportType`、`KEY_FIELD`、`emptyImportDraft`、`IMPORT_ERROR_CODES`） |
| `tags` | `string[]`（条件键） | 整批统一附加的标签 ID 数组；当 `importFields` 包含 `"tags"` 列（按列导入标签）时，客户端 `importBody` **省略 `tags` 键**；未映射 `"tags"` 列时，客户端 `validateImport` 要求 `tags` 非空；单账号实测以 `importBegin: 1`、`importFields: ["email", "first_name"]`、`importType: 1` 且未传 `tags`/`tagsDelOld` 提交成功（导入联系人实存并已清理），该单次可行样本不推翻客户端 `validateImport` 要求，亦不能证明所有未传标签的请求均可行，服务端一般性标签校验规则仍**待核** | `references/contracts/apps/web/src/api/crm-import.ts`（`hasTagColumn`、`importBody`、`validateImport`） |
| `tagsDelOld` | `boolean` | 更新既有联系人时是否清除原有标签；仅当 `importType !== 1` 且未映射 `"tags"` 列时透传用户勾选值，其余情况客户端恒发 `false`；单账号实测省略该键提交成功，传入布尔值时的服务端行为仍**待核** | `references/contracts/apps/web/src/api/crm-import.ts`（`importBody`） |

返回体与进度口径（契约依据：`references/contracts/apps/web/src/api/crm-import.ts` 中 `importSave`、`IMPORT_STATUS`、`ImportStatus`、`importStatus`、`IMPORT_ERROR_CODES`）：契约 `importSave` 泛型声明 `POST /contacts/contacts/import-save` 异步返回 `{ backendId?: string } | undefined`；单账号实测实际返回 `{ iid, backendId }`（包含 `iid`）。实际进度由 `POST /contacts/contacts/import-status`（请求体 `{ iid }`）轮询查询，单账号实测调用该接口返回任务行且导入联系人实存（已清理），但本轮记录未给出具体状态码与错误日志；状态码 `0` = 中断（`broken`）、`1` = 进行中（`running`）、`2` = 完成（`done`）及行级错误日志 `errorLogs` 已知码值 `0` = 邮箱格式错误、`-1` = 联系人已存在均属契约定义，未由本轮实测，其余错误码服务端定义亦**待核**。

### 证据状态

- **实测已核**：单账号调用 `POST /contacts/contact/add`（`{ email, first_name }`）返回 `{ success: true }`、无 `data`（未返回 `cid`），随后经 `POST /contacts/people-search` 以邮箱反查获得 `cid`（测试联系人已清理）；CSV 文件经三段式上传（`/file/get-auth` → OSS → `/file/save-log`）得 `UploadedFile` 并透传 `POST /contacts/contacts/import-file` 返回 `{ iid, sheetNames: ["Sheet1"], workbook }`（`sheetValue` 含完整两行）；调用 `POST /contacts/contacts/import-save`（`importBegin: 1`、`importFields: ["email", "first_name"]`、`importType: 1`，未传 `tags`/`tagsDelOld`）返回 `{ iid, backendId }`；配套调用 `POST /contacts/contacts/import-status`（`{ iid }`）返回任务行，导入联系人实存并已清理（出处：发布线实测记录；单样本不外推为全格式、大表不截断或重复处理定论）。
- **契约有据**：联系人 `cid`／公司单条 `id`／导入 `iid` 主键口径、公司新建 `orgName`/`countryCode` 别名映射与域名归一化、`/contacts/companies/save` 批量 `BaseParams` + `changeField`/`changeType`/`changeValue`、三段式上传 `UploadedFile` 展开提交与客户端 `checkUploadFile`（`< 10MB` 与拦截后缀）、`/contacts/contacts/import-file` 返回 `ImportPreview`、`/contacts/contacts/import-save` `importBody` 联系人组包最多 7 键（映射标签列时省略 `tags`）与 `importType`（`1`/`2`/`3`）/`KEY_FIELD = "email"`/`tags`/`tagsDelOld` 条件规则、`importSave` 返回 `{ backendId?: string } | undefined` 及 `import-status` 状态码与 `IMPORT_ERROR_CODES`（出处：`references/contracts/packages/api-client/src/crm-contact.ts`；`references/contracts/packages/api-client/src/crm-company.ts`；`references/contracts/packages/api-client/src/crm.ts`；`references/contracts/packages/core/src/crm.ts`；`references/contracts/packages/core/src/crm-company.ts`；`references/contracts/packages/core/src/upload.ts`；`references/contracts/apps/web/src/api/crm-contact.ts`；`references/contracts/apps/web/src/api/crm-company.ts`；`references/contracts/apps/web/src/api/company-detail.ts`；`references/contracts/apps/web/src/api/crm-import.ts`）。
- **实测待核**：其余 4 个未直调目标接口（`/contacts/contact/save`、`/contacts/company/add`、`/contacts/company/save`、`/contacts/companies/save`）的服务端校验、返回体（含 `/contacts/company/add` 是否返回 `_id`）与去重规则；`contact/add` 完整必填键全集、是否所有成功响应均不含 `cid` 及重复邮箱策略；导入除 `.csv` 外的格式（`.xlsx`/`.xls`）、完整格式白名单、最大行数上限与大表 `sheetValue` 是否截断；`import-save` 未传 `tags` 的一般性服务端规则、`importType` 各档重复／空单元格处理及 `import-status` 状态码与 `errorLogs` 码值实测。

## 第十一章 黑名单（全局域名／邮箱黑名单与各业务面拉黑）

本章覆盖「设置 · 客户黑名单」管理面 7 个接口（`/contacts/black/*`）与 6 个业务面拉黑入口共 7 个接口（总计 14 个接口）。其中全局管理面的 `/contacts/black/domains-save`、`/contacts/black/domains-list`、`/contacts/black/domains-delete`、`/contacts/black/domains-count` 已有单账号单域名样本实测观察；其余 10 个接口及未覆盖的参数、范围、跨模块联动生效范围与返回体细节仍**待核**。

### 核心概念与全局共性口径

- **域名与邮箱共用 `domain` 字段**：契约注记称客户黑名单表的一条记录以单个 `domain` 字符串存储，域名与邮箱共用该字段且后端不存类型标记，客户端按是否含 `@` 推导出 `kind: "email" | "domain"`（属契约注记与客户端推导口径；出处：`references/contracts/apps/web/src/api/blacklist.ts` 文件头注记、`BlackRow`、`toRow`）。
- **生效场景枚举 `types` / `blackTypes`**：枚举本身由 `blacklist.ts` L20–L24（`BLACK_TYPES = ['search', 'send']`、`BlackFilter`）与 `mail.ts` L302（`BLACK_TYPES`）直接支持；筛选伪值 `"all"` 归一为空对象 `{}`（不写入数据）由 `blacklist.ts` L77–L78 的 `wireFilter` 实现；`"search"` 对应客户搜索／提取侧过滤、`"send"` 对应邮件发送侧过滤属契约注记口径，其直接文字依据仅有 `core/crm.ts` L418–L419 注记中「只移出发送、保留提取」一语，属间接依据。本轮实测仅证实 `["send"]` 的存储往返（保存并读回），未验证实际下游拦截；跟进计划选项 `SeqRules.notSentBlack`（`marketing.ts` L745–L746）与评分跳过数（`rating.ts` L100）仅作模块线索，服务端 `"search"` 与 `"send"` 各自覆盖的全部下游功能矩阵仍**待核**。
- **表归属区分**：`mail.ts` L297–L300 注记将邮件页 `POST /mails/mails-address-black`（`setAddressBlack`）归属客户黑名单表（`customerBlackDomain`），将收信拒收黑名单 `black-add` 归属收信黑名单表（`mailBlacklist`）；`mail.ts` L248–L250 `REPORT_OPTIONS` 注记仅说明举报接口 `POST /mails/reports-add`（`reportMails` 透传 `options`）中 `"black"` 选项写收信黑名单，其余举报选项（`"spam"`、`"report"`）无此归属结论；邮件地址写入粒度、底层落表与跨入口联动仍缺实测，**待核**。
- **动作口径与签名差异**：客户管理、企业库与评分结果的拉黑接口使用 `core/crm.ts`（L410–L425）的 `BlackParams` 请求信封（`blackAction: "add" | "delete"`，无 `"cancel"`）；`core/crm.ts` L415–L420 契约注记称传入非 `"delete"` 值时后端默认按「加入」处理、移出（`"delete"`）时按组包约定传 `blackTypes: []` 与 `blackComment: ""` 且不存在部分移出语义（均属注记／组包约定，其中评分接口服务端是否支持 `blackAction: "delete"` 仍**待核**）。邮件页 `setAddressBlack`（`mail.ts` L305–L308）使用 `MailScope` 叠加独立内联三字段 `{ blackAction: 'add' | 'delete'; blackTypes: BlackType[]; blackComment: string }` 并直接展开调用方取值——复用上述三键语义但**未使用** CRM `BlackParams` 信封，函数本身亦未强制在 `"delete"` 时清空 `blackTypes` 与 `blackComment`。领英公司拉黑采用独立成对双端点 `/search/linkedin-company-save-black` 与 `/search/linkedin-company-cancel-black` 而非 `blackAction` 键（契约依据：`references/contracts/apps/web/src/api/prospect.ts` L459–L466）。

### 全局黑名单管理面（`/contacts/black/*`，7 个接口）

该组接口批量操作共用 `BlackScope` 组包结构 `scopeBody(s)`：`{ selectKeys, selectOption, selectTotal, filter, keyword, selectSort }`，其中 `selectOption` 为 `"current" | "front" | "all"`；`"current"` 时 `scopeBody` 原样透传 `s.selectKeys`（记录 `_id` 数组，代码未保证非空），`"front"` / `"all"` 时明确组包为 `selectKeys: []` 并以 `filter`（`"all"` 归一为 `{}`，否则 `{ types: f }`）与小写化 `keyword` 重新圈定范围（契约依据：`references/contracts/apps/web/src/api/blacklist.ts` 中 `BlackScope`、`wireFilter`、`scopeBody`）。

| 接口路径 | 请求体键与取值 | 返回结构与口径 | 契约依据 |
| --- | --- | --- | --- |
| `POST /contacts/black/domains-list` | `current`（`number`）、`pageSize`（`number`）、`filter`（`{}` 或 `{ types: "search" \| "send" }`）、`sort`（`Record<string, 1 \| -1>`，默认 `{ create_time: -1 }`）、`keyword`（`string`，客户端 `trim().toLowerCase()`） | 分页信封 `{ current?, total?, list? }`；`listBlacks` 以原始字典（`Record<string, unknown>[]`）读取列表行，再经 `toRow` 归一化为 `BlackRow`（映射读取键为 `_id`→归一主键 `id`、`domain`（并推导 `kind`）、`types`（`BlackType[]`）、`comment`（后端可能回 `null`，客户端归一为空串 `""`）、`userid`、`create_time`）；单账号实测读回行含 `domain`、`types: ["send"]`、`comment`；`pageSize` 上限与模糊匹配规则仍**待核** | `references/contracts/apps/web/src/api/blacklist.ts`（`BlackQuery`、`DEFAULT_BLACK_SORT`、`BlackRow`、`toRow`、`listBlacks`） |
| `POST /contacts/black/domains-count` | `{}`（空对象） | `blackCounts` 将原始响应声明为 `Partial<BlackCounts> \| undefined`，经客户端归一化后输出三个必有数字 `{ search: number, send: number, total: number }`（缺失字段回落 `0`；契约注记称不受列表 `filter`/`keyword` 影响）；单账号删除测试记录后独立实测观察到服务端返回 `{ total: 0, search: 0, send: 0 }`；非零计数行为及是否不受筛选影响仍属契约口径或**待核** | `references/contracts/apps/web/src/api/blacklist.ts`（`BlackCounts`、`blackCounts`） |
| `POST /contacts/black/domains-save` | `domains`（`string[]`，邮箱与域名混合数组，客户端 `parseBlacks` 先抽邮箱再抽域名、统一转小写、仅去开头 `www.` 并去重）、`types`（`("search" \| "send")[]`，客户端校验至少选 `1` 项）、`comment`（`string`，`addBlacks` 客户端组包键；单账号实测所记成功请求未列该键，服务端是否必填仍**待核**） | 契约声明返回 `{ saved?: number } \| undefined`（客户端回落为数字）；单账号实测传入单域名与 `types: ["send"]` 返回 `{ saved: 1 }`；单次 `domains` 数组长度上限、多场景组合及已存在项覆盖／跳过策略仍**待核** | `references/contracts/apps/web/src/api/blacklist.ts`（`addBlacks`、`parseBlacks`、`parsedList`、`validateBlackAdd`） |
| `POST /contacts/black/domain-save` | `_id`（`string`，记录主键）、`domain`（`string`）、`types`（`("search" \| "send")[]`，客户端 `validateBlackTypes` 校验至少选 `1` 项）、`comment`（`string`） | 单条编辑保存，响应 `unknown`；契约注记称旧客户端省略 `_id` 时后端按 `domain` 定位记录；修改 `domain` 冲突或传空 `types` 时服务端行为**待核** | `references/contracts/apps/web/src/api/blacklist.ts`（`saveBlack`、`validateBlackTypes`） |
| `POST /contacts/black/domains-update` | 展开 `scopeBody(scope)` 6 键叠加 `types`（`("search" \| "send")[]`，客户端与单条编辑共用 `validateBlackTypes` 校验至少选 `1` 项）与条件键 `comment?`（`string`；`updateBlacks` 契约注记称 `comment === undefined` 时不下发该键以保持原备注不动） | 批量修改生效场景（及可选备注），响应 `unknown`；服务端实测**待核** | `references/contracts/apps/web/src/api/blacklist.ts`（`scopeBody`、`updateBlacks`、`validateBlackTypes`） |
| `POST /contacts/black/domains-delete` | `scopeBody(scope)` 6 键（`selectKeys`、`selectOption`、`selectTotal`、`filter`、`keyword`、`selectSort`）；单删与批删共用同一请求体形状 | 移出客户黑名单，`deleteBlacks` 仅声明删除请求，响应 `unknown`；单账号实测以 `selectOption: "current"` 范围删除测试记录返回成功且随后 `domains-count` 计数归零；物理删除抑或软删、`"front"`/`"all"` 范围行为及跨入口／客户列表 `isBlack` 同步时机仍**待核** | `references/contracts/apps/web/src/api/blacklist.ts`（`scopeBody`、`deleteBlacks`） |
| `POST /contacts/black/domains-export` | 展开 `scopeBody(scope)` 6 键叠加 `exportType: "csv"`（常量）与 `fieldType`（`"all" \| "part"`） | 导出黑名单记录，响应 `unknown`；`fieldType` 两档导出列清单与同步／异步下载形态**待核** | `references/contracts/apps/web/src/api/blacklist.ts`（`ExportFields`、`exportBlacks`） |

### 业务面拉黑接口（7 个接口）

下表所列前 4 个接口使用 CRM `BlackParams` 请求信封，第 7 个接口（`/mails/mails-address-black`）使用 `MailScope` 加独立内联三字段（复用 `blackAction`、`blackTypes`、`blackComment` 语义、未用 `BlackParams`），领英双端点采用 `BaseParams` 扩展体而不含 `blackAction`/`blackTypes`；以下 7 个业务面拉黑接口本轮均未实测：

| 接口路径 | 请求体结构与差异键 | 响应与契约要点 | 契约依据 |
| --- | --- | --- | --- |
| `POST /contacts/companies-black` | `BlackParams`（`Omit<BaseParams, "selectAll">` 8 键：`selectKeys`（公司 `_id` 数组）、`selectSort`、`selectTotal`、`selectOption`、`filters`、`keyword`、`logic`、`sort`；叠加 `blackAction: "add" \| "delete"`、`blackTypes: ("search" \| "send")[]`、`blackComment: string`） | 契约声明异步返回 `{ backendId?: string }`；客户端用于客户管理公司拉黑（拉黑公司域名或关联联系人邮箱的精确写入粒度与服务端执行结果**待核**） | `references/contracts/packages/api-client/src/crm.ts`（`blacklistCompanies`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`BlackParams`） |
| `POST /contacts/contacts-black` | 同上 `BlackParams`（`selectKeys` 为联系人业务主键 `cid` 数组，非 `_id`）；契约注记强调路径为 `/contacts/contacts-black` 而非 `/contacts/contacts/black` | 契约声明异步返回 `{ backendId?: string }`；客户端用于客户管理联系人拉黑（写入邮箱抑或连带域名及服务端执行结果**待核**） | `references/contracts/packages/api-client/src/crm.ts`（`blacklistContacts`，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`BlackParams`、`ContactRow`） |
| `POST /refine/company-black` | `BlackParams` 叠加可选键 `refineTaskId?: string`（单键承载批量搜索任务 `_id` 或客户保存记录 `_id`）；`selectKeys` 为企业库行 ID，契约注记称 `"front"` / `"all"` 时后端按 `filters`/`keyword`/`logic` 重跑查询 | 契约声明异步返回 `{ backendId?: string }`；作用域与解除方式见下节契约口径汇总表，服务端实测**待核** | `references/contracts/apps/web/src/api/refine.ts`（`blacklistRefineCompanies`）；`references/contracts/packages/core/src/crm.ts`（`BlackParams`） |
| `POST /clues/rating-result-save-black` | `BlackParams` 叠加 `taskId: string`（驼峰，非 `task_id`）与 `filter: { scoreLevels: string[] }`（契约注记称 `"all"` 范围下后端依赖 `filter.scoreLevels` 重跑，缺失会作用整个任务）；`selectKeys` 在评分结果面按契约注记为域名数组（是否同样适用于本接口**待核**） | 契约声明异步返回 `{ backendId?: string }`；路径虽含 `save-black`，客户端请求体含 `blackAction: "add" \| "delete"`，服务端是否支持 `blackAction: "delete"` 移出仍**待核** | `references/contracts/apps/web/src/api/rating.ts`（`blacklistRatingResults`）；`references/contracts/packages/core/src/crm.ts`（`BlackParams`、`SaveContactsContext`） |
| `POST /search/linkedin-company-save-black` | `linkedinScope(q, sel)` 产出的 `BaseParams & { filter: Record<string, unknown>, viewId: string, keyword_fields: string[] }`（含 `selectAll`、`selectKeys`（领英公司 `id`）、`selectOption`、`selectTotal`、`selectSort`、`sort`、`filters`、`keyword`、`logic`、`filter: {}`、`viewId`、`keyword_fields`）；**不含** `blackAction`/`blackTypes`/`blackComment` | 响应 `unknown`；客户端用于加入领英公司黑名单；服务端写入哪张底层黑名单表、默认生效场景（`"search"` / `"send"`）及是否同步进 `/contacts/black/domains-list` 仍**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`linkedinScope`、`blockLinkedin`） |
| `POST /search/linkedin-company-cancel-black` | 与 `/search/linkedin-company-save-black` 请求体完全一致 | 响应 `unknown`；客户端用于取消领英公司黑名单（领英专属解除端点）；服务端实测**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`linkedinScope`、`blockLinkedin`） |
| `POST /mails/mails-address-black` | `setAddressBlack` 展开 `MailScope` 4 键（`ids: string[]`、`filter: Record<string, unknown>`、`owners: string[]`、`selectOption: "current" \| "all"`，无 `front` 档）叠加独立内联三字段 `{ blackAction: "add" \| "delete", blackTypes: ("search" \| "send")[], blackComment: string }`（未使用 CRM `BlackParams`，直接展开调用方取值且未在 `"delete"` 时强制清空另两键）；边界归因分列：（1）DTO 注记（`mail.ts` L69–L71、L76）：`selectOption === "all"` 时后端丢弃 `ids` 但 DTO 要求 `ids` 非空 `1`–`256`，且 `filter.boxName` 不允许空串；（2）客户端保护（`mail.ts` L80–L87 `mailScope` 与 `scripts/laifaxin.py` L617–L622）：`selectOption === "all"` 时要求 `filter.boxName`/`tagsId`/`keyword` 至少一项为真，否则本地抛错；（3）未实测服务端行为：邻近注记（`mail.ts` L77–L78）称服务端对 `selectOption: "all"` + 空筛选的范围为当前用户全部邮件（**待核**） | 响应 `unknown`；`mail.ts` L297–L300 注记称后端从命中邮件提取发件人地址写入客户黑名单表 `customerBlackDomain`（区别于 `black-add` 与举报 `"black"` 选项写入的收信黑名单表 `mailBlacklist`）；提取发件人邮箱抑或整域、多封邮件去重、底层落表及服务端实测**待核** | `references/contracts/apps/web/src/api/mail.ts`（`mailScope` L69–L88、`BLACK_TYPES`、`setAddressBlack` L297–L308）；`references/contracts/packages/core/src/mail.ts`（`MailScope`、`MailScopeOption`）；`scripts/laifaxin.py`（`validate_sensitive_body` L617–L622） |

### 各类拉黑作用面与解除方式对照

| 拉黑入口 | 作用面与写入对象（契约注记／客户端组包口径） | 解除方式（契约注记／客户端组包口径） | 未实测／待核项 |
| --- | --- | --- | --- |
| 全局黑名单（`/contacts/black/domains-save`、`/domain-save`、`/domains-update`） | 契约注记称为工作区级客户黑名单（`domain` 存域名或邮箱）、按 `types`（`"search"`／`"send"`，释义与依据见本章核心概念）生效；模块线索含跟进计划选项 `SeqRules.notSentBlack`（`marketing.ts` L745–L746）与评分跳过数排除黑名单（`rating.ts` L100） | 客户端调用 `POST /contacts/black/domains-delete`（传 `BlackScope`，本轮单账号 `current` 范围实测返回成功且随后计数归零）；调整场景由客户端调用 `/contacts/black/domain-save` 或 `/contacts/black/domains-update` | 本轮实测仅覆盖 `["send"]` 存储往返与单条删除，未验证下游拦截；`"search"` 与 `"send"` 覆盖的全部下游接口全集（含单发 `/mails/sendmail-add`、群发、企业库、领英、地图）、批量保存上限与重复项策略仍**待核** |
| 客户公司／联系人拉黑（`/contacts/companies-black`、`/contacts/contacts-black`） | 契约口径面向客户管理中的公司与联系人（客户端对 `ContactRow.isBlack` 标灰加删除线），客户端按 `BlackParams`（`blackTypes` 为 `"search"`／`"send"`）组包 | 按 `core/crm.ts` L415–L420 组包约定于同端点传 `blackAction: "delete"`、`blackTypes: []`、`blackComment: ""`；跨入口于全局黑名单管理面调用 `/contacts/black/domains-delete` 是否同步解除**待核** | 拉黑公司／联系人时写入黑名单表的是域名抑或邮箱、以及跨入口解除是否联动清空 `isBlack` 仍**待核** |
| 企业库／评分结果拉黑（`/refine/company-black`、`/clues/rating-result-save-black`） | 契约口径面向 AI 企业库检索结果（可选 `refineTaskId`）与智能评分结果（`taskId` + `filter.scoreLevels`），客户端按 `BlackParams` 组包 | 按 `core/crm.ts` L415–L420 组包约定于同端点传 `blackAction: "delete"`、`blackTypes: []`、`blackComment: ""`（`/clues/rating-result-save-black` 服务端是否支持 `"delete"` **待核**）；全局黑名单 `/contacts/black/domains-delete` 跨入口解除联动**待核** | 写入全局 `customerBlackDomain` 表抑或任务内局部标记、以及是否同步影响其他检索模块仍**待核** |
| 领英公司拉黑（`/search/linkedin-company-save-black`） | 契约口径面向领英公司检索结果（客户端请求体不带 `blackTypes` 键） | 客户端调用专用解除端点 `POST /search/linkedin-company-cancel-black`（传相同 `linkedinScope`） | 默认作用场景（`"search"`／`"send"`）、领英底层表归属及能否经 `/contacts/black/domains-delete` 跨入口解除仍**待核** |
| 邮件发件人地址拉黑（`/mails/mails-address-black`） | `mail.ts` L297–L300 注记称写入客户黑名单表 `customerBlackDomain`（区别于 `black-add` 与举报 `"black"` 选项写入的 `mailBlacklist`），`setAddressBlack` 展开 `MailScope` 与内联三键 | `setAddressBlack` 接受 `blackAction: "delete"` 并原样展开调用方的 `blackTypes`/`blackComment`（未强制置空；传 `[]`/`""` 属 `core/crm.ts` `BlackParams` 注记约定）；跨入口于全局黑名单管理面 `/contacts/black/domains-delete` 同步解除**待核** | 写入完整发件人邮箱抑或发件域名、底层表归属、跨入口联动及对收信拒收是否产生副作用仍**待核** |

### 证据状态

- **实测已核**：单账号对全局黑名单调用 `POST /contacts/black/domains-save`（单域名、`types: ["send"]`，所记请求未列 `comment`）返回 `{ saved: 1 }`；`POST /contacts/black/domains-list` 读回行含 `domain`、`types: ["send"]`、`comment`；`POST /contacts/black/domains-delete`（`selectOption: "current"`）返回成功；删除后 `POST /contacts/black/domains-count` 返回 `{ total: 0, search: 0, send: 0 }`（出处：发布线实测记录；单域名样本仅覆盖存储往返与单次删除后计数归零，不覆盖其余写接口、非零计数、筛选独立性及下游拦截）。
- **契约有据**：`/contacts/black/*` 7 个接口的请求体、`BlackScope` / `scopeBody` 组包口径（`current` 透传 `selectKeys`、`front`/`all` 置 `[]`）、`listBlacks` 原始字典→`toRow` 归一 `BlackRow`、`blackCounts` `Partial` 归一、`validateBlackTypes` 单条／批量共用校验与 `updateBlacks` 省略 `comment` 注记、`domain` 混存域名与邮箱注记、`BLACK_TYPES = ['search', 'send']` 与 `"all"` 查询伪值、`BlackParams`（`blackAction: "add" | "delete"` 无 `"cancel"`、非 `"delete"` 回落与移出置空注记约定）、`refineTaskId` / `taskId` + `filter.scoreLevels` 差异键、领英双端点 `save-black` / `cancel-black`、`MailScope` 4 键（DTO 注记与客户端 `mailScope` 保护分列）、`setAddressBlack` 内联三键签名及 `customerBlackDomain` 区别于 `black-add`/举报 `"black"` 选项 `mailBlacklist` 注记（出处：`references/contracts/apps/web/src/api/blacklist.ts`；`references/contracts/packages/core/src/crm.ts`；`references/contracts/packages/api-client/src/crm.ts`；`references/contracts/apps/web/src/api/crm.ts`；`references/contracts/apps/web/src/api/refine.ts`；`references/contracts/apps/web/src/api/prospect.ts`；`references/contracts/apps/web/src/api/rating.ts`；`references/contracts/apps/web/src/api/mail.ts`；`references/contracts/packages/core/src/mail.ts`；`references/contracts/apps/web/src/api/marketing.ts`；`scripts/laifaxin.py`）。
- **实测待核**：其余 10 个未直调接口（`/contacts/black/domain-save`/`domains-update`/`domains-export` 及全部 7 个业务面拉黑接口）的服务端实际校验、返回体结构与边界行为；`domains-count` 非零计数与筛选独立性、`domains-delete` 其余范围（`"front"`/`"all"`）与跨入口同步；`"search"` / `"send"` 覆盖的全部下游拦截矩阵；各业务面拉黑写入粒度（邮箱 vs 域名）与跨入口解除同步关系；`/clues/rating-result-save-black` 对 `blackAction: "delete"` 的实际支持及领英拉黑底层表归属。

## 第十二章 客户管理其余接口（联系人／公司列表与详情、批量操作、导出导入历史、回收站、标签管理与邮件联系人辅助）

本章覆盖客户管理其余 37 个接口（连同前十一章已覆盖的 `/contacts/*` 接口，至此随包 `references/api-catalog.json` 中全部 `/contacts/*` 路径均已覆盖）：联系人与公司列表／单条详情与删除 6 个（`/contacts/contacts/show`、`/contacts/companies/show`、`/contacts/company-info`、`/contacts/company-people`、`/contacts/contact-info`、`/contacts/contact/delete`）、批量删除／改字段／标签／加入跟进计划 6 个（`/contacts/contacts/delete`、`/contacts/contacts/save`、`/contacts/contacts/tags`、`/contacts/contacts/sequence-add`、`/contacts/companies/delete`、`/contacts/companies/tags`）、导出发起、配额、进度与导出历史管理 7 个（`/contacts/contacts/exportSave`、`/contacts/companies-export`、`/contacts/export-quota`、`/contacts/export-status`、`/contacts/export/history`、`/contacts/export/history-remark`、`/contacts/export/histories-delete`）、联系人导入进度与导入历史管理 3 个（`/contacts/contacts/import-status`、`/contacts/import/history`、`/contacts/import/histories-delete`）、联系人与公司回收站 4 个（`/contacts/recycle/show`、`/contacts/recycle/restore`、`/contacts/recycle-companies`、`/contacts/recycle-companies-restore`）、标签与标签目录管理及统计 9 个（`/contacts/tags-list`、`/contacts/tags-add`、`/contacts/tags-save`、`/contacts/tags-dir-add`、`/contacts/tags-sort`、`/contacts/tags-dirs-sort`、`/contacts/tags-all-stats`、`/contacts/tags-one-stats`、`/contacts/tags-some-stats`），以及邮件侧联系人辅助查询 2 个（`/contacts/email-info`、`/contacts/mail-to-options`）。上述 37 条路径经随包 `references/api-catalog.json` 全量对账确认收录，各行契约组包依据见本章表格出处列。其中仅 `POST /contacts/contacts/import-status` 已有第十章导入链发布线实测记录（批三记录），其余 36 个接口均未直调，仅做契约组包分析，服务端实际校验、错误码与返回体结构按各行标**待核**。

### 核心概念与共性口径

- **多套主键口径**：正常联系人列表、单条联系人详情／删除（`{ cid }`）与批量操作（`selectKeys`）使用业务主键 `cid`（客户端经 `toCids` 由表格行主键 `_id` 映射为 `cid`）；契约注记称误传 `_id` 时后端可能返回 `success: true` 而不产生实际效果（属契约注记，服务端实测**待核**）。客户公司批量操作（`selectKeys`）使用公司行主键 `_id`，单条公司详情（`/contacts/company-info`）与公司关联联系人（`/contacts/company-people`）请求参数名均为 `id`（传客户公司 `_id`，非域名）。回收站恢复（`/contacts/recycle/restore`、`/contacts/recycle-companies-restore`）的 `selectKeys` 使用记录 `_id`（契约注记强调联系人回收站恢复传 `_id` 而非业务 `cid`）。导入任务与导入历史主键为全小写 `iid`（批删请求体为 `{ iids: string[] }`）；导出发起返回 `id`（导出状态接口 `/contacts/export-status` 返回 `_id`，导出历史行读 `id || _id`，批删请求体为 `{ ids: string[] }`）（契约依据：`references/contracts/packages/core/src/crm.ts` L5–L12、`SelectionState` L445–L450、`ContactRow` L479–L486、`toCids` L525–L531、`CompanyRow` L535–L547；`references/contracts/packages/api-client/src/crm.ts` L149–L155、L181–L191；`references/contracts/apps/web/src/api/crm-export.ts` L114–L121、L155–L156、L192–L194；`references/contracts/apps/web/src/api/crm-import.ts` L29–L30、L276–L277、L311–L313）。
- **列表查询 `ListQuery` 与 `viewId: "all"` 约定**：`/contacts/contacts/show` 与 `/contacts/companies/show` 发送 `ListQuery` 6 键（`keyword`、`filters`、`logic`、`current`、`pageSize`、`sort`），客户端固定注入 `viewId: "all"`（`ALL_VIEW`）；契约注记称视图筛选条件完全由 `filters` 表达，传真实 `viewId` 会改变后端语义（服务端实测**待核**）。列表响应 `ListResult<T>` 继承 `PageResult<T>`，结构为 `{ current?, total?, list?, relation?: "eq" | "gte" }`（契约依据：`references/contracts/packages/core/src/crm.ts` L14、`ALL_VIEW` L61、`ListQuery` L509–L517、`ListResult` L520–L522；`references/contracts/packages/core/src/pagination.ts` `PageResult` L26–L30；`references/contracts/packages/api-client/src/crm.ts` L103–L108、L157–L158）。
- **批量操作通用信封 `BaseParams` 与后台任务返回**：批量写接口共用 9 键信封 `BaseParams`：`selectAll`（客户端 `baseParams()` 恒填 `false`）、`selectKeys`（`string[]`）、`selectSort`（与 `sort` 同值）、`selectTotal`（`number`）、`selectOption`（`"current" | "front" | "all"`，客户端 `"front"` 上限常量 `FRONT_MAX = 10000`、默认 `FRONT_DEFAULT = 200`，经 `clampFrontCount` 限幅）、`filters`（`FilterCondition[]`，结构同第一章）、`keyword`（`string`）、`logic`（`"and" | "or"`）、`sort`（`Record<string, 1 | -1>`）。契约注记称 `selectOption` 为 `"current"` 时按 `selectKeys` 作用、`"front"` 时按筛选条件取前 `selectTotal` 条、`"all"` 时按筛选条件全量作用，因此 `selectKeys.length` 与 `selectTotal` 可不相等；多数批量写接口异步返回 `{ backendId?: string }`，导出发起同步返回任务 `{ id?: string }`（契约依据：`references/contracts/packages/core/src/crm.ts` L17、`SelectOption` L389、`BaseParams` L396–L408、`FRONT_MAX` L428、`FRONT_DEFAULT` L430、`clampFrontCount` L439–L443、`baseParams` L452–L472）。
- **单数 `filter` 过滤口径（导出／导入历史与回收站）**：导出历史（`/contacts/export/history`）与导入历史（`/contacts/import/history`）使用单数键 `filter`（`{ owners: string[] }` 或 `{}`），区别于批量操作的 `filters` 数组。回收站列表与恢复接口亦使用单数键 `filter: RecycleFilter`（`{ keyword: string, tags: string[], owners: string[], deleteTime: string }`），由客户端 `recycleFilter` 从 `RecycleQuery` 映射生成——仅支持 `tags`（`include`）、`deleteUid`→`owners`（`include`）、`deleteTime`（`eq`）三类条件的交集（`logic === "or"` 且多于 1 条条件时客户端报错），`deleteTime` 仅接受 11 档关键字（`RECYCLE_TIME_PRESETS`：`today`/`yestoday`/`last24Hours`/`thisIsoWeek`/`lastIsoWeek`/`thisMonth`/`lastMonth`/`last7Days`/`last30Days`/`last60Days`/`last90Days`）或 `YYYY-MM-DD` 日期串；公司回收站排序键经 `companyRecycleSort` 将 `name`→`orgName`、`country_code`→`countryCode`（契约依据：`references/contracts/apps/web/src/api/crm-export.ts` L177–L184；`references/contracts/apps/web/src/api/crm-import.ts` L300–L306；`references/contracts/packages/core/src/crm.ts` `RecycleQuery` L551–L554；`references/contracts/packages/core/src/crm-recycle.ts` L2–L84）。
- **标签两层扁平树与 `TagType` 枚举**：标签与目录在 `/contacts/tags-list` 同一扁平数组中返回，以 `folder: boolean`（缺省归一为 `false`）区分目录与标签，以 `parent: string` 串成最多两层树（顶级及目录自身 `parent` 为哨兵 `ROOT_DIR = "0"`，目录不支持嵌套）。`TAG_TYPES` 声明 7 值：`"contacts" | "company" | "phone" | "extMap" | "clues" | "mail" | "extGoogleSearch"`（设置页管理前 5 种 `MANAGED_TAG_TYPES`，`"mail"` 由邮件分类维护）。标签单删与批删路径不在 `/contacts/*` 下（分别为 `/settings/tags/contact-delete` 与 `/settings/tags-delete`）（契约依据：`references/contracts/packages/core/src/tags.ts` L1–L63；`references/contracts/apps/web/src/api/tags.ts` L8–L13、L97–L103）。

### 接口参数索引表（37 个接口）

| 接口路径 | 请求体组包 | 响应与行为 | 契约出处 |
| --- | --- | --- | --- |
| `POST /contacts/contacts/show` | `ListQuery` 6 键（`keyword: string`、`filters: FilterCondition[]`、`logic: "and" \| "or"`、`current: number`、`pageSize: number`、`sort: Record<string, 1 \| -1>`）叠加客户端固定注入的 `viewId: "all"`（`ALL_VIEW`）；按邮箱精确反查（`findContactByEmail`）组包为 `viewId: "all"`、`keyword: ""`、`logic: "and"`、`current: 1`、`pageSize: 10`（契约注记称后端列表 DTO 要求 `pageSize >= 10`）、`filters: [{ property: "email", operator: "eq", value: "<email>", valueType: "text" }]`、`sort: { create_time: -1, _id: -1 }` | 契约声明返回 `ListResult<ContactRow>`（`{ current?, total?, list?, relation?: "eq" \| "gte" }`）；`ContactRow` 含 `_id`、`cid`、`c_id`、`c_name`、`first_name`、`last_name`、`email`、`domain`、`verify_status`、`tags`、`source`、`position`、`department`、`remark`、`userid`、`isBlack`、`sequences`、`devCount`、`readCount`、`replyCount`、`create_time`、`update_time` 及自定义字段；`pageSize` 实际上下限、传非 `"all"` `viewId` 行为、`relation: "gte"` 封顶阈值及服务端实测**待核** | `references/contracts/packages/api-client/src/crm.ts`（`listContacts` L103–L108，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/api-client/src/crm-contact.ts`（`findContactByEmail` L9–L37）；`references/contracts/packages/core/src/crm.ts`（`ALL_VIEW` L61、`ContactRow` L479–L507、`ListQuery` L509–L517、`ListResult` L520–L522）；`references/contracts/packages/core/src/pagination.ts`（`PageResult` L26–L30） |
| `POST /contacts/companies/show` | `ListQuery` 6 键（`keyword`、`filters`、`logic`、`current`、`pageSize`、`sort`）叠加客户端固定注入的 `viewId: "all"`（`ALL_VIEW`） | 契约声明返回 `ListResult<CompanyRow>`（`{ current?, total?, list?, relation?: "eq" \| "gte" }`）；`CompanyRow` 含 `_id`、`name`、`domain`、`country_code`、`tags`、`contactCount`、`isBlack`、`userid`、`create_time` 及自定义字段；`pageSize` 实际上下限、传非 `"all"` `viewId` 行为、`relation` 封顶阈值及服务端实测**待核** | `references/contracts/packages/api-client/src/crm.ts`（`listCompanies` L157–L158，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`ALL_VIEW` L61、`ListQuery` L509–L517、`ListResult` L520–L522、`CompanyRow` L535–L547）；`references/contracts/packages/core/src/pagination.ts`（`PageResult` L26–L30） |
| `POST /contacts/company-info` | `{ id: string }`（客户公司行主键 `_id`，参数名为 `id` 非 `_id`） | 契约声明返回 `CompanyRow \| null \| undefined`（客户端 `getCrmCompany` 将 `undefined` 归一为 `null`）；契约注记称包含用户自定义字段；无效 `id`、已删公司或无权访问时的返回形态与错误码**待核** | `references/contracts/packages/api-client/src/crm-company.ts`（`getCrmCompany` L51–L55，经 `references/contracts/apps/web/src/api/crm-company.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（文件头 L8、`CompanyRow` L535–L547） |
| `POST /contacts/company-people` | `{ id: string, current: number, pageSize: number }`（`id` 为客户公司 `_id`，不使用域名；客户端 `getCompanyContacts` 缺省 `pageSize = 10`） | 契约声明返回 `PageResult<ContactRow> \| undefined`（客户端归一为 `{ list: data?.list ?? [], total: data?.total ?? 0 }`），返回已保存到客户管理且关联该公司的联系人分页列表；`pageSize` 上下限、默认排序及无效 `id` 返回行为**待核** | `references/contracts/packages/api-client/src/crm-company.ts`（`getCompanyContacts` L57–L68，经 `references/contracts/apps/web/src/api/crm-company.ts` 导出）；`references/contracts/packages/core/src/pagination.ts`（`PageResult` L26–L30）；`references/contracts/packages/core/src/crm.ts`（`ContactRow` L479–L507） |
| `POST /contacts/contacts/delete` | `BaseParams` 9 键（`selectKeys` 为联系人业务主键 `cid` 数组，非 `_id`） | 契约声明异步返回 `{ backendId?: string }`；契约注记称批量删除进入回收站保留 90 天；实际回收站保留时长、批量上限、误传 `_id` 行为及 `"front"`/`"all"` 范围服务端实测**待核** | `references/contracts/packages/api-client/src/crm.ts`（`deleteContacts` L110–L112，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`BaseParams` L396–L408、`toCids` L528–L531） |
| `POST /contacts/contacts/save` | `BaseParams` 9 键（`selectKeys` 为联系人 `cid` 数组）叠加 3 键：`changeField: string`（目标字段 `dataIndex`；契约注记称批量分配归属共用本接口，固定传 `changeField: "userid"`）、`changeType: "renew" \| "renull"`（更新或置空）、`changeValue?: unknown`（`changeType === "renew"` 时的新值） | 契约声明异步返回 `{ backendId?: string }`；可批量修改字段白名单、`changeType === "renull"` 时是否忽略 `changeValue`、归属变更权限校验及并发修改行为**待核** | `references/contracts/packages/api-client/src/crm.ts`（`modifyContacts` L118–L121，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`BaseParams` L396–L408） |
| `POST /contacts/contacts/tags` | `BaseParams` 9 键（`selectKeys` 为联系人 `cid` 数组）叠加 2 键：`tagAction: "add" \| "replace" \| "del"`（`TagAction`）、`tagValues: string[]`（标签 ID 数组） | 契约声明返回 `unknown`；三种 `tagAction` 语义（新增／替换／移除）、`tagValues` 为空数组在 `"replace"` 下是否清空原有标签、是否异步返回 `backendId` 及批量上限**待核** | `references/contracts/packages/api-client/src/crm.ts`（`batchContactTags` L123–L124，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`TagAction` L384、`BaseParams` L396–L408） |
| `POST /contacts/contacts/sequence-add` | `BaseParams` 9 键（`selectKeys` 为联系人 `cid` 数组）叠加 `seqIds: string[]`（一个或多个跟进计划 ID 数组）；契约注记指出按当前勾选／筛选批量加入跟进计划走本接口；`/sequences/contact-add` 则按视图／标签整批加入指定计划，客户端发送 `{ seqId, views, tags }`（`views`、`tags` 省略时各补空数组），不接收勾选联系人 ID | 客户端以 `postEnvelopeFull` 读取完整信封，数据区契约声明异步返回 `{ backendId?: string }`；契约注记称 `seqIds` 为空数组时后端返回 `success: false, message: "序列不能为空"`、计划 ID 无效时返回「无效的序列」（属契约注记口径）；实际错误码、重复加入去重规则、上限及后台执行结果**待核** | `references/contracts/packages/api-client/src/crm.ts`（`addContactsToSequences` L128–L143，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`BaseParams` L396–L408）；`references/contracts/apps/web/src/api/marketing.ts`（`addSeqContacts` 调用点） |
| `POST /contacts/companies/delete` | `BaseParams` 9 键（`selectKeys` 为客户公司 `_id` 数组）叠加可选键 `deleteContacts?: boolean`（是否连带删除关联联系人） | 契约声明异步返回 `{ backendId?: string }`；`deleteContacts` 省略时的默认值、连带删除关联联系人的回收站行为及批量上限**待核** | `references/contracts/packages/api-client/src/crm.ts`（`deleteCompanies` L160–L161，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`BaseParams` L396–L408、`SelectionState` L445–L450） |
| `POST /contacts/companies/tags` | `BaseParams` 9 键（`selectKeys` 为客户公司 `_id` 数组）叠加 2 键：`tagAction: "add" \| "replace" \| "del"`（`TagAction`）、`tagValues: string[]` | 契约声明返回 `unknown`；三种 `tagAction` 语义、空 `tagValues` 行为及是否异步返回 `backendId` **待核** | `references/contracts/packages/api-client/src/crm.ts`（`batchCompanyTags` L167–L168，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`TagAction` L384、`BaseParams` L396–L408） |
| `POST /contacts/contacts/exportSave` | 展开 `BaseParams` 9 键（`selectKeys` 为联系人 `cid` 数组；客户端 `exportScopeParams` 在 `"front"`/`"all"` 时置 `selectKeys: []`，`"current"` 时置 `selectTotal: page.selectKeys.length`）叠加 `fieldType: "all" \| "part"`（`ExportFieldScope`，全部字段／当前显示列）与 `exportType: "csv"`（常量 `EXPORT_FORMAT`） | 契约声明同步返回 `{ id?: string } \| undefined`（客户端 `exportContacts` 归一为 `r?.id ?? ""`）；实际导出在后台运行，由 `/contacts/export-status`（传 `{ id }`）轮询（契约 `EXPORT_STATUS`：`0`/其他=进行中、`1`=完成可下载、`2`=额度不足、`3`=数据为空、`9`=失败）；`fieldType` 导出列清单、是否支持除 `"csv"` 外的 `exportType` 及单日额度扣减规则**待核** | `references/contracts/apps/web/src/api/crm-export.ts`（文件头 L5–L16、`ExportFieldScope` L21、`EXPORT_FORMAT` L25、`exportContacts` L27–L32、`exportScopeParams` L51–L68、`EXPORT_STATUS` L99–L104）；`references/contracts/packages/core/src/crm.ts`（`BaseParams` L396–L408） |
| `POST /contacts/companies-export` | 展开 `BaseParams` 9 键（`selectKeys` 为客户公司 `_id` 数组）叠加 `fieldType: "all" \| "part"` 与 `exportType: "csv"`（`EXPORT_FORMAT`） | 契约声明同步返回 `{ id?: string } \| undefined`（客户端 `exportCompanies` 归一为 `r?.id ?? ""`）；契约注记称与联系人导出共用进度（`/contacts/export-status`）、额度与导出历史；`fieldType` 列清单与服务端实测**待核** | `references/contracts/apps/web/src/api/crm-export.ts`（`ExportFieldScope` L21、`EXPORT_FORMAT` L25、`exportCompanies` L34–L40、`exportScopeParams` L51–L68）；`references/contracts/packages/core/src/crm.ts`（`BaseParams` L396–L408） |
| `POST /contacts/contacts/import-status` | `{ iid: string }`（导入预览 `/contacts/contacts/import-file` 返回的全小写任务主键 `iid`） | 客户端 `importStatus` 以 `Record<string, unknown> \| undefined` 读取并映射为 `ImportStatus`：`status`（缺失回落 `1`；`IMPORT_STATUS` 定义 `0`=中断 `broken`、`1`=进行中 `running`、`2`=完成 `done`）、`total`、`finished`、`success`→`successCount`（契约注记强调数据区内 `success` 为成功条数，区别于外层信封布尔 `success`）、`fail`→`failCount`、`addSuccess`、`addFail`、`updateSuccess`、`errorLogs`（`ImportError[]`：`{ row, code, message?, email?, value? }`；`IMPORT_ERROR_CODES` 已知 `0`=邮箱格式错误、`-1`=联系人已存在）。第十章发布线导入链实测（批三记录）已触及本接口并返回任务行、导入联系人实存；具体 `status` 码值切换、`errorLogs` 完整码表与无效 `iid` 返回形态仍**待核** | `references/contracts/apps/web/src/api/crm-import.ts`（`IMPORT_STATUS` L191–L192、`isImportSettled` L198、`ImportError` L200–L206、`ImportStatus` L208–L219、`importStatus` L226–L242、`IMPORT_ERROR_CODES` L252–L255）；第十章发布线实测记录（批三记录） |
| `POST /contacts/email-info` | `{ email: string }`（待查询邮箱地址，如 `"<user@example.com>"`） | 契约声明返回 `EmailContact \| undefined`（客户端 `getEmailContact` 将 `undefined` 回落为 `{}`），声明字段含 `cid?`（联系人主键；契约注记称查不到时后端返回空对象 `{}` 而非 `null`，客户端以 `cid` 是否存在判定该地址是否已为联系人）、`c_id?`（关联公司主键，区别于 `cid`）、`email?`、`first_name?`、`last_name?`、`domain?`、`orgName?`、`c_name?`、`position?`、`tagsList?`（`{ id: string, name: string, color?: string }[]`）、`isBlack?`；邮箱大小写敏感性、未命中是否恒返 `{}` 及多联系人同邮箱返回规则**待核** | `references/contracts/apps/web/src/api/mail.ts`（`EmailContact` L605–L619、`getEmailContact` L625–L626，注释 L621–L624） |
| `POST /contacts/mail-to-options` | `{ keyword: string }`（收件人补全关键词；契约注记称后端直接将 `keyword` 送入正则且未做转义，客户端 `mailToOptions` 在下发前经 `escapeRegExp(keyword)` 转义正则元字符 `[.*+?^${}()\|[\]\\]`） | 契约声明返回 `MailToOption[] \| undefined`（客户端回落为 `[]`），元素含 `email: string`、`first_name?`、`last_name?`、`name?`（契约注记称后端另返回 `name` / `_id`，且本接口区别于 `/contacts/people-search`）；客户端 `optionToAddress` 按 `${name} <${email}>` 或 `<${email}>` 拼装完整地址；空关键词行为、返回条数上限及未转义正则元字符输入时的服务端报错行为**待核** | `references/contracts/apps/web/src/api/mail.ts`（`MailToOption` L556–L561、`mailToOptions` L568–L571，注释 L563–L567、`optionToAddress` L574–L578）；`references/contracts/packages/core/src/mail.ts`（`escapeRegExp` L295） |
| `POST /contacts/contact-info` | `{ cid: string }`（联系人业务主键 `cid`，非 `_id`） | 契约声明返回 `ContactRow`（含 `_id`、`cid`、`email`、`first_name`、`last_name`、`tags`、`userid` 等系统字段及自定义字段）；无效 `cid`、已删联系人或无权访问时的错误码与返回体形态**待核** | `references/contracts/packages/api-client/src/crm.ts`（`getContact` L149，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`ContactRow` L479–L507） |
| `POST /contacts/contact/delete` | `{ cid: string }`（单条联系人业务主键 `cid`） | 契约声明返回 `unknown`；单条删除联系人（与批量删除 `/contacts/contacts/delete` 并列）；是否同步进入回收站保留 90 天、误传 `_id` 行为及无权删除错误码**待核** | `references/contracts/packages/api-client/src/crm.ts`（`deleteContact` L155，经 `references/contracts/apps/web/src/api/crm.ts` 导出） |
| `POST /contacts/export-quota` | `{}`（空对象） | 契约声明返回 `Partial<ExportQuota> \| undefined`（客户端 `exportQuota` 数值归一为 `{ count, quota, today }`，依次为剩余额度、单日限额、今日已用，按数据条数计数，缺省回落 `0`）；返回字段原始类型（数值抑或数字字符串）与刷新重置周期**待核** | `references/contracts/apps/web/src/api/crm-export.ts`（`ExportQuota` L72–L79、`exportQuota` L86–L91） |
| `POST /contacts/export-status` | `{ id: string }`（导出发起 `/contacts/contacts/exportSave` 或 `/contacts/companies-export` 返回的任务 `id`） | 客户端以 `Record<string, unknown> \| undefined` 读取并映射为 `ExportTask`：`id`（契约注记称本接口原始返回主键名为 `_id`，客户端读 `r._id \|\| r.id`）、`table`、`status`（`EXPORT_STATUS`：`0`/其他=进行中、`1`=完成可下载、`2`=额度不足、`3`=数据为空、`9`=失败；终态判定 `isExportSettled` 覆盖 `1/2/3/9`）、`dataLength`、`downUrl`；无效 `id` 返回形态（`undefined` 抑或报错）、下载链接有效期及各终态实际返回**待核** | `references/contracts/apps/web/src/api/crm-export.ts`（`EXPORT_STATUS` L99–L104、`isExportSettled` L112、`ExportTask` L114–L121、`exportStatus` L125–L137） |
| `POST /contacts/export/history` | `{ current: number, pageSize: number, sort: Record<string, 1 \| -1>, filter: { owners?: string[] } }`（默认排序 `DEFAULT_EXPORT_SORT = { create_time: -1 }`；`filter` 为单数键，无导出人筛选时传 `{}`，`owners` 元素为成员 `userid`） | 契约声明返回 `PageResult<Record<string, unknown>> \| undefined`，客户端经 `toRecord` 归一为 `{ list: ExportRecord[], total: number }`；`ExportRecord` 含 `id`（读 `r.id \|\| r._id`）、`remark`、`status`、`userid`、`fieldLength`、`dataLength`、`times`（毫秒耗时）、`create_time`、`downUrl`；分页上限、可排序字段与团队成员数据可见性边界**待核** | `references/contracts/apps/web/src/api/crm-export.ts`（`ExportRecord` L141–L153、`toRecord` L155–L165、`ExportHistoryQuery` L167–L175、`listExportHistory` L177–L187）；`references/contracts/packages/core/src/pagination.ts`（`PageResult` L26–L30） |
| `POST /contacts/export/history-remark` | `{ id: string, remark: string }`（客户端对 `remark` 执行 `trim()`；客户端校验 `validateRemark` 非空且长度 `<= 64` 字符即 `REMARK_MAX`） | 契约声明返回 `unknown`（契约注记称客户端按外层信封 `success` 判定操作结果）；服务端对 `remark` 长度、空串及非本人导出记录修改权限的实际校验**待核** | `references/contracts/apps/web/src/api/crm-export.ts`（文件头 L15、`renameExportRecord` L189–L190、`REMARK_MAX` L217、`validateRemark` L219–L224） |
| `POST /contacts/export/histories-delete` | `{ ids: string[] }`（契约注记称单删与批删统一发送 `ids` 数组） | 契约声明返回 `unknown`；删除导出历史记录；空数组、含无效或他人记录 `id` 的服务端处理及是否同步清理下载文件**待核** | `references/contracts/apps/web/src/api/crm-export.ts`（`deleteExportRecords` L192–L194） |
| `POST /contacts/import/history` | `{ current: number, pageSize: number, sort: Record<string, 1 \| -1>, filter: { owners?: string[] } }`（默认排序 `DEFAULT_HISTORY_SORT = { create_time: -1 }`；`filter` 为单数键，无导入人筛选时传 `{}`） | 契约声明返回 `PageResult<Record<string, unknown>> \| undefined`，客户端经 `toRecord` 归一为 `{ list: ImportRecord[], total: number }`；`ImportRecord` 含 `id`（读取后端字段 `iid`）、`file_name`、`tags`（`string[]`）、`total`、`successCount`（读 `r.success`）、`failCount`（读 `r.fail`）、`status`（缺省回落 `1`）、`userid`、`create_time`、`downUrl`、`errors`（`ImportError[]`）；分页上限、错误明细截断规则与下属可见性**待核** | `references/contracts/apps/web/src/api/crm-import.ts`（`ImportRecord` L259–L272、`toRecord` L276–L288、`HistoryQuery` L290–L298、`listImportHistory` L300–L309）；`references/contracts/packages/core/src/pagination.ts`（`PageResult` L26–L30） |
| `POST /contacts/import/histories-delete` | `{ iids: string[] }`（主键数组名为全小写 `iids`；契约注记称单删与批删统一发送 `iids` 数组） | 契约声明返回 `unknown`；删除导入历史记录（不撤销已导入联系人）；空数组、无效 `iid` 或权限不足时的错误码**待核** | `references/contracts/apps/web/src/api/crm-import.ts`（`deleteImportHistory` L311–L313） |
| `POST /contacts/recycle/show` | `{ current: number, pageSize: number, filter: RecycleFilter, sort: Record<string, 1 \| -1> }`；`filter` 由 `recycleFilter(q, "contacts")` 生成，固定 4 键 `{ keyword: string, tags: string[], owners: string[], deleteTime: string }`（`deleteTime` 为 `RECYCLE_TIME_PRESETS` 11 档关键字或 `YYYY-MM-DD`，空串表示不限） | 契约声明返回 `ListResult<ContactRow>`（`{ current?, total?, list?, relation?: "eq" \| "gte" }`）；分页上下限、返回行中删除时间／操作人字段名及非法 `deleteTime` 服务端报错行为**待核** | `references/contracts/packages/api-client/src/crm.ts`（`listRecycleContacts` L173–L179，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`RecycleQuery` L551–L554、`ContactRow` L479–L507、`ListResult` L520–L522）；`references/contracts/packages/core/src/crm-recycle.ts`（`RECYCLE_TIME_PRESETS` L2–L14、`RecycleFilter` L18–L23、`recycleFilter` L26–L76） |
| `POST /contacts/recycle/restore` | `{ selectKeys: string[], selectOption: "current" \| "front" \| "all", selectTotal: number, filter: RecycleFilter, sort: Record<string, 1 \| -1>, replace: boolean, verify: boolean }`；契约注记明确 `selectKeys` 为回收站记录 `_id`（非联系人业务 `cid`），`replace` 与 `verify` 缺省均为 `false` | 契约声明异步返回 `{ backendId?: string }`；从回收站批量恢复联系人（`replace` 控制同邮箱覆盖、`verify` 控制恢复时验证邮箱）；误传 `cid` 行为、`replace`/`verify` 实际生效与额度扣减、批量上限**待核** | `references/contracts/packages/api-client/src/crm.ts`（`restoreRecycleContacts` L181–L191，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`BaseParams` L396–L408）；`references/contracts/packages/core/src/crm-recycle.ts`（`recycleFilter` L26–L76） |
| `POST /contacts/recycle-companies` | `{ current: number, pageSize: number, filter: RecycleFilter, sort: Record<string, 1 \| -1> }`；`filter` 由 `recycleFilter(q, "companies")` 生成，`sort` 经 `companyRecycleSort` 将 `name`→`orgName`、`country_code`→`countryCode` | 契约声明返回 `ListResult<CompanyRow>`；客户端 `listRecycleCompanies` 将返回行补齐 `name: row.name ?? row.orgName` 与 `country_code: row.country_code ?? row.countryCode`；实际返回字段名、分页上限与排序校验**待核** | `references/contracts/packages/api-client/src/crm.ts`（`listRecycleCompanies` L193–L208，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`RecycleQuery` L551–L554、`CompanyRow` L535–L547）；`references/contracts/packages/core/src/crm-recycle.ts`（`recycleFilter` L26–L76、`companyRecycleSort` L78–L84） |
| `POST /contacts/recycle-companies-restore` | `{ selectKeys: string[], selectOption: "current" \| "front" \| "all", selectTotal: number, filter: RecycleFilter, sort: Record<string, 1 \| -1>, replace: boolean, verify: false }`（`selectKeys` 为公司记录 `_id`，`sort` 经 `companyRecycleSort` 映射，`replace` 缺省 `false`，`verify` 固定 `false`） | 契约声明异步返回 `{ backendId?: string }`；从回收站批量恢复客户公司；`replace` 冲突判定键（域名抑或名称）、是否连带恢复原关联联系人及批量上限**待核** | `references/contracts/packages/api-client/src/crm.ts`（`restoreRecycleCompanies` L210–L219，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm-recycle.ts`（`recycleFilter` L26–L76、`companyRecycleSort` L78–L84） |
| `POST /contacts/tags-list` | `{ type: TagType }`（`TagType` 7 值：`"contacts" \| "company" \| "phone" \| "extMap" \| "clues" \| "mail" \| "extGoogleSearch"`；邮件侧 `listMailTags` 固定传 `{ type: "mail" }`） | 契约声明返回 `Record<string, unknown>[] \| undefined`，客户端经 `normalizeTag` 归一为 `TagItem[]`（`{ id, name, folder, parent, color, description, userid, create_time }`，目录与标签同表扁平返回、`folder` 缺省 `false`、`parent` 缺省 `"0"`）；邮件侧 `listMailTags` 过滤 `!tag.folder`；各 `TagType` 实际返回形态、排序与 `mail` 内置标签判定规则**待核** | `references/contracts/apps/web/src/api/tags.ts`（`listTags` L20–L23）；`references/contracts/apps/web/src/api/mail.ts`（`listMailTags` L50–L55）；`references/contracts/packages/core/src/tags.ts`（`TAG_TYPES` L20–L30、`TagItem` L32–L47、`normalizeTag` L50–L63） |
| `POST /contacts/tags-add` | `{ type: TagType, name: string, color: string, parent: string, description: string }`（客户端对 `name` 执行 `trim()`；`parent` 为所属目录 ID 或根哨兵 `ROOT_DIR = "0"`；`color` 为完整 hex 如 `#1677ff`；客户端 `validateTag` 校验 `name` 非空且 `<= 64` 字符即 `TAG_NAME_MAX`、`color` 非空） | 契约声明返回 `{ id?: string } \| undefined`（新建标签 ID）；同 `type` 重名校验、标签数量上限、`color` 格式校验与无效 `parent` 处理**待核** | `references/contracts/apps/web/src/api/tags.ts`（`ROOT_DIR` L13、`TagDraft` L27–L33、`addTag` L53–L60、`TAG_NAME_MAX` L260、`validateTag` L262–L269） |
| `POST /contacts/tags-save` | 复用于编辑标签与编辑目录两种形态：编辑标签传 `{ type: TagType, id: string, name: string, color: string, parent: string, description: string }`；编辑目录（`saveTagFolder`）传 `{ type: TagType, id: string, name: string, description: string }`（不带 `color` 与 `parent`） | 契约声明返回 `unknown`；更新既有标签或目录属性；通过 `tags-save` 修改 `parent` 换目录的服务端行为、重名校验及编辑不存在 `id` 的错误码**待核** | `references/contracts/apps/web/src/api/tags.ts`（`saveTag` L62–L70、`FolderDraft` L72–L76、`saveTagFolder` L88–L95） |
| `POST /contacts/tags-dir-add` | `{ type: TagType, name: string, description: string }`（客户端对 `name` 执行 `trim()`，`validateFolder` 校验非空；不含 `parent` 与 `color`，契约注记称服务端目录仅支持一层） | 契约声明返回 `unknown`；新建标签目录；是否返回新建目录 `id`、目录名长度／重名限制与目录数量上限**待核** | `references/contracts/apps/web/src/api/tags.ts`（`FolderDraft` L72–L76、`addTagFolder` L80–L86、`validateFolder` L271–L276） |
| `POST /contacts/tags-sort` | `{ dirId: string, ids: string[] }`（同层标签排序与换目录共用本接口：`dirId` 为目标目录 ID 或根哨兵 `"0"`，`ids` 仅包含该目录内的标签 ID，排除目录行本身；换目录时客户端先经 `tagsAfterMove` 计算目标目录移动后的完整标签 ID 列表再提交） | 契约声明返回 `unknown`；按 `ids` 顺序重排 `dirId` 内标签并将不在原目录的标签移入 `dirId`；`ids` 混入目录 ID 或跨 `type` ID、或仅传子集时的服务端覆盖行为**待核** | `references/contracts/apps/web/src/api/tags.ts`（`sortTags` L107–L112、`tagsAfterMove` L118–L130、`moveTags` L132–L133）；`references/contracts/packages/core/src/tags.ts`（文件头 L8–L12） |
| `POST /contacts/tags-dirs-sort` | `{ ids: string[] }`（目录 ID 有序数组，不含 `type` 与 `dirId`） | 契约声明返回 `unknown`；调整目录间排序顺序；传入非目录 ID、缺失部分目录或跨 `type` 混传时的服务端行为**待核** | `references/contracts/apps/web/src/api/tags.ts`（`sortTagFolders` L114–L116） |
| `POST /contacts/tags-all-stats` | `{ type: TagType }` | 契约声明返回 `{ id?: string, parent?: string, count?: number }[] \| undefined`（客户端 `tagStats` 收敛为 `Map<string, number>`，目录计数由 `countOf` 按子标签之和在前端汇总）；大数据量下超时／缓存行为与目录行是否独立返回计数**待核** | `references/contracts/apps/web/src/api/tags.ts`（`tagStats` L137–L146、`countOf` L158–L169） |
| `POST /contacts/tags-one-stats` | `{ type: TagType, id: string }`（单条标签 ID） | 契约声明返回 `{ count?: number } \| undefined`（客户端 `tagStatOne` 归一为数字，缺省 `0`）；传入目录 ID 或不存在标签 ID 时的返回值与错误码**待核** | `references/contracts/apps/web/src/api/tags.ts`（`tagStatOne` L148–L151） |
| `POST /contacts/tags-some-stats` | `{ type: TagType, ids: string[] }`（多条标签 ID 数组） | 契约声明返回 `{ count?: number }[] \| undefined`（客户端 `tagStatSome` 将数组各项 `count` 求和）；多标签存在交叉命中记录时后端返回的是逐标签计数（直接求和含重复）抑或去重计数，以及空数组行为**待核** | `references/contracts/apps/web/src/api/tags.ts`（`tagStatSome` L153–L156） |

### 证据状态

- **实测已核**：`POST /contacts/contacts/import-status`（`{ iid }`）在导入链实测中返回任务行，导入联系人实存（出处：第十章发布线实测记录／批三记录；未覆盖具体 `status` 码值切换与 `errorLogs` 明细）。本章其余 36 个接口未直调。
- **契约有据**（下列各项的逐项出处见本章各行出处列）：含 `ListQuery` + `viewId: "all"`、`findContactByEmail` `pageSize: 10` 注记、`BaseParams` 9 键与 `FRONT_MAX = 10000`、多套主键口径（正常联系人 `cid`／公司 `_id`／单条公司 `id`／回收站 `_id`／导入 `iid` 与 `iids`／导出 `id`、`_id` 与 `ids`）、`TagAction`、`/contacts/contacts/sequence-add` 区别于 `/sequences/contact-add` 与空 `seqIds` 报错注记、`ExportFieldScope`/`EXPORT_FORMAT = "csv"`/`exportScopeParams`/`ExportQuota`/`EXPORT_STATUS` 四终态与 `ExportRecord`、`REMARK_MAX = 64`、`ImportStatus` 字段映射与 `IMPORT_ERROR_CODES`/`ImportRecord`、导出导入历史与回收站单数 `filter` 口径、`RecycleFilter` 与 `RECYCLE_TIME_PRESETS`（11 档）/`companyRecycleSort`、`TAG_TYPES`（7 值）/`ROOT_DIR = "0"`/`TagItem` 两层扁平树/`tags-save` 复用标签与目录/`tags-sort` 复用排序与换目录/`TAG_NAME_MAX = 64`、`EmailContact` 空对象 `{}` 判定、以及 `mailToOptions` `escapeRegExp` 正则转义注记（出处：`references/contracts/packages/api-client/src/crm.ts`；`references/contracts/packages/api-client/src/crm-company.ts`；`references/contracts/packages/api-client/src/crm-contact.ts`；`references/contracts/packages/core/src/crm.ts`；`references/contracts/packages/core/src/crm-recycle.ts`；`references/contracts/packages/core/src/tags.ts`；`references/contracts/packages/core/src/pagination.ts`；`references/contracts/packages/core/src/mail.ts`；`references/contracts/apps/web/src/api/crm.ts`；`references/contracts/apps/web/src/api/crm-company.ts`；`references/contracts/apps/web/src/api/crm-export.ts`；`references/contracts/apps/web/src/api/crm-import.ts`；`references/contracts/apps/web/src/api/tags.ts`；`references/contracts/apps/web/src/api/mail.ts`）。
- **实测待核**：除 `import-status` 任务行返回外的全部 36 个接口服务端实际校验、返回体结构、错误码、分页／批量上限与异步后台执行结果；`contacts/show` 与 `companies/show` 传非 `"all"` `viewId` 与 `pageSize < 10` 行为；`contact-info`/`contact/delete` 误传 `_id` 与权限边界；`export-quota`/`export-status`/`export/history*` 终态、备注长度与删除清理行为；`import-status` 各 `status` 码值（`0`/`1`/`2`）与 `errorLogs` 完整码表、`import/history*` 分页与删除权限；`recycle/*` 与 `recycle-companies*` 的 `_id` 校验、`replace`/`verify` 生效规则与非法 `deleteTime` 报错；`tags-*` 全部 9 接口的重名校验、数量上限、排序与换目录边界及 `tags-some-stats` 交叉计数口径；`email-info` 大小写与未命中返回形态；`mail-to-options` 空关键词、返回上限与未转义正则输入的服务端行为。

## 第十三章 字段管理与列配置（`/fields/*`）

本章覆盖经随包目录全量对账确认的全部 11 个 `/fields/*` 接口（各行契约组包依据见本章表格出处列）：字段字典与模板可用变量读取 3 个（`/fields/field-list`、`/fields/contacts-fields`、`/fields/company-fields`）、列显隐与表单字段顺序配置 3 个（`/fields/field-index-list`、`/fields/save-columns-config`、`/fields/delete-columns-config`）、列表列宽配置 2 个（`/fields/get-config`、`/fields/save-fields-config`），以及自定义字段增改删 3 个（`/fields/field/create`、`/fields/field/update`、`/fields/field/delete`）。其中 `POST /fields/company-fields` 与 `POST /fields/field-list` 已吸收发布线 2026-12-05 实测记录，其余 9 个接口未直调，仅做契约组包分析并标**待核**。

### 核心概念与共性口径

- **`belongTo` 单复数与跨接口枚举差异**：`/fields/*` 族接口对联系人与公司的 `belongTo` 取值并不统一，分为四类口径（契约依据：`references/contracts/packages/core/src/fields.ts` L15–L18；`references/contracts/packages/core/src/crm.ts` L106–L111；`references/contracts/packages/api-client/src/crm.ts` L78–L101；`references/contracts/packages/api-client/src/crm-contact.ts` L39–L67；`references/contracts/packages/api-client/src/crm-company.ts` L11–L49；`references/contracts/apps/web/src/api/crm-detail-fields.ts` L4–L20；`references/contracts/apps/web/src/api/content.ts` L422–L432）：
  - **自定义字段维护族**（`/fields/field/create`、`/fields/field/update`、`/fields/field/delete`）与**模板可用变量族**（`/fields/contacts-fields`、`/fields/company-fields`）使用单数 `FieldOwner = "contact" | "company"`（契约注记明确该族用单数、区别于 `field-list` 族复数）。
  - **列显隐与表单顺序族**（`/fields/field-index-list`、`/fields/save-columns-config`、`/fields/delete-columns-config`）对联系人使用**复数 `"contacts"`**、对公司使用**单数 `"company"`**。
  - **字段字典**（`/fields/field-list`）经 `fieldListBelongTo(viewType)` 将 `ViewType` 映射为 `belongTo`：`"searchCompany"`→`"company"`、`"companyDbSearch"`→`"dbSearchCompany"`，其余 `ViewType`（`"contacts"`、`"linkedinCompany"`、`"saleTask"`、`"extMap"`、`"extGoogleSearch"`）原样透传。
  - **列宽保存**（`/fields/save-fields-config`）在调用方未显式传 `scope` 时，客户端将 `viewType === "contacts"` 转为**单数 `"contact"`**，其余走 `fieldListBelongTo(viewType)`；**列宽读取**（`/fields/get-config`）直接透传调用方 `scope`。
- **`saveType` 作用域矩阵**：`FieldScope = "show" | "read" | "create" | "update" | "modify"`，依次对应列表展示（`show`）、全部可选（`read`）、新建表单（`create`）、详情可改（`update`）、批量修改（`modify`）（契约依据：`references/contracts/packages/core/src/crm.ts` L100–L104）。
- **自定义字段复合主键与组包校验规则**：自定义字段以 `(belongTo, dataIndex)` 为事实复合主键（契约注记称 `fid` 存在但所有写操作均不携带）。字段设置页 `VALUE_TYPES` 声明 7 种值类型：`"text" | "textarea" | "digit" | "percent" | "date" | "dateTime" | "select"`（不含 `core/crm.ts` `ValueType` 中的 `"money"` 与 `"boolean"`）。`multi` 的客户端口径为：`toRow` 兼容布尔与数字输入并对外归一为布尔，`fieldBody` 出站编码为字符串 `"1"` / `"0"`（服务端实际存储形态待核）。`fieldBody` 仅在 `valueType === "select"` 时下发 `multi` 与 `options`（`{ label, value }[]`），非 `select` 字段不下发此二键；编辑既有字段时 `fieldBody` 下发 `title`、`dataIndex`、`belongTo`（及 `select` 时的 `multi`/`options`），不下发 `valueType`（契约注记称归属与类型创建后不可改）。客户端 `validateField` 校验 `title` 去空格后非空且 `<= 32` 字符（`FIELD_TITLE_MAX`）、`select` 备选项非空且无空白或重名 `label`；`titleTaken` 校验同 `belongTo` 下标题不重名；`canEditField` 允许编辑 `source === "custom"` 或 `valueType === "select" && setOptions`，`canDeleteField` 仅允许删除 `source === "custom"`（契约依据：`references/contracts/packages/core/src/fields.ts` L1–L185）。
- **系统内置字段与用户自定义字段区分口径（契约固定定义 vs 当前账号样本）**：随包契约以 `FieldRow.source`（`"system" | "custom"`，客户端 `toRow` 按 `r.source === "system"` 归为系统内置字段、其余归为用户自定义字段）区分系统内置字段与用户自定义字段；`setOptions` 仅为 `select` 字段的备选项编辑能力标记（内置字段开启后允许改备选项），不作来源判别依据；随包契约未硬编码各实体的全量系统内置固定字段清单，固定字段定义仅限契约显式声明部分（如 `core/src/crm.ts` 点名 `items` 承载的 `tags`、`userid`）。服务端各字段读取接口（`/fields/field-list`、`/fields/contacts-fields`、`/fields/company-fields`）返回的行集合可能包含系统内置字段及账号配置的用户自定义字段，具体取决于接口、请求与账号配置，实测返回的行集合与条数仅属**当前测试账号样本口径**，不构成全量固定清单；字段设置归一以 `source` 为准；各读取接口返回行中 `source` 键的来源语义未有对应契约原文支持，逐行拆分均标**待核**（契约依据：`references/contracts/packages/core/src/fields.ts` L45–L58、L88–L98、L152–L160；`references/contracts/packages/core/src/crm.ts` L83–L93）。
- **公司字段历史别名（键名映射，非字段来源口径）**：`core/src/crm-company.ts` 点名公司历史别名映射 `name`→`orgName`、`country_code`→`countryCode`，仅为同一字段的新旧键名对应关系，不构成系统内置／用户自定义的区分依据。
- **公司字段历史别名映射**：客户端读取公司 `/fields/field-index-list`（`create`/`show`/`update`）返回数组后，经 `companyFields` 将历史别名 `name`→`orgName`、`country_code`→`countryCode` 并去重（契约依据：`references/contracts/packages/core/src/crm-company.ts` L3–L17；`references/contracts/packages/api-client/src/crm-company.ts` L16–L18、L33–L35；`references/contracts/apps/web/src/api/crm-detail-fields.ts` L11–L13）。

### 接口参数索引表（11 个接口）

| 接口路径 | 请求体组包 | 响应与行为 | 契约出处 |
| --- | --- | --- | --- |
| `POST /fields/field-list` | `{ belongTo: string, saveType: "show" \| "read" \| "create" \| "update" \| "modify" }`；客户端经 `fieldListBelongTo(viewType)` 映射 `belongTo`（`"searchCompany"`→`"company"`、`"companyDbSearch"`→`"dbSearchCompany"`，其余 `ViewType` 原样透传） | 契约声明返回 `FieldItem[]`（`{ title?, dataIndex?, valueType?, options?, multi?, items?, editable?, width?, importAble? }`，未声明固定字段清单与 `source` 键）；契约注记称本接口为列字段字典，与筛选器可选字段接口 `POST /views/view-fields` 相互独立且值域不完全一样；发布线 2026-12-05 实测 `{ belongTo: "companies", saveType: "list" }` 成功返回空数组 `[]`（本次空样本无行可拆），属**当前测试账号样本口径**（行集合可能随接口、请求及账号配置变化，不构成全量固定清单）；其余 `belongTo` × `saveType` 组合的返回行集合、系统内置／用户自定义字段逐行拆分（读取接口 `source` 键语义待核；归类规则见本章「系统内置字段与用户自定义字段区分口径」段）及与 `view-fields` 的并列差异**待核** | `references/contracts/packages/api-client/src/crm.ts`（`listFields` L78–L82，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`FieldItem` L77–L98、`FieldScope` L100–L104、`fieldListBelongTo` L106–L111）；`references/contracts/apps/web/src/api/hooks.ts`（`useFields` L519–L525）；发布线 2026-12-05 实测记录 |
| `POST /fields/contacts-fields` | `{ belongTo: "contact", saveType: "read" }`（单数 `"contact"`） | 契约声明返回 `FieldOption[] \| undefined`（客户端 `listContactFields` 回落为 `[]`），元素结构仅声明 3 键 `{ title: string, dataIndex: string, valueType?: string }`，未声明固定字段清单，用于邮件模板／内容模块可用联系人变量字段选择；省略或变更 `belongTo`/`saveType` 时的服务端行为、返回行集合及系统内置／用户自定义字段逐行拆分（读取接口 `source` 键语义待核；归类规则见本章「系统内置字段与用户自定义字段区分口径」段）**待核** | `references/contracts/apps/web/src/api/content.ts`（`FieldOption` L417–L421、`listContactFields` L422–L426） |
| `POST /fields/company-fields` | `{ belongTo: "company", saveType: "read" }`；发布线 2026-12-05 实测：`{}` 返回 HTTP 422（`"belongTo" is required`）、仅传 `{ belongTo: "company" }` 返回 HTTP 422（`"saveType" is required`）、两键按记录取值齐备后成功（仅传 `saveType` 的情形未测待核） | 分层口径：**契约类型声明**返回 `FieldOption[] \| undefined`（客户端 `listCompanyFields` 回落为 `[]`），仅声明 3 键 `{ title: string, dataIndex: string, valueType?: string }`，未声明固定字段清单，用于邮件模板／内容模块可用公司变量字段选择；**发布线 2026-12-05 实测样本口径** `{ belongTo: "company", saveType: "read" }` 成功，返回行集合属**当前测试账号样本**（行集合可能随接口、请求及账号配置变化，不构成全量固定清单），实测行含 `dataIndex`、`fid`、`idx`、`title`、`belongTo`、`source`、`uid` 等键（含 `source` 键，多于契约 `FieldOption` 3 键声明）。因本次实测记录未逐行留存各行 `source` 取值，该样本中系统内置与用户自定义字段的具体拆分及与 `field-list` 差异**待核**（证据限制同本章「实测待核」段：未逐行留存 `source` 取值、读取接口 `source` 键语义待核、逐行拆分待核；归类规则见本章「系统内置字段与用户自定义字段区分口径」段） | `references/contracts/apps/web/src/api/content.ts`（`FieldOption` L417–L421、`listCompanyFields` L428–L432）；发布线 2026-12-05 实测记录 |
| `POST /fields/field-index-list` | `{ belongTo: "contacts" \| "company", saveType: "create" \| "show" \| "update" }`（联系人用复数 `"contacts"`、公司用单数 `"company"`；依次对应新建表单字段、列表展示列、详情页字段顺序） | 契约声明返回 `string[]`（字段 `dataIndex` 有序数组）；`belongTo === "company"` 时客户端经 `companyFields` 将历史别名 `name`→`orgName`、`country_code`→`countryCode` 并去重；服务端未配置过时的默认返回值与非法 `saveType` 行为**待核** | `references/contracts/packages/api-client/src/crm-company.ts`（`getCompanyCreateFields` L11–L19、`getCompanyListFields` L28–L36，经 `references/contracts/apps/web/src/api/crm-company.ts` 导出）；`references/contracts/packages/api-client/src/crm-contact.ts`（`getContactCreateFields` L39–L43、`getContactListFields` L52–L54，经 `references/contracts/apps/web/src/api/crm-contact.ts` 导出）；`references/contracts/apps/web/src/api/crm-detail-fields.ts`（`getDetailFieldIndices` L6–L14）；`references/contracts/packages/core/src/crm-company.ts`（`companyFields` L3–L17） |
| `POST /fields/save-columns-config` | `{ belongTo: "contacts" \| "company", saveType: "create" \| "show" \| "update", columns: string[] }`（`columns` 为目标字段 `dataIndex` 有序数组） | 契约声明返回 `unknown`；保存指定实体与作用域下的列显隐及字段排序配置；传入不存在的 `dataIndex`、空数组或必填系统列缺失时的服务端校验行为**待核** | `references/contracts/packages/api-client/src/crm-company.ts`（`saveCompanyCreateFields` L21–L26、`saveCompanyListFields` L38–L43，经 `references/contracts/apps/web/src/api/crm-company.ts` 导出）；`references/contracts/packages/api-client/src/crm-contact.ts`（`saveContactCreateFields` L45–L50、`saveContactListFields` L56–L61，经 `references/contracts/apps/web/src/api/crm-contact.ts` 导出）；`references/contracts/apps/web/src/api/crm-detail-fields.ts`（`saveDetailFieldIndices` L16–L17） |
| `POST /fields/delete-columns-config` | `{ belongTo: "contacts" \| "company", saveType: "show" \| "update" }`（用于重置列表列配置或详情字段配置为默认状态） | 契约声明返回 `unknown`；删除已保存的列／详情字段顺序配置以恢复默认；是否支持 `saveType: "create"` 及未配置时重复调用的行为**待核** | `references/contracts/packages/api-client/src/crm-company.ts`（`resetCompanyListFields` L45–L49，经 `references/contracts/apps/web/src/api/crm-company.ts` 导出）；`references/contracts/packages/api-client/src/crm-contact.ts`（`resetContactListFields` L63–L67，经 `references/contracts/apps/web/src/api/crm-contact.ts` 导出）；`references/contracts/apps/web/src/api/crm-detail-fields.ts`（`resetDetailFieldIndices` L19–L20） |
| `POST /fields/get-config` | `{ belongTo: string, saveType: "show" }`（`belongTo` 直接透传调用方 `scope`） | 契约声明返回 `{ fields?: ColumnWidthSettings } \| null`（`ColumnWidthSettings = Record<string, { width?: number }>`），客户端 `getColumnWidths` 归一为 `config?.fields ?? {}`；是否返回列宽之外的配置键及 `belongTo` 单复数兼容行为**待核** | `references/contracts/packages/api-client/src/crm.ts`（`getColumnWidths` L84–L93，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`ColumnWidthSettings` L113） |
| `POST /fields/save-fields-config` | `{ belongTo: string, saveType: "show", fields: Record<string, { width: number }> }`；客户端在未传 `scope` 时对 `viewType === "contacts"` 填单数 `"contact"`、其余走 `fieldListBelongTo(viewType)` | 契约声明返回 `unknown`；契约注记称仅写入 `show` 作用域列宽，不改动字段显隐、顺序与表单配置；`width` 合法数值范围、部分键更新是合并抑或整对象覆盖及服务端实测**待核** | `references/contracts/packages/api-client/src/crm.ts`（`saveColumnWidths` L95–L101，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`fieldListBelongTo` L107–L111、`ColumnWidthSettings` L113） |
| `POST /fields/field/create` | 经 `fieldBody(d)` 组包（`d.dataIndex` 为空）：`title: string`（`trim()`，客户端校验 `1`–`32` 字符）、`belongTo: "contact" \| "company"`（单数）、`valueType: "text" \| "textarea" \| "digit" \| "percent" \| "date" \| "dateTime" \| "select"`；仅当 `valueType === "select"` 时附加 `multi: "1" \| "0"` 与 `options: { label: string, value: string }[]` | 契约声明返回 `unknown`；服务端是否返回自动生成的 `dataIndex`、单实体自定义字段数量上限、同 `belongTo` 重名 `title` 及非 `select` 传 `options` 的服务端校验行为**待核** | `references/contracts/packages/api-client/src/fields.ts`（`createField` L12–L13，经 `references/contracts/apps/web/src/api/fields.ts` 导出）；`references/contracts/packages/core/src/fields.ts`（`FieldOwner` L16、`VALUE_TYPES` L21–L29、`hasOptions` L37、`fieldBody` L134–L148、`FIELD_TITLE_MAX` L162、`validateField` L164–L177、`titleTaken` L180–L185） |
| `POST /fields/field/update` | 经 `fieldBody(d)` 组包（`d.dataIndex` 非空）：`title: string`（`trim()`）、`dataIndex: string`、`belongTo: "contact" \| "company"`（单数）；仅当 `valueType === "select"` 时附加 `multi: "1" \| "0"` 与 `options: { label: string, value: string }[]`；客户端不下发 `valueType`（契约注记称创建后不可改，编辑既有选项时保留原 `value` 仅改 `label`） | 契约声明返回 `unknown`；内置字段（`source === "system"`）仅允许修改带 `setOptions` 标记的 `select` 备选项（客户端规则 `canEditField`）；服务端对修改内置字段 `title`、变更 `valueType` 或删除已有选项值时的实际处理**待核** | `references/contracts/packages/api-client/src/fields.ts`（`updateField` L15–L16，经 `references/contracts/apps/web/src/api/fields.ts` 导出）；`references/contracts/packages/core/src/fields.ts`（`FieldOptionItem` L39–L43、`fieldBody` L133–L148、`canEditField` L156–L157、`validateField` L164–L177） |
| `POST /fields/field/delete` | `{ belongTo: "contact" \| "company", dataIndex: string }`（单数 `belongTo`；不传 `fid`） | 契约声明返回 `unknown`；客户端 `canDeleteField` 仅允许删除 `source === "custom"` 自定义字段；删除后既有联系人／公司记录中该字段历史数据的保留或清理行为、以及删除内置字段的服务端错误码**待核** | `references/contracts/packages/api-client/src/fields.ts`（`deleteField` L18–L22，经 `references/contracts/apps/web/src/api/fields.ts` 导出）；`references/contracts/packages/core/src/fields.ts`（`fieldKey` L60–L62、`canDeleteField` L159–L160） |

### 目录对账注记

随包 `references/api-catalog.json` 中 `/fields/*` 前缀实有上述 11 个接口，无第 12 条 `/fields/*` 路径（字段管理页全量字段列表读取接口路径为 `POST /settings/fields/show`，`references/contracts/packages/api-client/src/fields.ts` L7–L10，归属 `/settings/*` 前缀，未计入 `/fields/*` 统计）。

### 证据状态

- **实测已核（样本口径）**：`POST /fields/company-fields`（本次测试中 `{}` 返回 422 报缺 `belongTo`、仅传 `{ belongTo: "company" }` 返回 422 报缺 `saveType`、两键齐备后成功，仅传 `saveType` 的情形未测待核；`{ belongTo: "company", saveType: "read" }` 成功，返回数组单项含 `dataIndex`/`fid`/`idx`/`title`/`belongTo`/`source`/`uid` 等键，多于契约 `FieldOption` 3 键声明）与 `POST /fields/field-list`（`{ belongTo: "companies", saveType: "list" }` 成功返回空数组 `[]`，空样本无行可拆）（出处：发布线 2026-12-05 实测记录）。上述两接口实测返回的行集合均为**当前测试账号样本口径**（行集合可能随接口、请求及账号配置变化，不构成全量固定清单）；`company-fields` 实测行虽包含 `source` 键，但实测记录未逐行留存各行 `source` 取值，且读取接口 `source` 键语义待核、逐行拆分待核（归类规则见本章「系统内置字段与用户自定义字段区分口径」段；样本逐行拆分及取值留存情况见本章「实测待核」段）。本章其余 9 个接口未直调。
- **契约有据**（下列各项的逐项出处见本章各行出处列）：四类 `belongTo` 单复数与 `fieldListBelongTo` 映射口径、`FieldScope` 5 档 `saveType`、`companyFields` 历史别名映射、列宽保存 `fields: Record<string, { width: number }>` 结构、`FieldOwner` / `VALUE_TYPES`（7 值）/`fieldBody`（`select` 才下发 `multi: "1" | "0"` 与 `options`，编辑不下发 `valueType`）/`validateField`（`FIELD_TITLE_MAX = 32`）/`canEditField`/`canDeleteField` 规则，以及字段设置客户端按 `FieldRow.source`（`"system" | "custom"`）归类系统内置与用户自定义字段的契约口径（读取接口 `source` 键语义待核；样本逐行拆分及取值留存情况见本章「实测待核」段；随包契约未提供各实体全量系统内置固定字段清单）（出处：`references/contracts/packages/core/src/fields.ts`；`references/contracts/packages/api-client/src/fields.ts`；`references/contracts/apps/web/src/api/fields.ts`；`references/contracts/packages/core/src/crm.ts`；`references/contracts/packages/api-client/src/crm.ts`；`references/contracts/packages/api-client/src/crm-company.ts`；`references/contracts/packages/api-client/src/crm-contact.ts`；`references/contracts/packages/core/src/crm-company.ts`；`references/contracts/apps/web/src/api/crm-detail-fields.ts`；`references/contracts/apps/web/src/api/content.ts`；`references/contracts/apps/web/src/api/hooks.ts`）。
- **实测待核**：其余 9 个未直调接口的服务端实际校验、错误码与返回体结构；`company-fields` 实测样本中系统内置／用户自定义字段逐行拆分明细（实测未逐行留存 `source` 取值，且读取接口 `source` 键语义待核）；`field-list` 各 `belongTo`（经 `fieldListBelongTo` 映射）× `saveType`（`show`/`read`/`create`/`update`/`modify`）组合的返回行集合、系统内置／用户自定义字段拆分及与 `/views/view-fields` 的差异；`contacts-fields` 校验、返回行集合及系统／自定义字段拆分；`field-index-list` 未配置默认返回与 `save-columns-config`/`delete-columns-config` 边界；`get-config`/`save-fields-config` 的 `belongTo` 单复数兼容与合并／覆盖语义；`field/create`/`update`/`delete` 的返回体、自定义字段数量上限、内置字段保护与历史数据清理行为。

## 第十四章 视图管理与筛选字段字典（`/views/*`）

本章覆盖全部 9 个 `/views/*` 接口（`/views/views-list`、`/views/views-pin`、`/views/views-pin-save`、`/views/view-config`、`/views/view-add`、`/views/view-save`、`/views/view-rename`、`/views/view-delete`、`/views/view-fields`），经随包 `references/api-catalog.json` 全量对账确认收录，各行契约组包依据见本章表格出处列。其中 `POST /views/views-list` 与 `POST /views/view-fields` 已吸收发布线 2026-12-05 实测记录，其余 7 个接口未直调，仅做契约组包分析并标**待核**；`POST /views/view-fields` 对应第一章「可筛字段完整清单由 `view-fields` 动态返回」的契约落点，本章专节记录该接口及其与第一章的对应关系。

### 核心概念与共性口径

- **视图类型枚举 `ViewType`（7 值）**：同一套 `/views/*` 接口以视图类型区分所属业务表：`ViewType = "contacts" | "searchCompany" | "companyDbSearch" | "linkedinCompany" | "saleTask" | "extMap" | "extGoogleSearch"`，其中 AI 企业库对应常量 `VIEW_TYPE_COMPANY = "companyDbSearch"`（契约依据：`references/contracts/packages/core/src/crm.ts` L22–L32；`references/contracts/apps/web/src/api/refine.ts` L17–L18）。
- **内置视图哨兵 `ALL_VIEW = "all"` 与固定上限 `PINNED_VIEW_MAX = 6`**：`"all"` 为内置「全部」视图哨兵 ID（`refine.ts` 亦定义 `ALL_VIEW_ID = "all"`）。契约注记称 `views-pin` 返回数组可能混入 `viewId === "all"`，客户端 `listPinnedViews` 过滤剔除；`views-pin-save` 在 `viewIds` 为空数组时由客户端兜底发送 `["all"]`；客户端 `useCrmViewConfig` 在 `viewId === "all"` 时禁用请求（契约注记称「全部」为前端插入页签，无服务端配置可取）（契约依据：`references/contracts/packages/core/src/crm.ts` L57–L61；`references/contracts/packages/api-client/src/crm.ts` L37–L48；`references/contracts/apps/web/src/api/hooks.ts` L501–L508；`references/contracts/apps/web/src/api/refine.ts` L20–L21）。
- **参数名例外 `viewType`**：其余 8 个 `/views/*` 接口的视图类型参数名均为 `type`，仅 `POST /views/views-pin-save` 使用 **`viewType`**；契约注记称误改为 `type` 会导致静默失效（属契约注记，服务端实测**待核**）（契约依据：`references/contracts/packages/core/src/crm.ts` L15；`references/contracts/packages/api-client/src/crm.ts` L43–L48）。
- **视图筛选与共享口径**：`view-add` 与 `view-save` 的 `logic`（`"and" | "or"`）与 `filters`（`FilterCondition[]`）沿用第一章定义的筛选 DSL；`shared` 共享范围为 `"private" | "team" | "everyone"`（契约依据：`references/contracts/packages/core/src/crm.ts` `ViewItem` L34–L40、`Logic` L117、`FilterCondition` L119–L126；`references/contracts/packages/api-client/src/crm.ts` L53–L66）。

### 接口参数索引表（9 个接口）

| 接口路径 | 请求体组包 | 响应与行为 | 契约出处 |
| --- | --- | --- | --- |
| `POST /views/views-list` | `{ type: ViewType }`（AI 企业库传 `{ type: "companyDbSearch" }`）；发布线 2026-12-05 实测：本次 `{}`（无 `type`）返回 HTTP 422「"type" 是必须的」，`{ type: "company" }` 返回 HTTP 200 `success: false`「视图类型错误」 | 契约声明返回 `ViewGroups`：`{ systemViews?: ViewItem[], mineViews?: ViewItem[], othersViews?: ViewItem[] }`，每项 `ViewItem` 含 `viewId?`、`name?`、`shared?: "private" \| "team" \| "everyone"`、`editable?`、`userid?`；发布线 2026-12-05 实测 `{ type: "companyDbSearch" }` 成功，该次返回 `data = { systemViews: [{ viewId: "all", name: "所有企业", userid: "system" }], mineViews: [], othersViews: [...] }`（当前测试账号该次样本，结构与契约 `ViewGroups` 声明相符）；其余 `ViewType` 实际返回的系统视图列表与团队共享可见性规则**待核** | `references/contracts/packages/api-client/src/crm.ts`（`listViewGroups` L34–L35，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/apps/web/src/api/refine.ts`（`VIEW_TYPE_COMPANY` L18、`listViews` L43–L44）；`references/contracts/packages/core/src/crm.ts`（`ViewType` L23–L32、`ViewItem` L34–L40、`ViewGroups` L42–L46）；发布线 2026-12-05 实测记录 |
| `POST /views/views-pin` | `{ type: ViewType }` | 契约声明原始返回 `ViewItem[] \| undefined`；客户端 `listPinnedViews` 过滤掉 `v.viewId === "all"`（契约注记称后端可能把 `"all"` 混在返回列表中）；返回顺序、未固定过时的默认返回与服务端上限**待核** | `references/contracts/packages/api-client/src/crm.ts`（`listPinnedViews` L37–L41，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`ViewItem` L34–L40、`ALL_VIEW` L61） |
| `POST /views/views-pin-save` | `{ viewType: ViewType, viewIds: string[] }`（**参数名为 `viewType` 而非 `type`**；客户端在 `viewIds` 为空时兜底发送 `["all"]`） | 契约声明返回 `unknown`；保存标签栏固定视图列表；客户端固定上限常量 `PINNED_VIEW_MAX = 6`，服务端实际数量上限、传 `type` 静默失效行为及含无效 `viewId` 时的处理**待核** | `references/contracts/packages/api-client/src/crm.ts`（`savePinnedViews` L43–L48，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（文件头 L15、`PINNED_VIEW_MAX` L58、`ALL_VIEW` L61） |
| `POST /views/view-config` | `{ viewId: string, type: ViewType }`（客户端 `useCrmViewConfig` 在 `viewId === "all"` 时不发起请求） | 契约声明返回 `ViewConfig`：`{ viewId?, name?, editable?, logic?: Logic, filters?: FilterCondition[], keyword?: string }`（`refine.ts` 同名声明不含 `keyword`）；传 `viewId: "all"` 或无权访问视图时的服务端响应与错误码**待核** | `references/contracts/packages/api-client/src/crm.ts`（`getViewConfig` L50–L51，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/apps/web/src/api/refine.ts`（`ViewConfig` L35–L41、`getViewConfig` L46–L47）；`references/contracts/apps/web/src/api/hooks.ts`（`useCrmViewConfig` L501–L508）；`references/contracts/packages/core/src/crm.ts`（`ViewConfig` L48–L55） |
| `POST /views/view-add` | `{ name: string, shared: "private" \| "team" \| "everyone", type: ViewType, logic: "and" \| "or", filters: FilterCondition[] }` | 契约声明返回新建的 `ViewItem`（`{ viewId?, name?, shared?, editable?, userid? }`）；视图名长度限制、重名校验、视图数量上限及 `shared` 权限边界**待核** | `references/contracts/packages/api-client/src/crm.ts`（`addView` L53–L59，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`ViewType` L23–L32、`ViewItem` L34–L40、`Logic` L117、`FilterCondition` L119–L126） |
| `POST /views/view-save` | `{ viewId: string, type: ViewType, logic: "and" \| "or", filters: FilterCondition[] }` | 契约声明返回 `unknown`；保存既有视图的筛选条件与逻辑；保存他人视图／系统视图（`editable: false`）的权限拒绝错误码、以及是否支持同时更新 `keyword` **待核** | `references/contracts/packages/api-client/src/crm.ts`（`saveView` L61–L66，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`Logic` L117、`FilterCondition` L119–L126） |
| `POST /views/view-rename` | `{ viewId: string, type: ViewType, name: string }` | 契约声明返回 `unknown`；重命名既有视图；名称长度／重名限制、对不可编辑视图或 `"all"` 调用的报错行为**待核** | `references/contracts/packages/api-client/src/crm.ts`（`renameView` L68–L69，经 `references/contracts/apps/web/src/api/crm.ts` 导出） |
| `POST /views/view-delete` | `{ viewId: string, type: ViewType }` | 契约声明返回 `unknown`；删除既有视图；删除已固定视图时是否自动从 `views-pin` 移除、删除共享视图或系统视图的权限行为**待核** | `references/contracts/packages/api-client/src/crm.ts`（`deleteView` L71–L72，经 `references/contracts/apps/web/src/api/crm.ts` 导出） |
| `POST /views/view-fields` | `{ type: ViewType }`（单键；AI 企业库传 `{ type: "companyDbSearch" }`，联系人／客户公司／领英／地图分别传 `"contacts"` / `"searchCompany"` / `"linkedinCompany"` / `"extMap"` 等；发布线 2026-12-05 实测 `{ type: "company" }` 亦可成功返回） | 分层口径：**契约类型声明**返回 `FieldItem[]`（9 个声明键及 `options`/`items` 双值域归一化口径见下节，契约未提供全量系统内置固定字段清单）；**发布线 2026-12-05 实测样本口径** `{ type: "company" }` 成功返回 19 项数组，该行集合属**当前测试账号样本**（行集合可能随接口、请求及账号配置变化，不构成全量固定清单），记录所列单项的键集合共 19 个（含 `source`、`setOptions` 两键，见下节；两键在本接口的语义待核）；因实测记录未逐行留存各行 `source` 取值，该 19 项样本中系统内置与用户自定义字段的具体拆分，以及其余 `ViewType`（含 `"companyDbSearch"`）的返回行集合、系统／自定义分布与候选值域均**待核** | `references/contracts/packages/api-client/src/crm.ts`（`listFilterFields` L74–L76，经 `references/contracts/apps/web/src/api/crm.ts` 导出）；`references/contracts/packages/core/src/crm.ts`（`ViewType` L23–L32、`ValueType` L66–L75、`FieldItem` L77–L98、`FieldChoice` L300–L304、`fieldChoices` L306–L326）；`references/contracts/packages/core/src/fields.ts`（`FieldRow.source` L53–L56）；`references/contracts/apps/web/src/api/hooks.ts`（`useFilterFields` L510–L517）；发布线 2026-12-05 实测记录 |

### `POST /views/view-fields` 契约详情、实测口径与第一章待核项回指

`POST /views/view-fields` 承担各业务表筛选器动态字段字典的读取职责：

- **请求体**：单键 `{ "type": ViewType }`（7 值枚举见本章核心概念；客户端 `useFilterFields` 缓存 `staleTime = 300000` 毫秒即 5 分钟；契约依据：`references/contracts/packages/api-client/src/crm.ts` L74–L76；`references/contracts/apps/web/src/api/hooks.ts` L510–L517）。
- **响应元素分层口径（契约类型声明键 vs 记录所列单项的键集合与当前账号样本口径）**：
  - **契约类型声明口径（`FieldItem` 9 键，`references/contracts/packages/core/src/crm.ts` L77–L98）**：
    - `title?: string`（中文列名）与 `dataIndex?: string`（字段机器键，即筛选条件 `FilterCondition.property`）。
    - `valueType?: ValueType`（9 值：`"text" | "textarea" | "digit" | "money" | "percent" | "select" | "date" | "dateTime" | "boolean"`），决定该字段在 `operatorsFor(valueType, type, property)` 下可用的合法算子集合，以及在 `valueArity` / `valueInput` 下的取值键形态（`value`、`values` 或无值）。
    - `options?: { label?: string; value?: string }[]`：契约原文注记（`core/src/crm.ts` `FieldItem` L82–L84）称只有用户自建的 `select` 字段才有此键，后端条件为 `valueType === 'select' && setOptions === '1'`。
    - `multi?: string | boolean`：自定义选择字段多选标记，旧接口使用字符串 `"1"` / `"0"`。
    - `items?: Record<string, unknown>[]`：契约注记称仅两个系统字段携带此键——`tags` 为标签表 `{ id, name, color }`（且后端 `getTagsItems` 未排除 `folder: true` 目录行，客户端 `fieldChoices` 过滤 `folder === true` 以避免选目录导致 0 命中），`userid` 为成员表 `{ userid, nickname }`；两种形状键名与 `options` 均不同，客户端统一经 `fieldChoices` 收敛为 `FieldChoice[]`（`{ value: string, label: string, color?: string }`，`packages/core/src/crm.ts` L291–L326）。
    - `editable?: boolean`、`width?: number`、`importAble?: boolean`（缺省按可导入处理）。
  - **记录所列单项键集合与当前账号样本口径（发布线 2026-12-05 实测）**：实测 `POST /views/view-fields` 传 `{ type: "company" }` 成功，返回 `data` 为 **19 项**数组，该返回行集合与条数属**当前测试账号样本口径**（行集合可能随接口、请求及账号配置变化，不构成全量固定字段清单）；记录所列单项的键集合共 **19 个**：`belongTo`、`create`、`dataIndex`、`editable`、`fid`、`icon`、`idx`、`importAble`、`items`、`multi`、`options`、`setOptions`、`show`、`source`、`title`、`uid`、`update`、`valueType`、`width`（在契约声明 9 键之外，记录所列单项还包含 `belongTo`、`create`、`fid`、`icon`、`idx`、`setOptions`、`show`、`source`、`uid`、`update` 10 个键；其中包含 `source` 与 `setOptions` 两键（两键在本接口的语义待核））。
  - **系统内置字段与用户自定义字段区分口径**：固定字段定义仅以随包契约声明为据（随包契约未提供各 `ViewType` 的全量系统内置固定字段静态清单，仅在 `FieldItem` 注记中显式点名 `items` 对应的 `tags`/`userid` 及 `options` 对应的用户自建 `select` 字段）；字段设置契约中客户端按 `FieldRow.source`（`"system" | "custom"`）归类系统内置与用户自定义字段；本接口实测行中虽出现 `source` 键，其在本接口的来源语义未有契约原文支持，标**待核**，不以 `setOptions` 判源。发布线 2026-12-05 对 `{ type: "company" }` 的实测记录仅留存总项数（19 项，当前测试账号样本）与记录所列单项的键集合，未逐行留存各行 `source` 取值，因此该 19 项样本中哪些属系统内置字段、哪些属用户自定义字段，以及其他 `ViewType` 的系统／自定义字段分布均标**待核**。

**第一章待核项在本章的落实情况回指**：第一章「可筛字段清单」与「字段字典来源事实」留存的三项待核点在本章状态如下：

1. **接口请求、响应契约结构与实测行键（本章已写实并分层，系统／自定义逐行拆分维持待核）**：`POST /views/view-fields` 的 `{ type }` 请求体、契约类型声明的 `FieldItem` 9 键、`options` 与 `items` 双值域形状差异及 `fieldChoices` 过滤 `folder: true` 规则已按包内契约写实；发布线 2026-12-05 对 `{ type: "company" }` 的实测结果（19 项当前测试账号样本、记录所列单项的键集合 19 个，不构成全量固定清单）已与契约声明分层入账，样本内系统内置／用户自定义字段逐行拆分标**待核**（归类规则与键语义边界见本章专节「系统内置字段与用户自定义字段区分口径」段）。
2. **`companyDbSearch` 动态返回行与 `email_size` 完整枚举（维持待核）**：发布线实测样本为 `{ type: "company" }`，`POST /views/view-fields`（`{"type": "companyDbSearch"}`）实际返回的 `dataIndex` 集合、系统内置／用户自定义字段逐行拆分、各字段 `valueType`，以及是否返回 `email_size` 完整区间枚举（第一章仅于返回行观察到 `"0"`、`"1-10"`、`"11-50"`），尚无该 `type` 的服务端实测样本，继续标**待核**（归类规则与读取接口键语义边界见本章专节「系统内置字段与用户自定义字段区分口径」段）。
3. **与 `POST /fields/field-list` 返回差异（契约有注记、并列实测维持待核）**：契约注记（`packages/api-client/src/crm.ts` L74、`apps/web/src/api/hooks.ts` L510）确认两接口相互独立且值域不完全一样，且请求体结构不同（`view-fields` 传 `{ type: "companyDbSearch" }`，`field-list` 传 `{ belongTo: "dbSearchCompany", saveType }`）；目前仅分别获得 `view-fields` `{ type: "company" }`（19 项当前测试账号样本）与 `field-list` `{ belongTo: "companies", saveType: "list" }`（空数组 `[]`，当前测试账号样本）的独立样本，同业务域两接口实际返回行集合（含系统内置与用户自定义字段）及值域的并列对照仍缺服务端实测，继续标**待核**。

### 证据状态

- **实测已核（`view-fields` 为样本口径）**：`POST /views/views-list`（本次 `{}` 返回 HTTP 422「"type" 是必须的」；`{ type: "company" }` 返回 HTTP 200 `success: false`「视图类型错误」；`{ type: "companyDbSearch" }` 成功，该次返回结构为 `systemViews` 含 `{ viewId: "all", name: "所有企业", userid: "system" }`、`mineViews: []`、`othersViews: [...]`，属当前测试账号该次样本）与 `POST /views/view-fields`（`{ type: "company" }` 成功返回 19 项数组，记录所列单项的键集合 19 个：`belongTo`、`create`、`dataIndex`、`editable`、`fid`、`icon`、`idx`、`importAble`、`items`、`multi`、`options`、`setOptions`、`show`、`source`、`title`、`uid`、`update`、`valueType`、`width`；该 19 项返回行集合属**当前测试账号样本口径**，行集合可能随接口、请求及账号配置变化，不构成全量固定清单，且实测记录未逐行留存各行 `source` 取值）（出处：发布线 2026-12-05 实测记录）。本章其余 7 个接口未直调。
- **契约有据**（下列各项的逐项出处见本章各行出处列）：含 `ViewType` 7 值枚举、`ALL_VIEW = "all"` 哨兵与 `PINNED_VIEW_MAX = 6`、`listPinnedViews` 过滤 `"all"` 与 `savePinnedViews` 空数组兜底 `["all"]`、`views-pin-save` 唯一参数名 `viewType`（非 `type`）静默失效注记、`useCrmViewConfig` 对 `"all"` 禁用、`ViewGroups` / `ViewItem` / `ViewConfig` 结构、`FieldItem` 9 键及 `options` / `items`（含 `tags` 目录行 `folder: true` 过滤）双值域 `fieldChoices` 归一化口径、固定字段定义仅限契约声明部分（契约未提供全量系统内置固定字段静态清单）与字段设置客户端按 `FieldRow.source` 归类系统内置／用户自定义字段的契约口径（`setOptions` 在该客户端用于 `select` 备选项编辑判断；各读取接口返回行中 `source` 键的来源语义与逐行拆分待核）、以及 `view-fields` 与 `field-list` 独立注记（出处：`references/contracts/packages/api-client/src/crm.ts`；`references/contracts/packages/core/src/crm.ts`；`references/contracts/packages/core/src/fields.ts`；`references/contracts/apps/web/src/api/crm.ts`；`references/contracts/apps/web/src/api/refine.ts`；`references/contracts/apps/web/src/api/hooks.ts`）。
- **实测待核**：其余 7 个未直调接口的服务端实际校验、错误码与返回体结构；`views-list` 其余 `ViewType` 系统视图与团队共享可见性；`views-pin-save` 传 `type` 静默失效与服务端固定数量上限；`view-config` 传 `viewId: "all"` 行为；`view-add`/`save`/`rename`/`delete` 权限边界、名称限制、视图数量上限与删视图联动固定栏行为；`view-fields` `{ type: "company" }` 19 项当前账号样本中系统内置／用户自定义字段逐行拆分明细（未逐行留存 `source` 取值、读取接口 `source` 键语义待核），以及其余 `ViewType`（含 `companyDbSearch` 及 `email_size` 枚举）的运行态返回行样本、系统／自定义分布及与 `/fields/field-list` 的同业务域并列差异对照。

## 第十五章 企业库其余接口（公司解析、发起评分、保存联系人与批量搜索任务，`/refine/*`）

本章覆盖 AI 企业库 `/refine/*` 前缀其余 10 个接口（连同第一章 `/refine/company-list`、第二章 `/refine/company-list-by-name` 与第十一章 `/refine/company-black`，随包 `references/api-catalog.json` 中全部 13 条 `/refine/*` 路径均已覆盖）：按名称解析公司 1 个（`/refine/company-info-by-name`）、企业库发起 AI 评分与保存联系人 2 个（`/refine/company-rating`、`/refine/company-save`），以及批量搜索任务管理 7 个（`/refine/task-create`、`/refine/task-list`、`/refine/task-info`、`/refine/task-status`、`/refine/task-rename`、`/refine/task-delete`、`/refine/tasks-delete`）。上述 10 条路径经随包 `references/api-catalog.json` 全量对账确认收录；本章 10 个接口中 `POST /refine/task-list` 已吸收发布线 2026-12-05 实测记录，其余接口未直调、仅做契约组包分析，服务端实际校验、错误码与返回体结构按各行标**待核**。

### 核心概念与共性口径

- **多套标识命名与时间格式并存**：批量搜索任务行主键为 `_id`，任务单条操作参数为 `taskId`、批量删除参数为复数 `taskIds`，而企业库结果行主键为 `id`（契约依据：`references/contracts/apps/web/src/api/prospect.ts` L12、L190–L191、L238–L251）。批量任务 `RefineTask.createAt` 为 **ISO 时间字符串**（Mongo Date 序列化），区别于客户保存记录 `create_time` 与评分任务 `create_time` 的毫秒时间戳（契约依据：`references/contracts/apps/web/src/api/prospect.ts` L11、L204–L205）。
- **「未知」拼写哨兵与负向扣点口径**：契约中「未知」统一拼写为 **`unkown`**（少字母 `n`），字段名同步写作 `unkownSave`、`unkownCost` 与 `contactVerifyStatus` 值域 `"unkown"`（契约依据：`references/contracts/apps/web/src/api/prospect.ts` L9、L198–L202；`references/contracts/packages/core/src/crm.ts` L574–L575）。`RefineTask` 的三档消费字段 `validCost`、`unkownCost`、`invalidCost` 在后端按**负数余额变化量**存储（契约注记：有效邮箱 `-2` 点/个、未知 `-1` 点/个、无效 `0`；点数为整数「点」，不除 100），客户端 `taskCostTotal` 对三项之和取 `Math.abs` 展示消费总额，`taskSaveTotal` 对 `validSave`/`unkownSave`/`invalidSave` 求和（契约依据：`references/contracts/apps/web/src/api/prospect.ts` L10、L13、L210–L220）。
- **批量搜索任务状态枚举与归一化**：`TaskStatus` 声明 9 个后端状态值：`"waiting" | "running" | "continue" | "finished" | "paused" | "aborted" | "deleted" | "domains" | "error"`；客户端 `taskStatusKey` 将 `"domains"` 归入 `"running"`、将 `"aborted"` 与 `"deleted"` 均归入 `"aborted"`，未命中时回落为 `"unknown"`（契约依据：`references/contracts/apps/web/src/api/prospect.ts` L159–L188）。
- **批量输入预处理函数与上限常量**：`TaskType = ProspectMode = "domain" | "name"`。契约提供两个文本预处理函数：`parseDomains` 将输入转小写、移除 `www.`、正则提取域名、去重并剔除 16 种文件后缀（`txt|php|js|doc|docx|xlx|xlsx|png|jpg|jpef|html|xml|pdf|ico|img|csv`，不剔除常见邮箱服务商域名）；`parseNames` 按换行拆分、`trim()`、保留长度 `>= KEYWORD_MIN`（`3`）的项并去重。契约另声明条数上限常量 `BATCH_MAX = 10000`；上述函数与上限在任务提交前是否被调用方实际执行，待核（契约依据：`references/contracts/apps/web/src/api/prospect.ts` L19、L22、L157、L255–L283）。
- **跨来源共用的发起 AI 评分请求体（`CreateRatingBody`）**：企业库（`/refine/company-rating`）、领英（`/search/linkedin-company-rating`）与评分结果重评（`/clues/rating-result-rating-again`）共用 `createRating(source, body)` 与 `ratingBody(form)` 组包，仅切换端点并叠加各来源的范围上下文字段。`CreateRatingBody` 固定携带 `product_id: string`、`forced: boolean`（`false` 智能扫描跳过已评分、`true` 全面扫描全部重评）、`ai_level: 3`（客户端固定写死 `3`）、`saveSelect: false`、`saveTags: string[]`（默认 `[]`）、`saveOption: "add" | "replace" | "nothing"`（默认 `"nothing"`）与 `otherParams: { excludeBlacklist: boolean, excludeCustomerCompany: boolean, excludeScoredCompany: boolean }`；当 `forced === true` 时客户端强制将 `otherParams.excludeScoredCompany` 置为 `false`。契约声明 AI 评分单价常量 `RATING_COST_PER_COMPANY = 1` 点/家（契约依据：`references/contracts/apps/web/src/api/rating.ts` L253–L309）。
- **跨来源共用的保存联系人请求体（`SaveContactsForm & SaveContactsContext`）**：企业库（`/refine/company-save`）、领英（`/search/linkedin-company-v2-save`）、评分结果（`/clues/rating-result-save-contacts`）与单公司背调（`/clues/domain-save-create`）共用 `saveContacts(source, body)`，按 `SAVE_ENDPOINT` 路由至对应端点。表单侧 `SaveContactsForm` 含 `companySave: true`、`companyTags: string[]`、`companyOption: "add" | "replace" | "del" | "nothing"`、`contactSave: true`、`contactTags: string[]`、`contactOption: "add" | "replace" | "del" | "nothing"`、`contactVerifyStatus: ("valid" | "unkown")[]`、`contactMaxCount: number`（客户端可选档位 `SAVE_MAX_COUNTS = [1, 3, 5, 10, 20, 50, 100, 200, 500, 1000]`）、`contactPositions: string[]`、`contactExcludes: string[]`；检索上下文侧 `SaveContactsContext` 含 `selectKeys: string[]`、`selectOption: "current" | "front" | "all"`、`selectTotal: number`、`selectSort: Record<string, 1 | -1>`、`filters: unknown[]`、`filter: Record<string, unknown>`、`keyword: string`、`logic: "and" | "or"` 及可选键 `refineTaskId?: string`（企业库任务或保存记录 `_id`）与 `taskId?: string`（评分结果页使用）。客户端预估上限 `estimateCost` 按 `COST_VALID = 2` 点/个、`COST_UNKOWN = 1` 点/个计算（两者全选按 `2` 计，两者都不选计 `0`）（契约依据：`references/contracts/packages/core/src/crm.ts` L558–L620；`references/contracts/packages/api-client/src/crm.ts` L221–L222）。

### 接口参数索引表（10 个接口）

| 接口路径 | 请求体组包 | 响应与行为 | 契约出处 |
| --- | --- | --- | --- |
| `POST /refine/company-info-by-name` | `{ name: string }`（单键；客户端与第二章联想接口共用输入长度常量 `KEYWORD_MIN = 3`、`KEYWORD_MAX = 512`） | 契约声明原始返回 `Partial<PreviewResult> \| undefined`，客户端 `resolveCompany` 归一为 `{ list: PreviewCompany[], domain: string }`（无分页信封）；`PreviewCompany` 声明 6 键 `{ id?, domain?, company_name?, country_code?, summary_zh?, emailCount? }`（下划线与驼峰混用）；契约注记称单个公司名称可能对应多家候选公司、保留完整 `list`；与 `/refine/company-list-by-name` 在匹配精度、返回上限及触发条件上的服务端差异**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`KEYWORD_MIN`/`KEYWORD_MAX` L22–L23、`PreviewCompany` L25–L33、`PreviewResult` L35–L39、`resolveCompany` L51–L57） |
| `POST /refine/company-rating` | `CreateRatingBody`（`product_id`、`forced`、`ai_level: 3`、`saveSelect: false`、`saveTags`、`saveOption`、`otherParams: { excludeBlacklist, excludeCustomerCompany, excludeScoredCompany }`）叠加企业库检索范围上下文（`selectOption`/`selectKeys`/`selectTotal`/`selectSort`/`filters`/`filter`/`keyword`/`logic` 及可选 `refineTaskId`，企业库行主键为 `id`） | 契约声明返回 `{ taskId?: string }`（异步评分任务 ID，归属 `/clues/rating-task-*` 管理面）；按企业库所选范围发起批量 AI 评分，契约注记单价 1 点/家；`saveSelect: true` 或 `ai_level` 非 `3` 时的服务端校验、`selectOption: "front" \| "all"` 数量上限与扣点／退点规则**待核** | `references/contracts/apps/web/src/api/rating.ts`（`RATING_COST_PER_COMPANY` L254、`RatingOtherParams` L256–L261、`CreateRatingBody` L263–L274、`RatingSource` L277、`RATING_ENDPOINT` L279–L284、`ratingBody` L286–L304、`createRating` L306–L309） |
| `POST /refine/company-save` | `SaveContactsForm & SaveContactsContext`（`SAVE_ENDPOINT.refine`；表单 10 键见核心概念，上下文含企业库 `selectKeys`（公司 `id` 数组）、`selectOption`、`selectTotal`、`selectSort`、`filters`、`filter`、`keyword`、`logic` 及可选 `refineTaskId`） | 契约声明返回 `{ id?: string }`（异步客户保存任务 ID，归属 `/clues/company-save-*` 管理面）；按公司筛选与职位包含／排除规则异步保存公司与联系人至通讯录；`companySave`/`contactSave` 传 `false` 的行为、`contactMaxCount` 越界校验、`contactPositions`/`contactExcludes` 匹配语义与实际扣点规则**待核** | `references/contracts/packages/api-client/src/crm.ts`（`saveContacts` L221–L222，经 `references/contracts/apps/web/src/api/crm.ts` L96 导出）；`references/contracts/packages/core/src/crm.ts`（`SAVE_MAX_COUNTS` L559、`COST_VALID` L562、`COST_UNKOWN` L564、`SaveContactsForm` L566–L579、`SaveContactsContext` L582–L596、`estimateCost` L603–L609、`SaveContactsSource` L612、`SAVE_ENDPOINT` L614–L620） |
| `POST /refine/task-create` | `{ type: "domain" \| "name", content: string, name: string }`（`content` 为多条域名或公司名文本；契约另提供 `parseDomains`/`parseNames` 预处理函数与条数上限常量 `BATCH_MAX = 10000`，`createTask` 本身透传请求体，提交前是否应用解析及上限以调用方为准、待核） | 契约声明返回 `{ taskId?: string }`；创建批量搜索任务并在后台异步解析；`content` 分隔符兼容规则、超 10000 条或空文本时的服务端错误码、`name` 长度与重名校验**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`TaskType` L157、`createTask` L235–L236、`parseDomains` L265–L268、`parseNames` L271–L280、`BATCH_MAX` L283）；`references/contracts/apps/web/src/api/hooks.ts`（`useCreateTask` L364–L370） |
| `POST /refine/task-list` | `TaskListQuery`：`{ current: number, pageSize: number, keyword?: string, filter?: { status?: string[], type?: string[], owners?: string[] }, sort?: Record<string, 1 \| -1> }`（此处列显式命名键；客户端类型另含顶层索引签名、允许额外顶层键，服务端是否识别待核；客户端 `useRefineTasks` 每 30 秒轮询刷新） | 契约声明返回 `PageResult<RefineTask>`；单项 `RefineTask` 声明 14 键：`{ _id?, name?, type?, status?, total?, validSave?, unkownSave?, invalidSave?, validCost?, unkownCost?, invalidCost?, createAt?, content?, userid? }`（`createAt` 为 ISO 串，三档 `Cost` 后端存负数余额变化量）；`pageSize` 上限、`filter.owners` 团队权限与 `sort` 可排字段**待核**；发布线 2026-12-05 实测 `{ current: 1, pageSize: 10 }` 成功返回 3 行，首行实测共 15 键：命中契约 14 键中的 13 键（缺 `content`），另含契约外 `__v`、`uid` 两键（当前测试账号样本） | `references/contracts/apps/web/src/api/prospect.ts`（`TaskStatus` L160–L169、`taskStatusKey` L172–L188、`RefineTask` L190–L208、`taskSaveTotal` L211–L212、`taskCostTotal` L219–L220、`TaskListQuery` L222–L229、`listRefineTasks` L232–L233）；`references/contracts/apps/web/src/api/hooks.ts`（`useRefineTasks` L354–L362） |
| `POST /refine/task-info` | `{ taskId: string }`（值为任务行 `_id`） | 契约声明返回 `RefineTask`（单条批量搜索任务完整详情）；不存在的 `taskId` 或无权访问任务时的服务端返回形态（空对象抑或错误码）与 `content` 大文本截断策略**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`RefineTask` L190–L208、`getTaskInfo` L241–L242）；`references/contracts/apps/web/src/api/hooks.ts`（`useTaskInfo` L372–L379） |
| `POST /refine/task-status` | `{ taskId: string }`（值为任务行 `_id`） | 契约声明返回 `{ status?: string }`（轻量状态查询；契约仅声明为可选 `string`，相关任务类型 `TaskStatus` 声明 9 个状态及 `taskStatusKey` 归一化，接口实际返回值域待核）；是否同时返回进度计数及无效 `taskId` 报错行为**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`TaskStatus` L160–L169、`taskStatusKey` L172–L188、`getTaskStatus` L238–L239） |
| `POST /refine/task-rename` | `{ taskId: string, name: string }` | 契约声明返回 `unknown`；重命名单条批量搜索任务；`name` 长度上限、空串校验、重名策略及他人任务修改权限**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`renameTask` L244–L245）；`references/contracts/apps/web/src/api/hooks.ts`（`useRenameTask` L381–L395） |
| `POST /refine/task-delete` | `{ taskId: string }`（客户端 `useDeleteTasks` 在 `ids.length === 1` 时路由至本接口） | 契约声明返回 `unknown`；删除单条批量搜索任务；运行中任务删除是中止并置 `deleted` 状态抑或物理移除、以及已产出企业结果是否保留**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`deleteTask` L247–L248）；`references/contracts/apps/web/src/api/hooks.ts`（`useDeleteTasks` L397–L403） |
| `POST /refine/tasks-delete` | `{ taskIds: string[] }`（复数键名；客户端 `useDeleteTasks` 在 `ids.length !== 1` 时路由至本接口） | 契约声明返回 `unknown`；批量删除多条批量搜索任务；单次 `taskIds` 长度上限、部分 ID 不存在或含运行中任务时的原子性与返回体**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`deleteTasks` L250–L251）；`references/contracts/apps/web/src/api/hooks.ts`（`useDeleteTasks` L397–L403） |

### 证据状态

- **实测已核**：`POST /refine/task-list`（发布线 2026-12-05 实测 `{ current: 1, pageSize: 10 }` 成功返回 3 行，首行实测共 15 键：命中契约 14 键中的 13 键（缺 `content`），另含契约外 `__v`、`uid` 两键，当前测试账号样本）。本章其余 9 个接口未直调。
- **契约有据**（下列各项的逐项出处见本章各行出处列）：10 条 `/refine/*` 路径及请求体结构、`PreviewCompany`/`PreviewResult` 与 `KEYWORD_MIN`/`KEYWORD_MAX`、`TaskType`/`TaskStatus`/`taskStatusKey`/`RefineTask`（含 `unkown` 拼写、`createAt` ISO 串与负向 `Cost` 口径）、`parseDomains`/`parseNames`/`BATCH_MAX = 10000`、`CreateRatingBody`/`ratingBody`（含 `ai_level: 3` 与 `forced` 覆盖 `excludeScoredCompany`）、`SaveContactsForm`/`SaveContactsContext`/`estimateCost`/`SAVE_ENDPOINT.refine` 以及 `useDeleteTasks` 单删／批删路由分流（出处：`references/api-catalog.json`；`references/contracts/apps/web/src/api/prospect.ts`；`references/contracts/apps/web/src/api/rating.ts`；`references/contracts/apps/web/src/api/hooks.ts`；`references/contracts/packages/core/src/crm.ts`；`references/contracts/packages/api-client/src/crm.ts`；`references/contracts/apps/web/src/api/crm.ts`）。
- **实测待核**：本章其余 9 个接口的服务端实际校验、错误码、返回体结构与权限边界；`company-info-by-name` 与 `company-list-by-name` 行为差异；`company-rating` 与 `company-save` 的异步任务扣点／退点与配额上限；`task-create` 超限与空输入报错；`task-list` 分页上限与可排序字段；`task-delete`/`tasks-delete` 对运行中任务的处理与结果留存语义。

## 第十六章 线索保存、公司背调邮箱与批量 AI 评分（`/clues/*`）

本章覆盖随包 `references/api-catalog.json` 中 `/clues/*` 前缀全部 23 条路径（正文新写 22 个接口，另 1 个接口 `POST /clues/rating-result-save-black` 已于第十一章「业务面拉黑接口」完整收录，本章仅作回指、不重写）：客户保存记录管理面 7 个（`/clues/company-save-list`、`/clues/company-save-count`、`/clues/company-save-rename`、`/clues/company-save-start`、`/clues/company-save-stop`、`/clues/company-save-end`、`/clues/company-save-download`）、单公司背调邮箱与单公司评分及保存 5 个（`/clues/domain-email-list`、`/clues/domain-email-save`、`/clues/domain-rating-info`、`/clues/domain-rating-create`、`/clues/domain-save-create`）、批量评分任务管理面 7 个（`/clues/rating-task-list`、`/clues/rating-task-info`、`/clues/rating-task-rename`、`/clues/rating-task-delete`、`/clues/rating-task-start`、`/clues/rating-task-stop`、`/clues/rating-task-abort`），以及批量评分结果面 3 个新写接口（`/clues/rating-result-list`、`/clues/rating-result-rating-again`、`/clues/rating-result-save-contacts`）加 1 个回指项（`/clues/rating-result-save-black`）。本章 22 个新写接口中 `POST /clues/company-save-list` 与 `POST /clues/rating-task-list` 已吸收发布线 2026-12-05 实测记录，其余接口未直调、仅做契约组包分析，服务端实际校验、错误码与返回体结构按各行标**待核**。

### 核心概念与共性口径

- **客户保存记录（`SaveTask`）的标识、时间、空结果与无单条详情口径**：保存记录行主键为 `_id`，五个控制与下载接口（重命名／继续／暂停／结束／下载）均以 `saveId` 传参（值为行 `_id`），而记录内 `task_id` 指向产生本次保存的上游任务 ID（契约依据：`references/contracts/apps/web/src/api/prospect.ts` L12、L496–L500、L581–L591）。`SaveTask.create_time` 为**毫秒时间戳**（非 ISO 串），三档消费 `validCost`/`unkownCost`/`invalidCost` 与批量搜索任务同为负数余额变化量，客户端 `saveCostTotal` 取绝对值，`saveEmailTotal` / `saveSavedTotal` 分别汇总三档邮箱数与保存数；「未知」字段仍拼作 `unkownCount` / `unkownSave` / `unkownCost`（契约依据：`references/contracts/apps/web/src/api/prospect.ts` L9–L11、L510–L533）。契约注记称客户保存记录无独立单条详情接口，客户端 `getSaveTaskInfo` 经 `listSaveTasks`（`pageSize: 100`、`filter: { status: "total" }`、`sort: { _id: -1 }`）分页遍历查找目标 `_id`；`saveResultEmpty` 在 `status === "finished"` 且无 `downUrl` 且三档邮箱总数为 `0` 时拦住空文件下载（契约依据：`references/contracts/apps/web/src/api/prospect.ts` L550–L576、L593–L595）。
- **批量评分任务（`RatingTask`）主键参数例外、状态归一、进度与扣点口径**：评分任务行主键为 `_id`，详情与启停／中止接口参数名为 `taskId`，批量删除参数名为复数 `taskIds`，**唯独重命名接口 `/clues/rating-task-rename` 参数名为 `id`**（契约依据：`references/contracts/apps/web/src/api/rating.ts` L7–L8、L142–L158）。`RatingStatus` 声明 6 值：`"waiting" | "running" | "paused" | "finished" | "aborted" | "deleted"`，客户端 `ratingStatusKey` 将 `"aborted"` 与 `"deleted"` 均归为 `"aborted"`；`create_time` 与 `finish_time` 为毫秒时间戳（契约依据：`references/contracts/apps/web/src/api/rating.ts` L10、L44–L60、L82–L84）。评分分档 `ScoreBand` 声明四档闭区间（`top`: `85–100`、`high`: `75–84`、`middle`: `60–74`、`low`: `0–59`）加未评分 `none`（`undefined`/`null`/负数）（契约依据：`references/contracts/apps/web/src/api/rating.ts` L23–L40）。进度分母 `ratingDenominator` 为 `(selectTotal || total) ?? 0`（`selectTotal` 为 0 时同样回落 `total`），已完成数 `ratingFinished` 计入四档计数 + `error_count` + 跳过数（仅当 `selectTotal` 为真值时计 `max(0, selectTotal - (total ?? 0))`，否则跳过数为 0）；扣点 `ratingCost` 直接计算 `(costCount ?? 0) + (returnCount ?? 0)` 而**不取绝对值**（契约注记原文仅称 `returnCount`「看着像退款」，其退点含义、是否发生及到账时点待核；与批量搜索任务的负向消费口径不同）（契约依据：`references/contracts/apps/web/src/api/rating.ts` L95–L128）。
- **评分结果行主键与产品档案隔离口径**：评分结果行 `RatingResultRow` 以**域名 `domain`** 为行主键（非 `_id`），行内报告 ID 优先读 `ai_chat_id`、缺省回落 `chat_id`（用于第十七章 `POST /search/tasks/ai-rating-chat-info`）；契约注记称评分消费的产品档案属于 `/profile/product-*`（字段 `product_name`/`main_business`），与 AI 客群推演的 `inference-product-*`（字段 `product_zh`/`product_en`）为两套独立实体（契约依据：`references/contracts/apps/web/src/api/rating.ts` L9、L11–L13、L162–L172）。
- **字段表述与系统／自定义区分口径**：本章 `SaveTask`、`CompanyEmail`、`RatingTask`、`RatingResultRow` 仅列出契约类型声明的固定字段；涉及保存至通讯录（`/clues/domain-save-create`、`/clues/rating-result-save-contacts`）所落库的客户公司／联系人字段集合（含账号自定义字段与系统内置字段）不作跨账号固定清单断言，归类规则见第十三章，服务端实测均标**待核**。

### 接口参数索引表（22 个新写接口＋1 个回指项）

| 接口路径 | 请求体组包 | 响应与行为 | 契约出处 |
| --- | --- | --- | --- |
| `POST /clues/company-save-list` | `{ current: number, pageSize: number, filter: { status: "total" \| "finished" \| "running" \| "paused" \| "waiting", keyword?: string }, sort?: Record<string, 1 \| -1> }`（客户端 `useSaveTasks` 每 30 秒轮询；深链详情回查传 `pageSize: 100`、`filter: { status: "total" }`、`sort: { _id: -1 }`） | 契约声明返回 `PageResult<SaveTask>`；`SaveTask` 声明 25 键（含 `_id`、`name`、`task_id`、`companySave`、`contactSave`、`companyTags`、`contactTags`、`status`、`total`、`finished`、`contactMaxCount`、三档 `Count`/`Save`/`Cost`、`message`、`userid`、`create_time`（毫秒）、`downUrl`、`companyShow`）；`pageSize` 上限、团队成员可见性与 `filter.keyword` 匹配字段**待核**；发布线 2026-12-05 实测 `{ current: 1, pageSize: 10 }` 成功返回 10 行（本次实测省略 `filter` 亦成功，与行首客户端组包形态区分），首行键集合 31 个（含契约外 `__v`、`uid`、`createAt` 等键，完整 31 键清单见发布线实测记录，当前测试账号样本） | `references/contracts/apps/web/src/api/prospect.ts`（`SaveStatus` L494、`SaveTask` L496–L525、`saveEmailTotal`/`saveSavedTotal`/`saveCostTotal` L527–L533、`listSaveTasks` L543–L548、`getSaveTaskInfo` L551–L576）；`references/contracts/apps/web/src/api/hooks.ts`（`useSaveTasks` L407–L419、`useSaveTaskInfo` L425–L443） |
| `POST /clues/company-save-count` | `{}`（空对象） | 契约声明返回 `SaveTaskCounts`：`{ total?, finished?, running?, paused?, waiting? }`（五态页签计数）；计数口径是否含已终止任务及与团队数据隔离关系**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`SaveTaskCounts` L535–L541、`getSaveTaskCounts` L578–L579）；`references/contracts/apps/web/src/api/hooks.ts`（`useSaveTaskCounts` L421–L423） |
| `POST /clues/company-save-rename` | `{ saveId: string, name: string }`（`saveId` 为行 `_id`） | 契约声明返回 `unknown`；重命名客户保存记录；`name` 长度上限、空串与重名校验及权限边界**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`renameSaveTask` L582–L583） |
| `POST /clues/company-save-start` | `{ saveId: string }`（`saveId` 为行 `_id`） | 契约声明返回 `unknown`；恢复已暂停的保存任务继续执行；对非 `paused` 状态调用时的服务端错误码与幂等性**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`startSaveTask` L584–L585） |
| `POST /clues/company-save-stop` | `{ saveId: string }`（`saveId` 为行 `_id`） | 契约声明返回 `unknown`；客户端提交 stop 操作；进行中任务可暂停，排队中任务能否暂停、暂停后已消耗点数与已入库数据的留存行为及终态调用报错**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`stopSaveTask` L586–L587） |
| `POST /clues/company-save-end` | `{ saveId: string }`（`saveId` 为行 `_id`） | 契约声明返回 `unknown`；终止保存任务；终止后状态字面量（是否归为 `finished` 或其他终态）、剩余任务取消与已保存数据保留行为**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`endSaveTask` L588–L589） |
| `POST /clues/company-save-download` | `{ saveId: string }`（`saveId` 为行 `_id`；客户端 `saveResultEmpty` 在 `finished` 且无 `downUrl` 且三档邮箱总数为 `0` 时本地拦截） | 契约声明返回 `{ url?: string }`（保存结果文件下载链接）；链接有效期、未完成任务或空结果任务的实际报错及导出文件格式（CSV/XLSX）**待核** | `references/contracts/apps/web/src/api/prospect.ts`（`downloadSaveTask` L590–L591、`saveResultEmpty` L594–L595） |
| `POST /clues/domain-email-list` | `CompanyEmailQuery`：`{ domain: string, current: number, pageSize: number, filter: { verify_status?: string[] }, sort: Record<string, 1 \| -1> }`（单公司背调详情页邮箱列表） | 契约声明原始返回 `PageResult<CompanyEmail> \| undefined`，客户端 `listCompanyEmails` 归一为 `{ list, total }`；`CompanyEmail` 声明 9 个顶层键 `{ id, email?, first_name?, last_name?, position?, verify_status?, linkedin_url?, link?, contact?: { cid?, email?, tags? } }`；未解锁邮箱脱敏形态、`filter.verify_status` 合法枚举（含 `"unkown"` 拼写）与 `pageSize` 上限**待核** | `references/contracts/apps/web/src/api/company-detail.ts`（`CompanyEmail` L6–L16、`CompanyEmailQuery` L18–L24、`listCompanyEmails` L26–L32） |
| `POST /clues/domain-email-save` | `{ id: string, domain: string, contactTags: string[], sort: Record<string, 1 \| -1> }`（`id` 为 `CompanyEmail.id`，单条解锁并保存联系人） | 契约声明返回 `unknown`；在单公司背调抽屉中解锁单条邮箱并写入通讯录（附 `contactTags`）；是否返回新建联系人 `cid` 与明文邮箱、扣点单价与重复解锁是否扣点、以及 `sort` 在单条解锁中的服务端作用**待核** | `references/contracts/apps/web/src/api/company-detail.ts`（`unlockCompanyEmail` L34–L39） |
| `POST /clues/domain-rating-info` | `{ domain: string, productId: string }`（驼峰 `productId`，区别于批量评分的 `product_id`） | 契约声明返回 `CompanyRating \| undefined`：`{ status?, score?, chat_id?, comment?, chatInfo?: RatingReport }`（`RatingReport` 结构见第十七章）；未评过该 `(domain, productId)` 组合时返回空值抑或特定 `status`、`chatInfo` 是否随本接口内联返回**待核** | `references/contracts/apps/web/src/api/company-detail.ts`（`CompanyRating` L44–L50、`getCompanyRating` L52–L53） |
| `POST /clues/domain-rating-create` | `{ domain: string, productId: string }`（驼峰 `productId`） | 契约声明返回 `{ taskId?: string } \| undefined`；对单家公司按指定产品档案发起 AI 评分；是否计费 1 点、已有缓存评分时是复用抑或重评、以及无权限或无效 `productId` 的报错行为**待核** | `references/contracts/apps/web/src/api/company-detail.ts`（`createCompanyRating` L55–L59） |
| `POST /clues/domain-save-create` | `SaveContactsForm & SaveContactsContext`（`SAVE_ENDPOINT.domain`；表单 10 键与检索上下文同第十五章核心概念，面向单公司背调场景保存联系人） | 契约声明返回 `{ id?: string }`（异步客户保存任务 ID）；单公司场景下 `selectKeys`/`filter`/`selectOption` 的服务端最小必填键集合、与 `/clues/domain-email-save` 单条解锁的扣点与去重差异**待核** | `references/contracts/packages/api-client/src/crm.ts`（`saveContacts` L221–L222，经 `references/contracts/apps/web/src/api/crm.ts` L96 导出）；`references/contracts/packages/core/src/crm.ts`（`SaveContactsForm` L566–L579、`SaveContactsContext` L582–L596、`SaveContactsSource` L612、`SAVE_ENDPOINT` L614–L620） |
| `POST /clues/rating-task-list` | `RatingTaskQuery`：`{ current: number, pageSize: number, keyword?: string, filter?: { status?: string, productIds?: string[] }, sort?: Record<string, 1 \| -1> }`（此处列显式命名键；客户端类型另含顶层索引签名、允许额外顶层键，服务端是否识别待核；`filter.status` 为单字符串；客户端 `useRatingTasks` 仅在列表存在 `running`/`waiting` 任务时每 30 秒轮询） | 契约声明返回 `PageResult<RatingTask>`；`RatingTask` 声明 19 个顶层键（`_id`、`name`、`status`、`userid`、`product_info?: { product_name? }`、`total`、`selectTotal`、`top_count`、`high_count`、`middle_count`、`low_count`、`exclude_count`、`error_count`、`cache_hit`、`cache_miss`、`costCount`、`returnCount`、`create_time`（毫秒）、`finish_time`）；`filter.status` 可传值全集、`pageSize` 上限与团队可见性**待核**；发布线 2026-12-05 实测 `{ current: 1, pageSize: 10 }` 成功返回 3 行，首行实测共 27 键，其中已列出的契约外键有 9 个（`ai_level`、`otherParams`、`product_id`、`saveOption`、`saveSelect`、`saveTags`、`selectOption`、`__v`、`uid`），故首行至多命中 19 个声明键中的 18 个、至少一个声明键未出现在首行（具体缺键待核，当前测试账号样本） | `references/contracts/apps/web/src/api/rating.ts`（`ScoreBand` L24、`SCORE_BANDS` L26–L31、`RatingStatus` L44、`ratingStatusKey` L47–L60、`RatingTask` L62–L85、`bandCounts`/`ratingDenominator`/`ratingFinished`/`ratingProgress`/`ratingElapsed`/`ratingCost` L88–L128、`RatingTaskQuery` L130–L137、`listRatingTasks` L139–L140）；`references/contracts/apps/web/src/api/hooks.ts`（`useRatingTasks` L633–L645） |
| `POST /clues/rating-task-info` | `{ taskId: string }`（值为任务行 `_id`） | 契约声明原始返回 `RatingTask`，客户端 `getRatingTaskInfo` 判断 `task?._id ? task : null`（契约注记称不存在的任务返回空对象）；无权访问他人任务时的服务端返回形态与缓存行为**待核** | `references/contracts/apps/web/src/api/rating.ts`（`RatingTask` L62–L85、`getRatingTaskInfo` L142–L146）；`references/contracts/apps/web/src/api/hooks.ts`（`useRatingTaskInfo` L647–L654） |
| `POST /clues/rating-task-rename` | `{ id: string, name: string }`（**参数名为 `id` 而非 `taskId`**，为评分任务族唯一例外） | 契约声明返回 `unknown`；重命名评分任务；传 `taskId` 时的服务端报错、`name` 长度上限与重名校验**待核** | `references/contracts/apps/web/src/api/rating.ts`（L7、`renameRatingTask` L148–L150）；`references/contracts/apps/web/src/api/hooks.ts`（`useRenameRatingTask` L656–L676） |
| `POST /clues/rating-task-delete` | `{ taskIds: string[] }`（复数键名，单删与批删共用） | 契约声明返回 `unknown`；删除一条或多条评分任务；单次数量上限、运行中任务能否直接删除、以及删除后对应 `rating-result-list` 历史结果的可读性**待核** | `references/contracts/apps/web/src/api/rating.ts`（L8、`deleteRatingTasks` L152–L153）；`references/contracts/apps/web/src/api/hooks.ts`（`useDeleteRatingTasks` L678–L684） |
| `POST /clues/rating-task-start` | `{ taskId: string }`（由 `controlRatingTask("start", taskId)` 拼接路径） | 契约声明返回 `unknown`；启动／恢复已暂停的评分任务；对已完成或已中止任务调用时的服务端错误码**待核** | `references/contracts/apps/web/src/api/rating.ts`（`RatingAction` L155、`controlRatingTask` L157–L158）；`references/contracts/apps/web/src/api/hooks.ts`（`useControlRatingTask` L686–L693） |
| `POST /clues/rating-task-stop` | `{ taskId: string }`（由 `controlRatingTask("stop", taskId)` 拼接路径） | 契约声明返回 `unknown`；客户端提交 stop 操作；进行中任务可暂停，排队中（`waiting`）任务能否暂停、暂停期间已扣除点数的冻结／退还口径与非法状态调用报错**待核** | `references/contracts/apps/web/src/api/rating.ts`（`RatingAction` L155、`controlRatingTask` L157–L158）；`references/contracts/apps/web/src/api/hooks.ts`（`useControlRatingTask` L686–L693） |
| `POST /clues/rating-task-abort` | `{ taskId: string }`（由 `controlRatingTask("abort", taskId)` 拼接路径） | 契约声明返回 `unknown`；客户端提交 abort 操作；服务端最终状态、能否恢复及中止后点数退还（`returnCount`）是否发生与到账时点**待核** | `references/contracts/apps/web/src/api/rating.ts`（`RatingAction` L155、`controlRatingTask` L157–L158）；`references/contracts/apps/web/src/api/hooks.ts`（`useControlRatingTask` L686–L693） |
| `POST /clues/rating-result-list` | `{ taskId: string, current: number, pageSize: number, sort?: Record<string, 1 \| -1>, filters: [], logic: "and", keyword: "", filter: { scoreLevels: string[] } }`（客户端固定填入 `filters: []`、`logic: "and"`、`keyword: ""`，将 `scoreLevels` 包进 `filter.scoreLevels`；`scoreLevels` 元素支持 `"top"` / `"high"` / `"middle"` / `"low"` / `"null"`（未评分）/ 自定义区间 `"min-max"`，正则 `/^\d+-\d+$/`） | 契约声明返回 `PageResult<RatingResultRow>`；`RatingResultRow` 以 `domain` 为行主键，声明 14 个顶层键（`domain`、`orgName`、`name`、`link`、`score`、`comment`、`chat_id`、`ai_chat_id`、`isBlack`、`emailSaved`、`industry`、`countryCode`、`companySize`、`companyInfo`）；`scoreLevels` 空数组与多自定义区间并传语义、服务端是否实际响应非空 `keyword`/`filters` 及 `pageSize` 上限**待核** | `references/contracts/apps/web/src/api/rating.ts`（`RatingResultRow` L162–L191、`CUSTOM_RANGE_RE` L194、`RatingResultQuery` L196–L204、`listRatingResults` L206–L215）；`references/contracts/apps/web/src/api/hooks.ts`（`useRatingResults` L695–L702） |
| `POST /clues/rating-result-rating-again` | `CreateRatingBody`（`RATING_ENDPOINT.ratingTask`；见第十五章核心概念）叠加评分结果上下文（含 `taskId`、`filter: { scoreLevels }` 及 `selectKeys`（域名数组）/`selectOption`/`selectTotal` 等） | 契约声明返回 `{ taskId?: string }`（新创建的重评任务 ID）；契约注记称用于在评分结果页对选中公司更换产品档案重新评分；`selectOption: "all"` 缺省 `filter.scoreLevels` 时的作用范围、同产品档案重评与 `forced` 参数交互**待核** | `references/contracts/apps/web/src/api/rating.ts`（`CreateRatingBody` L263–L274、`RatingSource` L277、`RATING_ENDPOINT` L279–L284、`ratingBody` L286–L304、`createRating` L306–L309） |
| `POST /clues/rating-result-save-contacts` | `SaveContactsForm & SaveContactsContext`（`SAVE_ENDPOINT.rating`；表单 10 键见第十五章核心概念；上下文使用 `taskId` 与 `filter: { scoreLevels }`，`selectKeys` 为**域名**数组而非公司 `_id`/`id`） | 契约声明返回 `{ id?: string }`（异步客户保存任务 ID）；将评分结果页选中的公司及联系人异步保存至通讯录；`selectOption: "front" \| "all"` 下的排序与 `scoreLevels` 生效规则、已拉黑域名是否自动跳过**待核** | `references/contracts/packages/api-client/src/crm.ts`（`saveContacts` L221–L222，经 `references/contracts/apps/web/src/api/crm.ts` L96 导出）；`references/contracts/packages/core/src/crm.ts`（`SaveContactsForm` L566–L579、`SaveContactsContext` L582–L596、`SaveContactsSource` L612、`SAVE_ENDPOINT` L614–L620） |
| `POST /clues/rating-result-save-black` | **回指项（不重写）**：完整请求体组包、响应口径与待核项见第十一章「业务面拉黑接口」表与「各类拉黑作用面与解除方式对照」表 | 同左（`BlackParams` 叠加 `taskId` 与 `filter: { scoreLevels }`，返回 `{ backendId?: string }`；服务端对 `blackAction: "delete"` 支持与写入粒度**待核**） | 第十一章（`references/contracts/apps/web/src/api/rating.ts` `blacklistRatingResults` L318–L326） |

### 证据状态

- **实测已核**：`POST /clues/company-save-list` 与 `POST /clues/rating-task-list`（发布线 2026-12-05 实测 `{ current: 1, pageSize: 10 }` 分别成功返回 10 行与 3 行；首行键集合与契约声明的对照见各行注记，当前测试账号样本）。本章其余 20 个新写接口未直调。
- **契约有据**（下列各项的逐项出处见本章各行出处列）：23 条 `/clues/*` 路径全集对账（22 新写＋1 回指第十一章）、`SaveStatus`/`SaveTask`/`SaveTaskCounts` 与 `saveId` 五动作、`getSaveTaskInfo` 无单条详情分页回查与 `saveResultEmpty` 空结果判定、`CompanyEmail`/`CompanyEmailQuery`/`CompanyRating` 与单公司背调 4 接口、`ScoreBand`/`SCORE_BANDS`/`RatingStatus`/`RatingTask` 与进度计算及 `costCount`／`returnCount` 两字段求和口径（`returnCount` 是否代表退款待核）、`renameRatingTask` 参数 `id` 例外、`RatingResultRow`（主键 `domain` 与 `ai_chat_id`/`chat_id`）与 `listRatingResults` 固定透传键及 `scoreLevels` 语法、`rating-result-rating-again` 与 `domain-save-create`/`rating-result-save-contacts` 复用 `CreateRatingBody`/`SaveContactsForm & SaveContactsContext` 口径（出处：`references/api-catalog.json`；`references/contracts/apps/web/src/api/prospect.ts`；`references/contracts/apps/web/src/api/company-detail.ts`；`references/contracts/apps/web/src/api/rating.ts`；`references/contracts/apps/web/src/api/hooks.ts`；`references/contracts/packages/core/src/crm.ts`；`references/contracts/packages/api-client/src/crm.ts`；`references/contracts/apps/web/src/api/crm.ts`）。
- **实测待核**：本章其余 20 个新写接口（及回指项 `/clues/rating-result-save-black`）的服务端实际校验、错误码、返回体结构与权限边界；客户保存记录五态计数与终止状态语义、下载链接有效期；单公司邮箱解锁扣点／去重与单公司评分缓存复用；批量评分任务状态机非法迁移报错、`returnCount` 是否代表退款及到账时点、`rating-result-list` 空 `scoreLevels` 与多区间过滤行为、以及保存联系人落库字段集合（系统内置／用户自定义字段分布）。

## 第十七章 领英、谷歌地图云端数据与 AI 评分报告其余接口（`/search/*`）

本章覆盖 `/search/*` 前缀其余 6 个接口（连同第六章 `/search/linkedin-company-v2-list`、第七章 `/search/map-data-list` 与 `/search/map-data-search`、第十一章 `/search/linkedin-company-save-black` 与 `/search/linkedin-company-cancel-black`，随包 `references/api-catalog.json` 中全部 11 条 `/search/*` 路径均已覆盖）：领英公司发起 AI 评分与保存联系人 2 个（`/search/linkedin-company-rating`、`/search/linkedin-company-v2-save`）、谷歌地图云端数据批量删除、导出与标签操作 3 个（`/search/map-data-delete`、`/search/map-data-export`、`/search/map-data-tags`），以及 AI 评分分析报告详情 1 个（`/search/tasks/ai-rating-chat-info`）。本轮未直调本章任何接口，仅做契约组包分析，服务端实际校验、错误码与返回体结构按各行标**待核**。

### 核心概念与共性口径

- **领英批量操作上下文（`linkedinScope`）**：领英发起评分（`/search/linkedin-company-rating`）与保存联系人（`/search/linkedin-company-v2-save`）均复用 `linkedinScope(q, sel)` 产出的统一作用范围对象，包含 `viewId`、`logic`、`keyword`（经 `linkedinKeyword` 处理精准匹配双引号）、`keyword_fields`、`filter: {}`（恒空对象）、`filters`（ES 算子体系）、`selectAll`、`selectKeys`（领英公司行主键 `id`，非 `_id`）、`selectOption`、`selectTotal`、`selectSort` 与 `sort`（两者取同源排序对象），以确保列表展示与批量操作命中同一批公司（契约依据：`references/contracts/apps/web/src/api/prospect.ts` L412–L457）。
- **谷歌地图云端数据批量范围与不可逆删除口径（`batchBody`）**：`/search/map-data-delete` 与 `/search/map-data-tags` 均使用 `batchBody(scope, q)` 组包，发送 8 个键：`viewId`（默认 `"all"`）、`selectOption`（`"current" | "front" | "all"`）、`selectKeys`（地图行 Mongo `_id`，区别于插件本地序号 `id`/`seq`）、`selectTotal`、`selectSort`（默认 `{}`）、`filters`（默认 `[]`）、`keyword`（默认 `""`）、`logic`（默认 `"and"`），并经 `postEnvelopeFull` 发送。契约注记称 `/search/map-data-delete` 在后端直接执行 `deleteMany`，无回收站、操作不可逆，且 `selectOption === "all"` 时删除符合当前筛选的全部记录（契约依据：`references/contracts/apps/web/src/api/clouds.ts` L111–L119、L159–L166、L252–L284）。
- **谷歌地图标签动作值域差异（`push` / `pull` / `replace`）**：不同于 CRM 联系人／公司标签的 `add` / `del` / `replace`，`/search/map-data-tags` 的 `tagAction` 契约联合类型为 `"push" | "pull" | "replace"`；契约注记称后端分支将 `"pull" | "del" | "delete"` 判为移除、`"replace"` 判为整组替换，其余任意值（含 `"push"` 及拼写错误值）均落入贴标签兜底分支且不报错（属契约注记，服务端实测**待核**）（契约依据：`references/contracts/apps/web/src/api/clouds.ts` L286–L314）。
- **谷歌地图导出与 CRM 共用任务链及字段范围口径**：`/search/map-data-export` 复用第十二章导出基础设施（共用 `/contacts/export-quota` 配额、`/contacts/export-status` 轮询四终态 `1/2/3/9` 与 `/contacts/export/history` 历史记录），客户端固定传 `exportType: "csv"`（`EXPORT_FORMAT`）与 `fieldType: "all" | "part"`（全部字段或当前显示列）。契约 `MapRow` 仅声明前端界面消费的 25 个固定展示字段（契约注记后端谷歌地图模型共 31 字段）；`fieldType: "all"` / `"part"` 实际导出的列清单（含列顺序及是否受账号列配置或自定义字段影响）无跨账号静态全集，标**待核**（契约依据：`references/contracts/apps/web/src/api/crm-export.ts` L20–L25、L42–L68；`references/contracts/apps/web/src/api/clouds.ts` L13、L121–L147）。
- **AI 评分报告双层 `data` 嵌套与六维度固定顺序**：`POST /search/tasks/ai-rating-chat-info` 请求参数为下划线 `chat_id`（取值来自评分结果行 `ai_chat_id ?? chat_id` 或单公司评分 `CompanyRating.chat_id`），响应在 `postEnvelope` 解包后仍包含一层 `{ data?: RatingReport }`，客户端 `getRatingReport` 再解一层 `data?.data ?? null`。契约声明六个分析维度常量 `REPORT_DIMENSIONS` 依次为 `business_relevance`、`supply_chain_role`、`brand_fit`、`company_scale_fit`、`operational_activity`、`synergy_and_hook_point`（契约依据：`references/contracts/apps/web/src/api/rating.ts` L170–L172、L219–L249）。

### 接口参数索引表（6 个接口）

| 接口路径 | 请求体组包 | 响应与行为 | 契约出处 |
| --- | --- | --- | --- |
| `POST /search/linkedin-company-rating` | `CreateRatingBody`（`RATING_ENDPOINT.linkedin`；见第十五章核心概念）叠加 `linkedinScope(q, sel)` 产出的领英检索范围（`selectKeys` 为领英公司 `id`、`keyword_fields`、`viewId`、`filter: {}`、`filters` 等） | 契约声明返回 `{ taskId?: string }`（异步评分任务 ID，归属 `/clues/rating-task-*` 管理面）；对所选领英公司发起批量 AI 评分；无域名领英公司是否自动计入跳过数、`selectOption: "front" \| "all"` 上限与扣点口径**待核** | `references/contracts/apps/web/src/api/rating.ts`（`CreateRatingBody` L263–L274、`RatingSource` L277、`RATING_ENDPOINT` L279–L284、`ratingBody` L286–L304、`createRating` L306–L309）；`references/contracts/apps/web/src/api/prospect.ts`（`linkedinScope` L442–L457） |
| `POST /search/linkedin-company-v2-save` | `SaveContactsForm & SaveContactsContext`（`SAVE_ENDPOINT.linkedin`；表单 10 键见第十五章核心概念；上下文叠加 `linkedinScope(q, sel)`，含 `selectKeys`（领英公司 `id`）、`keyword_fields`、`viewId`、`filter: {}`、`filters` 等） | 契约声明返回 `{ id?: string }`（异步客户保存任务 ID，归属 `/clues/company-save-*` 管理面）；将领英公司及其联系人异步保存至通讯录；无域名公司的跳过策略、落库字段映射与实际扣点规则**待核** | `references/contracts/packages/api-client/src/crm.ts`（`saveContacts` L221–L222，经 `references/contracts/apps/web/src/api/crm.ts` L96 导出）；`references/contracts/packages/core/src/crm.ts`（`SaveContactsForm` L566–L579、`SaveContactsContext` L582–L596、`SaveContactsSource` L612、`SAVE_ENDPOINT` L614–L620）；`references/contracts/apps/web/src/api/prospect.ts`（`linkedinScope` L442–L457） |
| `POST /search/map-data-delete` | `batchBody(scope, q)` 8 键：`{ viewId: string, selectOption: "current" \| "front" \| "all", selectKeys: string[], selectTotal: number, selectSort: Record<string, 1 \| -1>, filters: unknown[], keyword: string, logic: "and" \| "or" }`（`selectKeys` 为地图记录 `_id`） | 契约经 `postEnvelopeFull` 声明返回 `unknown`；契约注记称后端直接执行 `deleteMany`、无回收站且不可逆；实际返回体（是否含删除条数 `deletedCount`）、`selectOption: "all"` 配空筛选的服务端边界与团队权限校验**待核** | `references/contracts/apps/web/src/api/clouds.ts`（`ENDPOINTS.map.delete` L35、`CloudBatchScope` L264–L269、`batchBody` L271–L280、`deleteCloudData` L283–L284） |
| `POST /search/map-data-export` | `BaseParams`（经 `exportScopeParams` 冻结当前页条件与 `selectOption`/`selectKeys`/`selectTotal`）叠加 `{ fieldType: "all" \| "part", exportType: "csv" }`（`EXPORT_FORMAT = "csv"`） | 契约声明返回 `{ id?: string } \| undefined`（客户端 `exportMapData` 归一为任务 `id` 字符串，后续进度与配额走 `/contacts/export-status`、`/contacts/export-quota`、`/contacts/export/history`）；`fieldType: "all"` / `"part"` 实际导出的完整列清单（系统内置列与列配置裁剪规则）、`exportType` 是否支持 `"xlsx"` 及单次导出条数上限**待核** | `references/contracts/apps/web/src/api/crm-export.ts`（`ExportFieldScope` L21、`ExportEntity` L22、`EXPORT_FORMAT` L25、`exportMapData` L43–L48、`exportScopeParams` L51–L68）；`references/contracts/apps/web/src/api/clouds.ts`（`ENDPOINTS.map.export` L40） |
| `POST /search/map-data-tags` | `batchBody(scope, q)` 8 键叠加 `{ tagAction: "push" \| "pull" \| "replace", tagValues: string[] }`（地图标签类型归属 `extMap`） | 契约经 `postEnvelopeFull` 声明返回 `unknown`；批量给谷歌地图云端数据贴标签、撕标签或整组替换标签；契约注记称未识别的 `tagAction` 会落入贴标签兜底分支（服务端实测**待核**）；`tagValues` 传标签 ID 抑或名称、空数组配 `replace` 清空行为及上限**待核** | `references/contracts/apps/web/src/api/clouds.ts`（`ENDPOINTS.map.tags` L36、`ENDPOINTS.map.tagType` L41、`CloudBatchScope` L264–L269、`batchBody` L271–L280、`TagAction` L301、`tagCloudData` L303–L314） |
| `POST /search/tasks/ai-rating-chat-info` | `{ chat_id: string }`（下划线键名；值为 `RatingResultRow.ai_chat_id ?? RatingResultRow.chat_id` 或 `CompanyRating.chat_id`；客户端 `useRatingReport` 缓存 `staleTime = 600000` 毫秒即 10 分钟） | 契约声明 `postEnvelope` 返回 `{ data?: RatingReport } \| undefined`（双层 `data` 嵌套），客户端 `getRatingReport` 解出 `RatingReport \| null`：`{ match_analysis?: { match_score?: number, key_matching_points?: { positives?: string[], risks?: string[] }, detailed_breakdown?: Record<string, { score?: number, reasoning?: string }> } }`（六维度见核心概念）；无效 `chat_id` 返回形态、跨账号访问权限与非 6 维扩展键是否存在**待核** | `references/contracts/apps/web/src/api/rating.ts`（`ReportDimension` L219–L222、`RatingReport` L224–L230、`REPORT_DIMENSIONS` L233–L240、`getRatingReport` L243–L249）；`references/contracts/apps/web/src/api/hooks.ts`（`useRatingReport` L704–L712） |

### 目录对账注记

随包 `references/api-catalog.json` 中 `/search/*` 前缀实有 11 个接口（第六章 1 个＋第七章 2 个＋第十一章 2 个＋本章 6 个，100% 覆盖）。`references/contracts/apps/web/src/api/clouds.ts` L38 另声明常量 `ENDPOINTS.map.rating = "/search/map-data-rating"`，但随包契约中无对应发起调用的函数实现，该路径未收录于 `references/api-catalog.json`，未计入本章表格。

### 证据状态

- **实测已核**：本轮未直调本章任何接口。
- **契约有据**（下列各项的逐项出处见本章各行出处列）：6 条 `/search/*` 路径全集对账（连同前文覆盖全部 11 条目录项，并记 `clouds.ts` L38 未调用常量 `/search/map-data-rating`）、`linkedinScope` 12 键组包与复用 `CreateRatingBody`/`SaveContactsForm & SaveContactsContext` 口径、`clouds.ts` `batchBody` 8 键、`deleteCloudData` 不可逆 `deleteMany` 注记、`tagCloudData` `TagAction`（`"push" | "pull" | "replace"`）及兜底分支注记、`exportMapData` 复用 CRM 导出任务链与 `EXPORT_FORMAT = "csv"` / `ExportFieldScope = "all" | "part"`、`getRatingReport` 双层 `data.data` 嵌套与 `REPORT_DIMENSIONS` 六维度顺序（出处：`references/api-catalog.json`；`references/contracts/apps/web/src/api/prospect.ts`；`references/contracts/apps/web/src/api/rating.ts`；`references/contracts/apps/web/src/api/clouds.ts`；`references/contracts/apps/web/src/api/crm-export.ts`；`references/contracts/apps/web/src/api/hooks.ts`；`references/contracts/packages/core/src/crm.ts`；`references/contracts/packages/api-client/src/crm.ts`；`references/contracts/apps/web/src/api/crm.ts`）。
- **实测待核**：本章全部 6 个接口的服务端实际校验、错误码、返回体结构与权限边界；领英评分／保存对无域名公司的跳过与扣点策略；`map-data-delete` 返回体与空筛选 `all` 边界；`map-data-export` 的 `fieldType: "all" | "part"` 实际导出列清单与 `exportType` 格式支持；`map-data-tags` 的 `tagAction` 兜底行为与 `tagValues` 标识口径；`ai-rating-chat-info` 无效 `chat_id` 与跨账号权限边界。
