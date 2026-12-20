# 手冲咖啡豆档案与知识库数据契约（Schema v1.2）

本文档定义 `coffee-journal/data/` 下全部 6 张核心数据表及个人口味共识档案（`taste_profile.json`）的字段规范、必填底线、枚举口径与数据清洗规则。所有写入操作必须通过 `scripts/db_ops.py` 校验。

---

## 一、数据目录结构（Single Source of Truth）

```text
coffee-journal/data/
├── beans.json         # 豆子主表（数组，含 status 生命周期）
├── roasters.json      # 烘焙商词典（数组）
├── origins.json       # 产地层级树（数组，parent_id 自引用）
├── producers.json     # 处理站 / 庄园 / 合作社词典（数组）
├── varieties.json     # 品种词典（数组）
├── processes.json     # 处理法词典（数组）
└── taste_profile.json # 活的个人口味共识与阶段演进章节（对象）
```

---

## 二、豆子主表 `beans.json` 字段规范

### 1. 必填底线（Minimum Viable Bean）
只要具备以下字段即可合法建档、出卡，**未提供的细项一律填 `null` 或空数组 `[]`，严禁编造**：
- `id`: 唯一编号，格式 `YYYYMM-NNN`（按购入/记录月份自动递增，如 `202612-001`）
- `bean_type`: `"single_origin"` | `"blend"`
- `product_name`: 干净商品名（去除烘焙商前缀与电商营销词，如 `日晒马森秋`、`淡雪白桃`）
- `roaster_id`: 外键，指向 `roasters.json` 的 `id`
- `origin_id`: 单品时必填，指向 `origins.json` 中已知的最细一级节点；拼配时可为 `null`（或主产国）
- `flavor_notes`: 官方风味词数组（可空，推荐至少 1 项；仅放风味物象，不含口感词）

### 2. 完整字段定义

| 字段 | 类型 | 必填 | 说明与规范 |
| :--- | :--- | :---: | :--- |
| `id` | `string` | 自动 | `YYYYMM-NNN` |
| `bean_type` | `string` | 是 | `"single_origin"` 或 `"blend"` |
| `product_name` | `string` | 是 | 干净商业商品名 |
| `display_title` | `string` | 自动/可覆写 | 豆卡主标题（默认等于 `product_name`） |
| `search_key` | `string` | 自动生成 | `[烘焙商] 商品名 \| 产地路径 \| 处理法 \| 品种 \| 产季` |
| `roaster_id` | `string` | 是 | 关联 `roasters.json` |
| `origin_id` | `string \| null` | 单品必填 | 关联 `origins.json` 最细节点，脚本自动向上展开 `country/region/subregion/village` |
| `producer_id` | `string \| null` | 否 | 关联 `producers.json`（处理站 / 庄园 / 合作社） |
| `lot_name` | `string \| null` | 否 | 批次名 / 微批次名（原样保留英文或官方名，如 `Masincho Premium`） |
| `variety_ids` | `string[]` | 否 | 关联 `varieties.json` 的 ID 数组 |
| `altitude_min` | `int \| null` | 否 | 最低海拔（米，合理范围 `500–3200`） |
| `altitude_max` | `int \| null` | 否 | 最高海拔（米，单一海拔时可与 `min` 相同或留 `null`） |
| `harvest_period` | `string \| null` | 否 | `YYYY-MM`（如 `2026-01`）或产季 `YY/YY`（如 `25/26`） |
| `process_id` | `string \| null` | 否 | 关联 `processes.json` |
| `blend_components` | `object[]` | 拼配用 | 当 `bean_type == "blend"` 时记录各组成豆：`{origin_id, origin_label, producer_id, process_id, variety_ids, altitude_min, altitude_max, ratio_pct}` |
| `roast_level` | `string \| null` | 否 | 枚举：`"极浅"` \| `"浅"` \| `"中浅"` \| `"中"` \| `"中深"` \| `"深"` |
| `agtron` | `number \| null` | 否 | Agtron 烘焙色值（如 `95.4`、`97`） |
| `roast_date` | `string \| null` | 否 | `YYYY-MM-DD` |
| `rest_days` | `int \| null` | 否 | 建议养豆天数 |
| `flavor_notes` | `string[]` | 否 | 规范中文风味词数组（去中英混杂、去口感词） |
| `mouthfeel_notes` | `string[]` | 否 | 酸甜醇厚/质感描述（如 `["酸度柔和", "口感干净"]`） |
| `weight_g` | `number \| null` | 否 | 购入克重（g） |
| `price_cny` | `number \| null` | 否 | 实付价格（人民币元） |
| `price_per_g` | `number \| null` | 自动计算 | `round(price_cny / weight_g, 4)` |
| `price_per_100g` | `number \| null` | 自动计算 | `round(price_per_g * 100, 1)` |
| `cost_per_cup_15g` | `number \| null` | 自动计算 | `round(price_per_g * 15, 2)` |
| `price_tier` | `string \| null` | 自动计算 | `T1` / `T2` / `T3` / `T4`（规则见下） |
| `purchase_channel` | `string \| null` | 否 | 枚举：`"淘宝"` \| `"抖音"` \| `"京东"` \| `"小红书"` \| `"小程序"` \| `"线下门店"` \| `"其他"` |
| `purchase_store_note` | `string \| null` | 否 | 具体店铺/渠道补充（如 `萃趣`） |
| `purchase_date` | `string \| null` | 否 | `YYYY-MM-DD` |
| `story` | `string \| null` | 否 | 这支豆子的客观背景/选品故事（过滤电商免责声明） |
| `card_story` | `string \| null` | 否 | 适合印在 3:4 豆卡上的精编故事（60–110 字；留空时自动截断 `story`） |
| `rating` | `number \| null` | 否 | 个人综合评分（`1.0–5.0`） |
| `repurchase` | `string \| null` | 否 | 枚举：`"会回购"` \| `"可偶饮"` \| `"不回购"` \| `null` |
| `personal_note` | `string \| null` | 否 | 个人短评 / 碎碎念 |
| `brew_count` | `int` | 否 | 冲煮次数（历史迁移可保留） |
| `legacy_id` | `string \| null` | 否 | 旧系统原始 ID（用于迁移溯源与幂等防重） |

