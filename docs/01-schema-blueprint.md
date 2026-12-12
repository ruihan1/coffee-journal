# 手冲咖啡豆档案与“豆卡”系统设计蓝图（Step 1）

本方案基于你提供的 [咖记咔叽-数据备份-2026-12-12.json](file:///home/antigravity/upload/%E5%92%96%E8%AE%B0%E5%92%94%E5%8F%BD-%E6%95%B0%E6%8D%AE%E5%A4%87%E4%BB%BD-2026-12-12.json)（17 支真实豆子记录）与你的核心诉求设计，旨在解决三个根本问题：**字段规范不串位**、**烘焙商信息详略不一的兼容**、**随喝随学的知识沉淀**。

---

## 一、整体库表架构：1 张豆子主表 + 5 类可沉淀知识表

如果把所有信息塞进一张大宽表，产地、处理站、烘焙商的知识就只能作为死文本沉底。推荐采用**“豆子档案 + 实体知识库”解耦架构**：每次录豆子时引用实体，久而久之自动长出你的个人咖啡百科与烘焙商红黑榜。

```mermaid
erDiagram
    BEANS ||--o| ROASTERS : "roasted_by"
    BEANS ||--o| ORIGINS : "deepest_origin"
    BEANS ||--o| PRODUCERS : "processed_by"
    BEANS }o--o{ VARIETIES : "has_varieties"
    BEANS ||--o| PROCESSES : "uses_process"
    BEANS ||--o{ BLEND_COMPONENTS : "composed_of_when_blend"
    ORIGINS ||--o{ ORIGINS : "parent_region"
    PRODUCERS }o--|| ORIGINS : "located_in"

    BEANS {
        string id PK
        string bean_type "single_origin | blend"
        string product_name
        string display_title
        string roaster_id FK
        string origin_id FK
        string producer_id FK
        string lot_name
        int altitude_min
        int altitude_max
        string harvest_period
        string process_id FK
        string roast_level
        float agtron
        float weight_g
        float price_cny
        float price_per_g
        string price_tier
        string purchase_channel
        string[] flavor_notes
        string story
        string personal_note
        int rating
    }

    ROASTERS {
        string id PK
        string canonical_name
        string[] aliases
        string city
        string style_tags
        string notes
    }

    ORIGINS {
        string id PK
        string level "country | region | subregion | village"
        string name_zh
        string name_en
        string parent_id FK
        string terroir_notes
    }

    PRODUCERS {
        string id PK
        string producer_type "washing_station | estate | cooperative | exporter"
        string name_zh
        string name_en
        string origin_id FK
        string story_notes
    }

    VARIETIES {
        string id PK
        string canonical_name
        string[] aliases
        string lineage_notes
        string typical_flavors
    }

    PROCESSES {
        string id PK
        string category "washed | natural | honey | experimental"
        string sub_process
        string method_notes
    }
```

> [!TIP]
> **落地存储形态建议**：底层用**轻量结构化 JSON（或 SQLite）**做“单一事实源”（方便统计克价排行、筛产区、生成豆卡），同时由 Skill 自动维护一组可读性极强的 **Markdown 知识卡片**（按 `origins/`、`producers/`、`roasters/`、`varieties/`、`processes/` 分类）。这样既能精准跑数据和画图，你平时也能像翻咖啡手账一样随时阅读复习。

---

## 二、豆子主表（`beans`）字段设计与规范

为了兼容“极细精品微批次”与“信息寥寥的口粮豆”，所有字段明确划分为 **4 个层级**。

### 层级 1：核心标识与必填底线（Minimum Viable Bean）
> 只要满足这层（约 4~5 项），就能合法入库并生成好看的豆卡，**绝不卡壳**。

| 字段名 | 中文名 | 必填 | 格式/规范说明 |
| :--- | :--- | :---: | :--- |
| `id` | 唯一编号 | 自动 | `YYYYMM-NNN`（如 `202612-001`），可印在豆卡角落作收藏编号 |
| `bean_type` | 豆子类型 | **必填** | 枚举：`single_origin`（单品）/ `blend`（手冲拼配） |
| `product_name` | 商品名 | **必填** | 去除电商营销词（如“精品手冲冷萃黑咖啡豆美式”）与烘焙商前缀后的干净名，如 `日晒马森秋`、`话梅糖`、`花魁 11` |
| `roaster_id` | 烘焙商 | **必填** | 关联 `roasters` 表，自动归一化别名（如 `PINCLE`/`pincle拼一口` → `PINCLE`） |
| `origin_id` | 最细产地 | **单品必填** | 关联 `origins` 树中**已知的最细一级**（只知国家就挂国家，细到村就挂村，向上自动带出父级路径） |
| `process_id` | 处理方式 | **推荐必填** | 关联 `processes` 表：大类（水洗/日晒/蜜处理/特殊发酵）+ 细分名（如“氮气定向发酵”） |
| `flavor_notes` | 官方风味描述 | **推荐必填** | 规范中文数组，如 `["玉兰花", "水蜜桃", "佛手柑"]`。**规范**：只放风味物象，把“酸度柔和/口感干净”拆到口感备注，中英统一 |

> [!NOTE]
> **关于你提到的第 1 项「名称」怎么兼顾称呼与检索？**
> 推荐**三段分离，不要手动拼长名字**：
> - **`product_name`（怎么叫它）**：极简短名，如 `马森秋`、`野地温泉`
> - **`display_title`（豆卡主标题）**：根据信息自动排版，如主标 `日晒马森秋` + 副标 `西达玛 · 阿贝格纳`
> - **`search_key`（自动生成的检索全称）**：`[烘焙商] 商品名 | 产地路径 | 处理法 | 品种 | 产季`，程序自动维护，搜任何关键词都能一秒命中。

---

### 层级 2：精品风土细项（全部可选，有就填，无则优雅折叠）
完美覆盖你列出的 2~10 号字段，并避免旧数据中 `farm`、`altitude`、`variety` 互相串位的问题：

| 字段名 | 中文名 | 规范与清洗规则 |
| :--- | :--- | :--- |
| `origin_path` | 国家 / 产区 / 区域 / 村 | **不手动重复填四列**，而是由 `origin_id` 在地理树上自动展开为 `{country, region, subregion, village}` 四级，缺哪级留空即可（例如卢旺达没有“村”就停在“吉昆比县”） |
| `producer_id` | 处理站 / 庄园 / 合作社 | 关联 `producers` 表，严格区分类型（处理站如 `Yaye-Testi`、庄园如 `NOVA`、合作社如 `沃卡合作社`），彻底告别把 `SOE` 或县名填进 `farm` |
| `lot_name` | 批次名（Lot Name） | 原样保留英文或官方命名，如 `Masincho Premium`、`Sewda`、`Lot #04` |
| `variety_ids` | 品种（可多选） | 数组，关联 `varieties` 表并归一化别名（如 `原生种`/`当地原生种`/`Heirloom` 统一为 `Heirloom 埃塞原生种`；精确编号如 `74110`、`74158` 独立建项） |
| `altitude_min` / `altitude_max` | 海拔（米） | 存整数（如 `1900`, `2100`），单一值则只填 `min`。展示统一为 `1900–2100m` 或 `2300m`（防止再误填入 `74158` 这类品种编号） |
| `harvest_period` | 采收时间 / 产季 | 统一两种合法格式：精确月份 `2026-01` 或 产季 `25/26` |
| `roast_level` | 烘焙度 | **手冲强建议保留（可选）**。统一 5 档枚举：`极浅` / `浅` / `中浅` / `中` / `中深`，告别 `cinnamon`/`city`/`high`/`agtron-95` 混杂 |
| `agtron` | Agtron 色值 | 可选数值（如 `95.4`、`97`），可标注粉值/豆值 |
| `roast_date` / `rest_days` | 烘焙日期 / 建议养豆期 | 可选，便于回看喝豆时间线 |

---

### 层级 3：性价比、购买与个人体验（全部可选）
直接回应你的新增需求，帮你沉淀“各克价档位最爱”与“宝藏烘焙商”：

| 字段名 | 中文名 | 规范与计算规则 |
| :--- | :--- | :--- |
| `weight_g` | 克重（g） | 数值，如 `100`、`120`、`150` |
| `price_cny` | 实付价格（元） | 数值，如 `28.26`、`88` |
| `price_per_g` | **克价（自动计算）** | `price_cny / weight_g`，同时派生 **百克价（¥/100g）** 与 **单杯成本（按手冲 15g 粉算）** |
| `price_tier` | **克价档位（自动归档）** | 根据你现有 17 支豆子的真实价格分布，建议分 4 档（见下表） |
| `purchase_channel` | 购买渠道 | 规范枚举：`淘宝` / `抖音` / `京东` / `小程序`（备注店名如萃趣）/ `线下门店` / `其他` |
| `purchase_date` | 购买/记录日期 | `YYYY-MM-DD` |
| `rating` | 个人喜爱度（可选） | 建议 1~5 星，外加可选标签 `repurchase`: `会回购` / `可偶饮` / `不回购` —— **有了这个，才能真正归纳出“每个克价档位的最爱”** |
| `personal_note` | 个人短评 / 碎碎念 | 可选自由文本，记录你的真实体感（如“配 pd 巧克力司康赞”“酸 埃塞味”“比店里有点寡淡”） |

#### 基于你现有 17 支豆子校准的「克价分档」建议

| 档位代码 | 档位名称 | 克价区间（¥/g） | 百克价参考 | 单杯成本（15g） | 你历史记录中的代表豆 |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **T1** | 口粮性价比档 | `≤ ¥0.20` | ≤ ¥20 / 100g | ≤ ¥3.0 | IRIS 话梅糖(0.14)、共生柑橘茉莉(0.15)、Quinn 花魁11(0.19) |
| **T2** | 进阶日常档 | `¥0.21 – ¥0.45` | ¥21–45 / 100g | ¥3.1–6.8 | PINCLE 苹果派(0.24)、辛鹿花野(0.26)、河川水流 Gedeb(0.30) |
| **T3** | 精品微批档 | `¥0.46 – ¥0.80` | ¥46–80 / 100g | ¥6.9–12.0 | BIG SUR 希尔达(0.59)、BIG SUR 马森秋(0.59) |
| **T4** | 高阶赏味档 | `> ¥0.80` | > ¥80 / 100g | > ¥12.0 | 日光城 米兰西瓜(0.95) |

---

### 层级 4：豆子的“故事”与“知识沉淀”机制

| 字段名 | 中文名 | 设计思路 |
| :--- | :--- | :--- |
| `story` | 这支豆子的故事 | 只存**属于这支豆子本身的叙事**（如“2026 产地行在 Testi 28 支盲测中脱颖而出”或“NOVA 女性庄园获 2024 Best of Rwanda”）。Skill 录入时自动过滤掉“本图水果非实物”这类电商免责声明 |
| `mouthfeel_notes` | 酸甜醇厚/口感描述 | 可选，存放官方或你的质感词（如“body 扎实紧致”“酸度柔和”“触感干净”），不污染风味轮标签 |
| `knowledge_links` | 自动关联知识卡 | 由系统自动把本豆挂到对应的 `origins` / `producers` / `varieties` / `processes` / `roasters` 实体下 |

#### 知识沉淀怎么运转（避免只记不学）？
每次你通过 Skill 录入一支新豆子：
1. **自动查重与建卡**：如果出现库里没有的新实体（例如第一次喝到 `Arbegona 阿贝格纳` 产区、或 `Yaye-Testi 处理站`、或 `74158 品种`），Skill 自动整理一段精炼的科普卡片（风土特征、历史背景、典型风味）沉淀进对应知识表。
2. **老实体自动复盘**：如果这个实体已经存在（例如你又喝了一支 `PINCLE` 或又喝了一支 `古吉` 豆），系统自动把新豆关联上去，你可以随时问：
   - *“我喝过哪些埃塞古吉的豆子？水洗和日晒我更喜欢哪个？”*
   - *“T1/T2 克价档位里，我评分最高的 3 支豆子和烘焙商是谁？”*
   - *“Testi 处理站的豆子整体给我什么印象？”*

---

### 拼配豆兼容机制（`blend_components`）
当 `bean_type = "blend"`（例如你的“野地温泉”或“苹果派”）时：
- 主表保留共同字段：`product_name`、`roaster_id`、`roast_level`、`flavor_notes`、克重价格、故事、短评。
- 地理/处理法/品种下沉到数组字段 `blend_components`，每条成分复用单品字段（均可选）：
  ```json
  "blend_components": [
    { "origin": "埃塞俄比亚", "process": "厌氧日晒", "varieties": ["Heirloom"], "altitude": "1750m", "ratio_pct": null },
    { "origin": "哥伦比亚",   "process": "水洗",     "varieties": ["卡杜拉"],   "altitude": "1670m", "ratio_pct": null },
    { "origin": "中国·云南",  "process": "水洗",     "varieties": ["卡蒂姆"],   "altitude": "1450m", "ratio_pct": null }
  ]
  ```
- 这样拼配豆既不会塞爆主表字段，也能在豆卡上清晰展示“配方组成”。

---

## 三、豆卡的尺寸策略与“详略兼容”排版法则

### 1. 尺寸与未来打印兼容方案
- **首选画布比例：`3:4` 竖版**（输出 `1200 × 1600 px` 高清图，等效 300 DPI 下 `101.6 × 135.5 mm`）：
  - **发小红书 / 手机相册收藏**：`3:4` 是小红书信息流占屏面积最大、视觉最稳的黄金比例；
  - **未来实体打印无缝兼容**：`3:4` 可以直接等比印成精品咖啡馆常用的 `90 × 120 mm` 或 `75 × 100 mm` 厚卡纸收藏卡；同时因为数据与渲染彻底分离，以后加一个 `A6 明信片 (105×148mm)` 或 `名片双面版` 打印模板，**所有历史豆子可以一键批量重出，零返工**。

### 2. 固定骨架 + 弹性模块（让极细豆不挤、极简豆不空）
豆卡采用**四段式固定骨架**，无论烘焙商给了 4 个字段还是 14 个字段，视觉重心始终统一：

1. **顶部识别带（固定）**：风味主题色条（根据主风味自动配色，如柑橘橙、莓果红、花香淡紫）+ 收藏编号 + **烘焙商** + **豆名主标题** + 右上角小徽章（`单品/拼配`、`烘焙度`、`克价档位/¥0.xx/g`）。
2. **风味核心区（固定焦点）**：醒目的风味标签胶囊（官方风味词），哪怕产地只知道“埃塞俄比亚”，这一块依然饱满抓眼。
3. **风土参数区（智能自适应）**：
   - **地理面包屑合并**：只显示有值的层级，如 `埃塞俄比亚 · 西达玛 · 阿贝格纳` 或单级 `埃塞俄比亚`，绝不出现“村：暂无”的尴尬空项。
   - **细项胶囊自适应列数**：处理站、Lot、品种、海拔、采收季按实际存在的数量自动排 2 列或 3 列。
   - **拼配模式**：自动切换为“拼配组成条”，按行展示每支组成豆的产地+处理法+品种。
4. **底部叙事与私语区（智能切换）**：
   - 有 `story` → 显示精炼的「豆子故事」块（自动控制在适合卡片阅读的 60~120 字精编版，完整长故事保留在数据库里）；
   - 有 `personal_note` → 显示「我的碎碎念」引用条（带评分星级）；
   - 两者都缺时 → 底部改为极简印章栏（烘焙/购入日期 + 购买渠道 + 克重价格），留白克制高级。

---

## 四、用你备份里的 3 支真实豆子试跑（效果对照）

下面挑了 3 支信息跨度最大的真实记录，演示这套规范如何“吃进去杂乱信息，吐出来干净档案”：

### 案例 A：高信息密度精品单品（`#09 BIG SUR 日晒马森秋`）
- **原数据痛点**：处理站、真实品种 `74158`、采收时间 `2026.1` 全埋在 `note` 里；`beanVarieties` 误填了批次名 `Masincho`；`brand` 写了 `BIG SUR COFFEE`（与另一支 `BIG SUR` 不统一）。
- **规范入库后**：
  - `product_name`: `日晒马森秋` | `roaster`: `BIG SUR`（归并）
  - `origin_path`: `埃塞俄比亚 → 西达玛 (Sidama) → 阿贝格纳 (Arbegona)`
  - `producer`: `Yaye-Testi 处理站`（类型：处理站） | `lot_name`: `Masincho Premium`
  - `varieties`: `["74158"]` | `altitude`: `2300m` | `harvest_period`: `2026-01` (`25/26产季`)
  - `process`: `日晒` | `roast_level`: `浅`
  - `flavor_notes`: `["杏桃", "桃子果肉", "甜橙", "苹果汁"]`
  - `price`: `¥88 / 150g` → **`¥0.59/g`（T3 精品微批档，单杯 ¥8.8）** | `channel`: `线下门店`
  - **自动沉淀知识卡**：`阿贝格纳产区`、`Yaye-Testi 处理站`、`74158 品种`、`BIG SUR 烘焙商`

### 案例 B：信息极简的口粮单品（`#14 YE COFFEE 花魁·SOE`）
- **原数据现状**：无海拔、无处理站、无品种、无采收季、无故事，但在冲煮记录里留过一句短评“这个豆子是真一般”（3 星）。
- **规范入库后**：
  - `product_name`: `花魁 SOE` | `roaster`: `YE COFFEE`
  - `origin_path`: `埃塞俄比亚`（不强迫补填未知产区）
  - `process`: `传统日晒` | `roast_level`: `中`（原 `city` 归一化）
  - `flavor_notes`: `["花香", "水蜜桃", "红酒"]`
  - `price`: `¥25.42 / 227g` → **`¥0.11/g`（T1 口粮档，单杯 ¥1.7）**
  - `rating`: `3★` | `personal_note`: `这个豆子是真一般`
  - **豆卡表现**：参数区仅紧凑展示“埃塞俄比亚 / 传统日晒 / 中烘”，底部放上你的 3★ 碎碎念，画面干练不留死空。

### 案例 C：多产国手冲拼配豆（`#15 小飞机 野地温泉`）
- **原数据痛点**：主表 `altitude` 误填了 `74158`；三支拼配豆挤在 `blendBeans` 里难以展示。
- **规范入库后**：
  - `bean_type`: `blend` | `product_name`: `野地温泉` | `roaster`: `小飞机咖啡`
  - `roast_level`: `中浅` | `price`: `¥21.24 / 200g` → **`¥0.11/g`（T1 口粮档）** | `channel`: `淘宝`
  - `blend_components`:
    1. `埃塞俄比亚` · `厌氧日晒` · `Heirloom / SL28 / SL32` · `1750m`
    2. `哥伦比亚` · `水洗` · `卡杜拉` · `1670m`
    3. `中国·云南` · `水洗` · `卡蒂姆` · `1450m`
  - **豆卡表现**：自动切换为「拼配组成」区块，三行清晰展示配方。

---

## 五、下一步进入设计/实现前，请你拍板 3 个小问题

1. **字段与分档**：上面的字段清单（尤其是新增的 `烘焙度/Agtron`、`喜爱度评分`、`4 档克价区间`）是否符合你的习惯？有想增删或调整档位边界的吗？
2. **豆卡视觉风格偏好**：你希望生成的小红书 3:4 豆卡更偏向哪种审美路线？
   - **A. 精品咖啡馆极简纸卡风**（米白/棉纸质感、精致细线排版、按风味变化点缀色，耐看、发小红书和打印都高级）
   - **B. 复古票据/藏书票档案风**（编号邮戳、等宽字体参数表、杂志感强）
   - **C. 清新视觉色卡风**（大面积柔和渐变或风味色块，更偏小红书高颜值吸睛）
3. **历史数据迁移**：等 Skill 搭好后，是否希望我们顺手把 [咖记咔叽-数据备份-2026-12-12.json](file:///home/antigravity/upload/%E5%92%96%E8%AE%B0%E5%92%94%E5%8F%BD-%E6%95%B0%E6%8D%AE%E5%A4%87%E4%BB%BD-2026-12-12.json) 里已有的 **17 支豆子**全部清洗导入新库（顺便生成首批知识卡），作为你的初始豆库？
