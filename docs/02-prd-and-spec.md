# 手冲咖啡豆卡与风土知识 Skill — PRD & 工程规格书（v2.0 · M1–M5 完整交付基线）

> **工程方法论**：采用 **Spec-First（规格先行） + 垂直切片里程碑（M1–M5 验收制）**。用单一规格书锁死**数据契约、视觉约束、模块边界与验收标准**，现 M1–M5 已全部完成验收并合入 `main`。

---

## 1. 产品目标与核心用户旅程（User Journeys）

面向只喝手冲咖啡的个人用户，把零散的买豆、喝豆体验沉淀为**可检索档案 + 统一美学 3:4 双面豆卡 + 持续生长的风土知识库 + 会随豆单演进的个人 Archive 网页（豆卡馆 / 轨迹 / 图书馆）**。

| 场景编号 | 核心使用场景 | 输入形式 | 预期产出 |
| :---: | :--- | :--- | :--- |
| **UJ-1** | **新豆建档、历史轻提示与图标自生长** | 电商详情文案 / 豆袋照片 / 几句口述 | 先读口味共识给轻提示 → 提取清洗入库 → 补齐新实体知识卡 → 新主风味自动补绘 SVG → 渲染 3 图一组豆卡 PNG → 同步刷新三栏网页 |
| **UJ-2** | **标记喝完与补录碎碎念/口味共识** | “苹果派喝完了，标成会回购” | 切换 `status: "finished"`（豆卡馆默认隐藏空袋）→ 更新短评/复购 → 必要时沉淀至 `taste_profile.json` → 刷新网页 |
| **UJ-3** | **按克价/烘焙商与口味演变复盘** | “我这几个月口味怎么变的？T1/T2 最推荐哪几支？” | 确定性脚本统计 + 活的口味共识档案 + 「轨迹」页 4 张趋势图与按月票根时间轴 |
| **UJ-4** | **风土与知识学习** | “我喝过哪些埃塞古吉/Testi 的豆子？它们有什么共性？” | 调取图书馆风土笔记（含首次解锁月份与处理法探索深度）+ 关联历史豆子横向归纳 |
| **UJ-5** | **批量重渲染（换皮/打印兼容）** | 新增打印版或主题模板 | 读取同一份 JSON 档案，一条命令批量重出全部历史豆卡 |
| **UJ-6** | **随时随地翻阅个人 Archive（PC & 手机）** | 手机或电脑打开 `archive/index.html` 或 GitHub Pages | 三栏暖纸报刊风单文件应用：**「豆卡馆」**（默认在喝豆架 / 价格规格表 / Spread 双联图一键下载）、**「轨迹」**（口味共识 + 4 张原生 SVG 趋势图 + 按月票根时间轴与里程碑）、**「图书馆」**（5 类知识双向反链与首次解锁印记） |
| **UJ-7** | **咖记咔叽定期无损增量同步与回流** | 定期导出新备份 JSON 发给 Agent | `sync_cajicaji.py` 仅以 `remainingWeight <= 0` 作为空袋状态信号，绝不覆盖已清洗风土，抽取新豆建档并回吐最新无损导入包 |

---

## 2. 核心工程原则：LLM 与确定性代码的职责切分

```mermaid
flowchart LR
    Input["用户输入（商详文案 / 图片 / 口述 / 备份 JSON）"] --> LLM["LLM 层（SKILL.md 驱动）"]
    LLM -->|"历史轻提示 + 结构化 JSON + 新风味 SVG"| Scripts["确定性脚本层（scripts/）"]
    Scripts -->|"JSON Schema 校验 + 归一化 + 克价计算"| DB["数据与口味共识库（data/ + knowledge/）"]
    DB -->|"单条/批量数据"| Renderer["豆卡渲染引擎（render_card.py）"]
    DB -->|"全量档案 + 趋势 + 里程碑"| Builder["归档页生成器（build_archive.py）"]
    DB -->|"无损增量同步与回填"| Syncer["双向同步器（sync_cajicaji.py / export_cajicaji.py）"]
    Assets["模板与 11 枚自生长剪纸图库（assets/ + design-tokens.md）"] --> Renderer
    Assets --> Builder
    Renderer --> Card["3 图一组高清 PNG 豆卡（front/back/spread）"]
    Builder --> Archive["单文件响应式三栏 Archive HTML（豆卡馆 / 轨迹 / 图书馆）"]
    Syncer --> Export["咖记咔叽无损导入 JSON（exports/）"]
```

- **交给 LLM（语义、审美与记忆）**：对照 `taste_profile.json` 给历史轻提示、从杂乱文案抽字段与去噪、提炼故事、按三级信源规范起草知识卡、遇新奇主风味按 Risograph 规范补绘 SVG、做阶段口味复盘解读。
- **交给确定性代码（`scripts/`）**：Schema 强制校验、别名归一化、克价/百克价/单杯成本/T1–T4 计算、首次解锁与自动里程碑推导、统计聚合、像素级双面豆卡导出、单文件三栏 Archive 编译、以及咖记咔叽无损增量同步与回流导出。

