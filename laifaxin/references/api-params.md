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
