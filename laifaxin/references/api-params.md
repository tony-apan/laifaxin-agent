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