---

## 3. 仓库架构（数据与 Skill 一仓解耦）

```text
coffee-journal/
├── data/                              # 6 张核心 JSON + taste_profile.json（单一事实源）
├── knowledge/                         # 自动同步的 59 份 Markdown 手账（Obsidian Vault，含 taste-profile.md）
├── cards/                             # 全量 17 支豆子的 51 张 3:4 & 黑底双联高清 PNG
├── archive/index.html                 # 单文件自包含响应式三栏网页（豆卡馆 / 轨迹 / 图书馆）
├── exports/                           # 咖记咔叽无损修正回流导入版 JSON
├── index.html & .nojekyll             # GitHub Pages 根入口与静态直出声明
├── docs/                              # 项目设计、调研、PRD、迁移审计与 M5 生长系统蓝图
└── .agents/skills/coffee-bean-card/   # 完整 Skill 源码（Obsidian 默认隐藏，Antigravity 自动发现）
    ├── SKILL.md
    ├── references/                    # schema.md / design-tokens.md / knowledge-guide.md
    ├── assets/
    │   ├── templates/                 # card-front-3x4 / card-back-3x4 / card-spread-dark / archive-blog
    │   └── motifs/                    # 11 枚自生长 Risograph 手工剪纸矢量 SVG 图形库
    └── scripts/                       # db_ops.py / render_card.py / build_archive.py / sync_cajicaji.py / export_cajicaji.py / migrate_cajicaji.py
```

---

## 4. 最终锁定规格

1. **克价分档（自动计算）**：
   - `T1 口粮性价比档`：`≤ ¥0.20/g`（≤ ¥20/100g）
   - `T2 进阶日常档`：`¥0.21 – ¥0.45/g`（¥21–45/100g）
   - `T3 精品微批档`：`¥0.46 – ¥0.80/g`（¥46–80/100g）
   - `T4 高阶赏味档`：`> ¥0.80/g`（> ¥80/100g）
2. **豆卡视觉基线（v3.0 定稿 + 图标自生长）**：
   - **三图一组**：`*_front.png`（`1200×1600px` 3:4 暖白通底 + 醒目衬线烘焙商大标 + Risograph 剪纸图形 + 14 芒星双色轻撞 + 倾斜风味贴纸）、`*_back.png`（`1200×1600px` 3:4 暖白小票 + 等宽中英分行 Dot Leader + 居中条码）、`*_spread.png`（`2640×1840px` 深黑磨砂展台双联图）。
   - **图形库**：现内置 11 枚剪纸 SVG，遇到库外新主风味按 `design-tokens.md` 图标自生长协议持续扩充。
3. **个人 Archive 网页规格（`archive/index.html`）**：
   - 单文件自包含、零外部网络请求，PC/手机自适应，支持「豆卡馆（默认在喝 + 价格规格表 + Spread 双联图下载）」「轨迹（口味共识 + 4 张原生 SVG 趋势图 + 按月票根时间轴）」「图书馆（5 大分类 + 首次解锁与探索深度）」，已通过 GitHub Pages 上线。
4. **数据质量与防幻觉护栏**：
   - 未知字段一律留 `null` 绝不脑补；不导入不准确的旧小程序冲煮均分；不展示易失真的实时剩余克重；自动过滤电商免责声明。

---

## 5. 里程碑验收总览（全部完成）

| 里程碑 | 核心交付物 | 验收状态 |
| :--- | :--- | :---: |
| **M1：数据底座与历史迁移** | `db_ops.py`、`schema.md`、17 支历史豆子清洗迁移与二次补录、58 份风土手账 | ✅ 已验收 |
| **M2：v3.0 豆卡视觉定稿** | `design-tokens.md`、3 套双面/双联模板、首批 Risograph 剪纸 SVG、`render_card.py` | ✅ 已验收 |
| **M3：响应式 Archive 归档页** | `archive-blog.html`、`build_archive.py`、`archive/index.html`（PC/手机双端验证 + GitHub Pages 上线） | ✅ 已验收 |
| **M4：Skill 封装安装 & 全量产出** | 全部 17 支豆子 51 张 PNG、`SKILL.md` 安装就绪、`export_cajicaji.py` 与回流导入版 JSON | ✅ 已验收 |
| **M5：「生长感」系统全面升级** | 饮用状态流转（9 在喝 / 8 空袋）、`taste_profile.json`、4 枚新剪纸图标（扩容至 11 枚）与自生长协议、「轨迹」页 4 张原生 SVG 趋势图与按月票根时间轴、图书馆首次解锁印记、`sync_cajicaji.py` 无损增量同步 | ✅ 已验收 |
