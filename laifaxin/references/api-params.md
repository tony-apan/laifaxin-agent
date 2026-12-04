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
- 列字段接口 `POST /fields/field-list`（`belongTo: "dbSearchCompany"`）与筛选字段接口 `POST /views/view-fields` 系独立接口（契约有据），两接口返回字段与值域是否相同缺并列实测、本轮材料无 `api-client` 快照可核、**待核**；`references/contracts/apps/web/src/api/fields.ts` 与 `references/contracts/packages/api-client/src/fields.ts` 对应客户管理（`contact` / `company`）的字段设置接口，不包含企业库筛选字段静态列表（依据：`references/contracts/packages/api-client/src/crm.ts`；`references/contracts/packages/core/src/crm.ts`；`references/contracts/packages/api-client/src/fields.ts`；`references/contracts/packages/core/src/fields.ts`）。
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
