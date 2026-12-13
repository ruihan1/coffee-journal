# M5 架构蓝图与产品需求文档（PRD）：「生长感」手冲豆卡系统

- **版本**：`v2.0 · 已验收合入 main`
- **开发分支**：`feat/m5-living-growth`（已完成开发、PC & 手机实机验收，并已合并至 `main` 上线 GitHub Pages）
- **核心主题**：让整个 `coffee-journal` 与 `coffee-bean-card` Skill 从“静态记录工具”进化为**会跟着你的每一袋豆子一起长大的活系统（Living Coffee Vault）**。

---

## 一、竞品与标杆项目调研摘要

在设计 M5 之前，调研了全球咖啡圈与个人品饮/收藏领域的代表产品，重点考察**产品形态、数据开放度/接口能力、库存解耦与味觉成长 UX**：

| 项目 / 产品 | 定位与形态 | 开放度与接口能力 | 最值得借鉴的设计 | 我们刻意不做的点 |
| :--- | :--- | :--- | :--- | :--- |
| **[Beanconqueror](https://github.com/graphefruit/beanconqueror)** | 全球最知名的**开源免费**本地优先咖啡追踪 App（iOS / Android，支持中文） | **无公网云端 REST API**（本地离线架构）；但开放 **`.zip` / `.json` 全量导入导出**、NFC/QR 豆卡分享、自填 Key 的 AI 扫豆袋、蓝牙电子秤直连（泰摩/Acaia/Decent 等），并支持向 Visualizer 自动上传萃取曲线 | ① 豆子生命周期明确分层：**Open（在喝）/ Frozen（冷冻分装）/ Finished（已空袋归档）**；<br>② 统计支持按「购入日 / 烘焙日 / 开封日」维度切换，且排除归档项；<br>③ 年度 **Unwrap** 复盘卡片；<br>④ 用户 100% 掌控本地 JSON 数据 | 不做重度冲煮参数/蓝牙秤实时流速曲线（避免记录变重） |
| **[Visualizer.coffee](https://github.com/miharekar/visualizer)** | 开源意式萃取曲线云端分析平台（Ruby/Postgres） | 提供完整的 **OAuth 2.0 JSON REST API**（区分 `read` / `upload` / `write` 权限） | 标准化数据契约与开放适配器思路 | 面向意式 `.shot` 压力/流速数据，不适合纯手冲风土与豆卡沉淀 |
| **Sips / Drinkist / Cupello** | 新一代个人饮品日志 App（2025–2026） | 封闭移动 App，主打本地或账号同步 | ① **Conclusion-First Insights（结论先行洞察）**：先用人话总结口味偏好，再配轻图表；<br>② **票根 / 护照式分享模板**；<br>③ **Recall-first（为下次买豆服务）**：10 秒查清喜欢什么、踩过什么坑 | 不做泛饮品大杂烩、不做付费订阅墙 |
| **Letterboxd** | 个人观影档案与日记标杆 | 提供 JSON API（面向授权集成）与 CSV 导出 | ① **Diary（按月时间轴）**把零散消费串成个人成长史；<br>② **Neutrality（不强行卷排名）**：重诚实记录与个人标签而非打分焦虑 | 不做社交广场与粉丝互动 |
| **咖记咔叽（现有小程序）** | 微信端手冲记录小程序 | **无开放 API**，但支持手动导出/导入完整 JSON 备份（含 `supplies[]`、`remainingWeight`、`brewingRecords[]`） | 手机端日常随手建档与空袋归零顺手 | 商详字段易脏、冲煮扣重过重、无风土知识库与味觉轨迹复盘 |

---

## 二、M5 核心理念：「生长感（Living Growth）」四大支柱

```mermaid
flowchart LR
    NewBean["新购入 / 喝完 / 补碎碎念"] --> G1["1. 视觉生长<br/>11 枚剪纸图标 + 新风味自动补绘 SVG"]
    NewBean --> G2["2. 认知生长<br/>图书馆自动解锁词条 + 首次解锁印记"]
    NewBean --> G3["3. 时间生长<br/>在喝豆架流转 → 轨迹时间轴 + 4 张演变图 + 自动里程碑"]
    NewBean --> G4["4. 助手生长<br/>更新个人口味共识 → 下次买豆前给出历史轻提示"]
```

### 支柱 1：视觉的生长 — Risograph 风味图标库自扩展
- **已落地扩展**：在原有 7 枚剪纸 SVG 基础上，M5 预补了 **4 枚高频手冲风味剪纸图标**（`tropical_pineapple.svg` 热带水果、`tea_leaf.svg` 茶感、`cocoa_nut.svg` 可可坚果、`cherry_wine.svg` 樱桃酒香），当前素材库共 **11 枚**，并在 `render_card.py` 注册对应双色撞色主题。
- **长期自生长协议**：已写入 `SKILL.md` 与 `references/design-tokens.md`——未来录入新豆子若首位主风味落在现有 11 枚之外且具有清晰物象，按同一套 Risograph 剪纸规范（`viewBox="0 0 260 260"`、`id="riso"` 微噪点滤镜、无黑描边色块、`{{PRIMARY}}`/`{{SECONDARY}}`/`{{LEAF}}` 3 色占位）当场新绘 SVG 存入 `assets/motifs/` 并注册关键词。「轨迹」页实时展示已点亮的迷你剪纸邮票进度。

### 支柱 2：认知的生长 — 风土图书馆滚雪球与“首次解锁”印记
- `db_ops.py` 与 `build_archive.py` 按关联豆子的最早 `purchase_date` 自动计算每条产区、处理站、豆种、处理法、烘焙商词条的 **`首次解锁 YYYY-MM`** 与跨豆处理法探索深度，同步输出至 `knowledge/**/*.md` 与前端图书馆。

### 支柱 3：时间的生长 — 方案 B 三栏架构（豆卡馆 × 轨迹 Journey × 图书馆）

| 主导航栏目 | 定位与职责 | 核心能力 |
| :--- | :--- | :--- |
| **1. 豆卡馆 `Archive`** | **当下的手冲豆架（Active Shelf）** | **默认只显示「在喝 / 养豆」**，顶部胶囊一键切换「已空袋」或「全部归档」；弹窗内保留「价格与渠道」规格表与一键下载正反双联高清 Spread。 |
| **2. 轨迹 `Journey`** | **个人味觉进化史与消费复盘** | ① **结论先行·活的个人口味共识卡** + 迷你剪纸图标点亮进度条；<br>② **4 张报刊风原生 SVG 演变趋势图**（零外部图表库、离线秒开）：克价演变轨迹图（点击圆点直达豆卡）、按月烘度迁移堆叠条、处理法与产国版图、高频风味词偏好榜；<br>③ **3 阶段演进章节卡 + 按月票根时间轴**（默认倒序，支持一键切正序），自动点亮首次里程碑徽章，点击任意票根直达完整双面豆卡。 |
| **3. 图书馆 `Library`** | **持续滚雪球的风土与烘焙商百科** | 沿用 5 大分类，新增「首次解锁月份」与处理法探索深度标记；点击豆子芯片原地弹出双面豆卡不丢滚动位置。 |

### 支柱 4：助手的生长 — 活的个人口味共识档案（Taste Profile）
- 新增 [data/taste_profile.json](../data/taste_profile.json)（同步生成 [knowledge/taste-profile.md](../knowledge/taste-profile.md)），沉淀已确认偏好、已确认避坑边界与阶段演进章节。
- `SKILL.md` 已固化对话联动规则：录入新豆前先读取个人口味共识与历史豆单，给出克制、有依据的轻提示；补录新碎碎念/回购反馈时按需沉淀更新。

---

## 三、数据模型增量实现（Schema v1.2）

1. **`data/beans.json` 极轻生命周期字段**：
   - `status`：`"resting"`（养豆中）| `"drinking"`（在喝）| `"frozen"`（冷冻分装）| `"finished"`（已空袋）；缺省向后兼容 `"drinking"`。
   - `finished_date`（可选）：`YYYY-MM-DD`，不强迫填写。
   - **刻意不展示实时剩余克重**：日常手冲不逐杯称重，仅在喝完时归零；现有 17 支已按原备份余量初始化为 **9 支在喝 / 8 支已空袋**。
2. **`data/taste_profile.json`**：承载 `headline`、`preferred_traits[]`、`caution_traits[]` 与 `chapters[]`。
3. **自动里程碑推导（零手工填写）**：编译时按时间正序自动标注 `✦ 入坑第一袋`、`✦ 首次<国家>`、`✦ 首次<处理法>`、`✦ 首次极浅烘`、`✦ 首次 T3/T4 档`、`✦ 同豆双烘度对照`。

---

## 四、「咖记咔叽」定期无损增量同步工作流（`sync_cajicaji.py`）

```mermaid
flowchart TD
    UserApp["咖记咔叽日常使用<br/>（随手新记豆子 / 喝完手动归零）"] -->|"每 2–4 周导出一次备份 JSON"| Sync["发给 Agent 执行 sync_cajicaji.py"]
    Sync --> Check{"按 legacy_id 比对"}
    Check -->|"已入库豆子"| UpdateStatus["仅以 remainingWeight <= 0 作为空袋信号<br/>自动晋升为 status = finished<br/>绝不覆盖已清洗的风土/故事/碎碎念"]
    Check -->|"发现新增豆子"| NewDraft["抽取新豆候选 → 清洗入库 → 补知识<br/>→ 遇新风味绘新 SVG → 出三联豆卡"]
    UpdateStatus --> Rebuild["重建 knowledge/ 与 archive/index.html"]
    NewDraft --> Rebuild
    Rebuild --> ExportBack["可选 --export-out 输出最新无损回流 JSON<br/>随时可导回咖记咔叽保持一致"]
```

- 保持外部适配器解耦：未来如需接入 Beanconqueror `.zip`/`.json`，新增独立导入脚本即可无缝复用同一套核心 Schema。

---

## 五、已拍板决策与验收状态

| 里程碑切片 | 核心交付物 | 状态 |
| :--- | :--- | :---: |
| **M5.1 数据层 & 增量同步** | `db_ops.py`（`status` / `taste_profile.json` / `first_unlocked`）、`data/taste_profile.json`、17 支豆子 9 在喝 / 8 空袋初始化、`sync_cajicaji.py` 实测通过 | ✅ 已验收 |
| **M5.2 图标扩容 & 方案 B 前端** | 新增 4 枚剪纸 SVG（共 11 枚）、`build_archive.py` 趋势与里程碑引擎、`archive-blog.html` 三栏架构（默认在喝 + 轨迹默认倒序 + 价格表 & Spread 下载）、PC & 手机实机截图通过 | ✅ 已验收 |
| **M5.3 Skill 生长规则升级** | `SKILL.md`、`references/schema.md`、`references/design-tokens.md` 同步升级并覆盖安装 `coffee-bean-card` Skill | ✅ 已验收 |
| **M5.4 合并 `main` & 全局收口** | `feat/m5-living-growth` 合入 `main`，统一更新 `README.md` 与 `docs/` 口径并推送触发 GitHub Pages 上线 | ✅ 已验收 |