---

## 三、克价分档规则（自动计算）

| 代码 | 档位名称 | 克价区间（¥/g） | 百克价参考 |
| :---: | :--- | :--- | :--- |
| `T1` | 口粮性价比档 | `≤ 0.20` | ≤ ¥20 / 100g |
| `T2` | 进阶日常档 | `(0.20, 0.45]` | ¥21–45 / 100g |
| `T3` | 精品微批档 | `(0.45, 0.80]` | ¥46–80 / 100g |
| `T4` | 高阶赏味档 | `> 0.80` | > ¥80 / 100g |

---

## 四、5 张实体知识表 + 个人口味共识档案规范

1. **`roasters.json`**：`{id, canonical_name, aliases[], city, country, typical_channels[], style_tags[], notes}`
2. **`origins.json`**：`{id, level ("country"|"region"|"subregion"|"village"), name_zh, name_en, parent_id, altitude_range, typical_flavors[], terroir_notes}`
3. **`producers.json`**：`{id, producer_type ("washing_station"|"estate"|"cooperative"|"exporter"), name_zh, name_en, origin_id, story_notes, highlights[]}`
4. **`varieties.json`**：`{id, canonical_name, name_en, aliases[], lineage_notes, typical_flavors[]}`
5. **`processes.json`**：`{id, category ("washed"|"natural"|"honey"|"experimental"), category_zh, name_zh, name_en, aliases[], method_notes, flavor_impact}`
6. **`taste_profile.json`（活的个人口味共识）**：`{updated_at, headline, preferred_traits[], caution_traits[], chapters[{period, title, summary}]}`，由 `db_ops.py sync-md` 自动渲染至 `knowledge/taste-profile.md` 并接入前端「轨迹」页。

### 单豆生命周期字段（Schema v1.2 增量）
- **`status`**（枚举，默认 `"drinking"`）：`"resting"`（养豆中）| `"drinking"`（在喝）| `"frozen"`（冷冻分装）| `"finished"`（已空袋）。豆卡馆默认展示活跃态（`resting`/`drinking`/`frozen`），一键切换查看 `finished` 或全部。
- **`finished_date`**（可选，`YYYY-MM-DD`）：喝完日期，无需强迫填写；与咖记咔叽增量同步时仅将 `remainingWeight <= 0` 作为晋升 `finished` 的布尔信号，不展示失真的实时剩余克重。

---

## 五、数据清洗护栏

- **绝不编造未知参数**：产地只写到国家就挂 `country` 节点，海拔/品种/处理法缺失就留 `null`。
- **过滤噪声文本**：自动剔除“本产品页面所示水果并非实物水果……”等免责声明。
- **风味词与口感词分离**：`花香/水蜜桃/甜橙` 入 `flavor_notes`；`酸度柔和/口感干净/body 扎实` 入 `mouthfeel_notes`。
- **品牌/品种归一化**：写入前优先匹配各词典的 `canonical_name` 和 `aliases`，避免重复建实体。

