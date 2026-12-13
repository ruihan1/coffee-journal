# 手冲咖啡豆卡与风土知识 Skill — PRD & 工程规格书（v1.2 · 最终交付基线）

> **工程方法论**：采用 **Spec-First（规格先行） + 垂直切片里程碑（M1–M4 验收制）**。用单一规格书锁死**数据契约、视觉约束、模块边界与验收标准**，现 M1–M4 全部完成交付。

---

## 1. 产品目标与核心用户旅程（User Journeys）

面向只喝手冲咖啡的个人用户，把零散的买豆、喝豆体验沉淀为**可检索档案 + 统一美学 3:4 双面豆卡 + 持续生长的风土知识库 + 随时可翻阅的个人 Archive 网页**。

| 场景编号 | 核心使用场景 | 输入形式 | 预期产出 |
| :---: | :--- | :--- | :--- |
| **UJ-1** | **新豆建档与出卡** | 电商详情文案 / 豆袋照片 / 几句口述 | 自动提取清洗字段 → 入库 → 补齐新实体知识卡 → 渲染 3 图一组豆卡 PNG（正面/反面/黑底双联）→ 同步刷新 Archive 网页 |
| **UJ-2** | **事后补录碎碎念与回购标签** | “给苹果派加短评，标成会回购” | 更新豆子记录的短评/复购/评分 → 重绘豆卡并刷新 Archive 网页 |
| **UJ-3** | **按克价/烘焙商复盘** | “T1/T2 档位里我最喜欢的豆子和烘焙商有哪些？” | 基于确定性脚本统计输出克价排行榜、烘焙商画像与复购清单 |
| **UJ-4** | **风土与知识学习** | “我喝过哪些埃塞古吉/Testi 的豆子？它们有什么共性？” | 调取对应知识卡 + 关联历史豆子做横向归纳 |
| **UJ-5** | **批量重渲染（换皮/打印兼容）** | 新增打印版或主题模板 | 读取同一份 JSON 档案，一条命令批量重出全部历史豆卡 |
| **UJ-6** | **随时随地翻阅个人 Archive（PC & 手机）** | 手机或电脑打开 `archive/index.html` 或 GitHub Pages | 极简博客形态，分**「豆卡馆」**（筛选/翻卡/详情）和**「图书馆」**（5 类知识与双向反链） |
| **UJ-7** | **咖记咔叽回流同步** | “导出一版最新的咖记咔叽修正导入备份” | 保留原小程序冲煮外键与方案，回填清洗后的豆子档案至 `exports/` |

---

## 2. 核心工程原则：LLM 与确定性代码的职责切分

```mermaid
flowchart LR
    Input["用户输入（商详文案 / 图片 / 口述）"] --> LLM["LLM 层（SKILL.md 驱动）"]
    LLM -->|"结构化 JSON + 精炼故事/知识"| Scripts["确定性脚本层（scripts/）"]
    Scripts -->|"JSON Schema 校验 + 归一化 + 克价计算"| DB["数据与知识库（data/ + knowledge/）"]
    DB -->|"单条/批量数据"| Renderer["豆卡渲染引擎（render_card.py）"]
    DB -->|"全量档案 + 知识库"| Builder["归档页生成器（build_archive.py）"]
    DB -->|"清洗数据回填"| Exporter["回流导出器（export_cajicaji.py）"]
    Assets["模板与剪纸图库（assets/ + design-tokens.md）"] --> Renderer
    Assets --> Builder
    Renderer --> Card["3 图一组高清 PNG 豆卡（front/back/spread）"]
    Builder --> Archive["单文件响应式 Archive HTML（豆卡馆 + 图书馆）"]
    Exporter --> Export["咖记咔叽无损导入 JSON（exports/）"]
```

- **交给 LLM（语义与知识）**：从杂乱文案抽字段、过滤电商免责声明、提炼精简豆子故事、基于三级信源规范起草产区/处理站/品种科普卡、做自然语言复盘解读。
- **交给确定性代码（`scripts/`）**：Schema 强制校验、别名归一化（`PINCLE` / `BIG SUR` / `Heirloom`）、克价/百克价/单杯成本/T1–T4 分档计算、ID 生成与实体外键维护、统计聚合、像素级双面豆卡导出、单文件 Archive HTML 编译、以及咖记咔叽无损导出。

---

## 3. 仓库架构（数据与 Skill 一仓解耦）

```text
coffee-journal/
├── data/                              # 6 张结构化 JSON（单一事实源）
├── knowledge/                         # 自动同步的 58 份 Markdown 知识手账（Obsidian Vault）
├── cards/                             # 全量 17 支豆子的 51 张 3:4 & 黑底双联高清 PNG
├── archive/index.html                 # 单文件自包含响应式网页（豆卡馆 + 图书馆）
├── exports/                           # 咖记咔叽无损修正回流导入版 JSON
├── index.html & .nojekyll             # GitHub Pages 根入口与静态直出声明
├── docs/                              # 项目设计、调研、PRD、迁移审计与交付档案
└── .agents/skills/coffee-bean-card/   # 完整 Skill 源码（Obsidian 默认隐藏，Antigravity 自动发现）
    ├── SKILL.md
    ├── references/                    # schema.md / design-tokens.md / knowledge-guide.md
    ├── assets/
    │   ├── templates/                 # card-front-3x4 / card-back-3x4 / card-spread-dark / archive-blog
    │   └── motifs/                    # 7 枚 Risograph 手工剪纸矢量 SVG 图形库
    └── scripts/                       # db_ops.py / render_card.py / build_archive.py / export_cajicaji.py / migrate_cajicaji.py
```

---

## 4. 最终锁定规格

1. **克价分档（自动计算）**：
   - `T1 口粮性价比档`：`≤ ¥0.20/g`（≤ ¥20/100g）
   - `T2 进阶日常档`：`¥0.21 – ¥0.45/g`（¥21–45/100g）
   - `T3 精品微批档`：`¥0.46 – ¥0.80/g`（¥46–80/100g）
   - `T4 高阶赏味档`：`> ¥0.80/g`（> ¥80/100g）
2. **豆卡视觉基线（v3.0 定稿）**：
   - **三图一组**：`*_front.png`（`1200×1600px` 3:4 暖白通底 + 醒目衬线烘焙商大标 + Risograph 剪纸图形 + 14 芒星双色轻撞 + 倾斜风味贴纸）、`*_back.png`（`1200×1600px` 3:4 暖白小票 + 等宽中英分行 Dot Leader + 居中条码）、`*_spread.png`（`2640×1840px` 深黑磨砂展台双联图）。
3. **个人 Archive 网页规格（`archive/index.html`）**：
   - 单文件自包含、零外部网络请求，PC/手机自适应，支持「豆卡馆」筛选/正反翻卡与「图书馆」5 大分类双向跳转，已通过 GitHub Pages 上线。
4. **数据质量与防幻觉护栏**：
   - 未知字段一律留 `null` 绝不脑补；不导入不准确的旧小程序冲煮均分；自动过滤电商免责声明。

---

## 5. 里程碑验收总览（全部完成）

| 里程碑 | 核心交付物 | 验收状态 |
| :--- | :--- | :---: |
| **M1：数据底座与历史迁移** | `db_ops.py`、`schema.md`、17 支历史豆子清洗迁移与二次补录、58 份 Markdown 知识手账 | ✅ 已验收 |
| **M2：v3.0 豆卡视觉定稿** | `design-tokens.md`、3 套双面/双联模板、7 枚 Risograph 剪纸 SVG、`render_card.py` | ✅ 已验收 |
| **M3：响应式 Archive 归档页** | `archive-blog.html`、`build_archive.py`、`archive/index.html`（PC/手机双端验证 + GitHub Pages 上线） | ✅ 已验收 |
| **M4：Skill 封装安装 & 全量产出** | 全部 17 支豆子 51 张 PNG、`SKILL.md` 安装就绪、`export_cajicaji.py` 与回流导入版 JSON | ✅ 已验收 |
