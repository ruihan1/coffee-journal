<div align="center">

# ☕ Coffee Journal

**会生长的个人手冲咖啡档案馆 · 3:4 Risograph 剪纸双面小票 · 味觉轨迹 & 风土 Obsidian Vault**

[![Live Site](https://img.shields.io/badge/Live%20Archive-豆卡馆%20·%20轨迹%20·%20图书馆-191613?style=flat-square)](https://ruihan1.github.io/coffee-journal/)
[![Beans](https://img.shields.io/badge/Beans-20%20支（11%20在喝%20%2F%209%20空袋）-E59C38?style=flat-square)](./data/beans.json)
[![Knowledge](https://img.shields.io/badge/Knowledge-70%20份风土与溯源手账-558E74?style=flat-square)](./knowledge)
[![Cards](https://img.shields.io/badge/Cards-60%20张%203:4%20豆卡-DC4C35?style=flat-square)](./cards)
[![Motifs](https://img.shields.io/badge/Motifs-12%20枚自生长剪纸图标-C84968?style=flat-square)](./.agents/skills/coffee-bean-card/assets/motifs)
[![Skill](https://img.shields.io/badge/Agent%20Skill-coffee--bean--card-547F9F?style=flat-square)](./.agents/skills/coffee-bean-card/SKILL.md)

*把每一袋喝过的手冲咖啡，沉淀成一张有呼吸感的双面小票豆卡、一条看得见审美演变的味觉轨迹，和一座随豆单持续生长的风土图书馆。*

👉 **在线浏览（PC & 手机自适应）**：[**https://ruihan1.github.io/coffee-journal/**](https://ruihan1.github.io/coffee-journal/)

</div>

---

## ✨ 豆卡成品预览（v3.0 · 暖白通底 × Risograph 剪纸 × 中英分行小票）

每支豆子由确定性渲染引擎一键产出 **三图一组**：`1200×1600px` 3:4 正面封面（小红书图 1 / 打印正面）、`1200×1600px` 3:4 反面点阵小票（小红书图 2 / 打印背面）、以及 `2640×1840px` 深黑磨砂展台双联图（在线网页详情弹窗内亦支持一键下载高清 Spread）。

<table>
  <tr>
    <td align="center" width="50%">
      <img src="./cards/202609-007_BIGSUR_%E6%97%A5%E6%99%92%E9%A9%AC%E6%A3%AE%E7%A7%8B_spread.png" alt="BIG SUR 日晒马森秋" /><br />
      <sub><b>BIG SUR · 日晒马森秋</b>（极细单品 · 杏桃剪纸 × 丁香星芒）</sub>
    </td>
    <td align="center" width="50%">
      <img src="./cards/202612-001_PINCLE_%E8%8B%B9%E6%9E%9C%E6%B4%BE%EF%BC%88%E6%89%8B%E5%86%B2%E7%89%88%EF%BC%89_spread.png" alt="PINCLE 苹果派" /><br />
      <sub><b>PINCLE · 苹果派（手冲版）</b>（卢旺达双站拼配 · 复古红苹果 × 鼠尾草星芒）</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="./cards/202610-001_%E6%97%A5%E5%85%89%E5%9F%8E_%E7%B1%B3%E5%85%B0%E8%A5%BF%E7%93%9C_spread.png" alt="日光城 米兰西瓜" /><br />
      <sub><b>日光城 · 米兰西瓜</b>（哥伦比亚 Finca Milán · 西瓜切块 × 瓜皮绿星芒）</sub>
    </td>
    <td align="center" width="50%">
      <img src="./cards/202609-003_YECOFFEE_%E8%8A%B1%E9%AD%81SOE_spread.png" alt="YE COFFEE 花魁 SOE" /><br />
      <sub><b>YE COFFEE · 花魁 SOE</b>（极简信息兼容 · 森林白花 × 不回购碎碎念）</sub>
    </td>
  </tr>
</table>

---

## 🌱 四维「生长感」设计：为什么做它？

传统记豆小程序像“流水账本”：字段死板、喝完的豆子堆满首页、既不好晒图也看不出自己的审美变化。**Coffee Journal** 是一个 **「AI 助理 + 会生长的个人手冲咖啡博物馆」**：

- **视觉生长**：内置 11 枚 Risograph 手工剪纸风味 SVG，录入新豆遇到全新主风味时按统一规范自动补绘新图标。
- **认知生长**：每次遇到新产区、处理站、豆种或烘焙商自动建卡并联网核实权威公开资料，标注**「首次解锁月份」**与跨豆处理法探索深度；内置 **13 份国际权威溯源学习书单** 与**交互式「语义关系图谱」**（4 组视角 + 带中文标签有向连线）。
- **时间生长**：豆卡馆默认聚焦**「在喝 / 养豆」**（一键切已空袋/全部）；**「轨迹 Journey」**专页用 4 张原生 SVG 趋势图 + 按月票根时间轴 + 自动里程碑完整记录你的味觉演变。
- **助手生长**：维护活的**个人口味共识档案（`taste_profile.json`）**，下次录入新豆前结合你的过往偏好与避坑边界给出轻提示。

```text
丢一段商详 / 豆袋照 / 一句“喝完了” / 定期的咖记咔叽备份给 AI
      │
      ▼
[ data/ 豆子、风土词典、权威溯源清单与个人口味共识 ]  ←── 唯一事实源（Schema 严格校验）
      │
      ├──► cards/        （小红书左滑 / 相册收藏 / 未来打印的 3 图一组豆卡）
      ├──► archive/      （PC & 手机三栏网页：豆卡馆 / 轨迹 / 图书馆含语义图谱与溯源书单）
      ├──► knowledge/    （直接用 Obsidian 打开慢慢复习的 60 份风土、口味与溯源手账）
      └──► exports/      （无损回流导回「咖记咔叽」小程序的修正备份）
```

---

## 💬 日常怎么用？（6 个真实对话场景）

配合已安装的 `coffee-bean-card` Skill，日常完全不需要手改 JSON 或敲命令，直接用大白话跟 AI 对话即可：

| 场景 | 直接这样说 | 系统自动帮你完成 |
| :--- | :--- | :--- |
| **1. 录一支新豆** | *“帮我记一支新豆，淘宝 38 块买了 100g，商详文案是：……”* | 读口味共识给历史轻提示 → 清洗入库算克价与 T1–T4 → 补知识词条并核实公开背景 → 遇新风味自动补绘 SVG → 出 3 图豆卡 → 刷网页推送 |
| **2. 标记喝完 / 补碎碎念** | *“《苹果派》喝完了，凉了红糖栗子香很足，标成会回购”* | 切状态为 `finished`（首页清爽退场）→ 更新碎碎念与复购 → 必要时更新个人口味共识 → 刷新线上网页 |
| **3. 克价与口味轨迹复盘** | *“盘点下我这几个月口味怎么变的？T1/T2 最推荐哪几支？”* | 运行确定性统计，结合「轨迹」趋势与个人口味共识输出复盘建议 |
| **4. 喝豆顺便学风土** | *“我喝过哪些埃塞古吉的豆子？乌拉嘎、罕贝拉和安娜索拉有啥区别？”* | 调取图书馆风土笔记、语义关系图谱与权威溯源书单 + 串联你亲口喝过的豆子横向对比 |
| **5. 定期同步咖记咔叽** | *“这是我新导出的咖记咔叽备份，帮我增量同步一下”* | 按 `legacy_id` 仅把 `remainingWeight == 0` 晋升为已空袋、抽取新豆建档，**绝不覆盖**已清洗风土，并回吐最新无损导入包 |
| **6. 晒图与下载双联卡** | 在线打开 GitHub Pages 豆卡弹窗点 **「↓ 下载双联图」** | 直接下载 `2640×1840` 高清正反面黑底 Spread（脱离 `cards/` 离线单文件也自动 Canvas 兜底） |

---

## 🗂️ 项目结构一览（4 层解耦设计）

```text
coffee-journal/
├── data/                              # 【① 单一事实源】6 张核心 JSON 表 + 口味共识 + 权威溯源书单
│   ├── beans.json                     #   豆子主库（单品 / 拼配 + status 生命周期）
│   ├── origins.json                   #   4 级产地知识树（国家 → 产区 → 次产区 → 村）
│   ├── producers.json                 #   处理站 / 庄园 / 合作社词典
│   ├── varieties.json                 #   豆种词典（别名归并 + 血统风味）
│   ├── processes.json                 #   处理与发酵工艺词典
│   ├── roasters.json                  #   烘焙商词典（别名归并 + 公开背景 + 风格印象）
│   ├── taste_profile.json             #   活的个人口味共识与阶段演进章节
│   └── references.json                #   13 份国际权威精品咖啡溯源与学习书单
│
├── knowledge/                         # 【② 自动派生层】60 份双向反链 Obsidian 手账（含 taste-profile.md & references.md）
├── cards/                             # 【② 自动派生层】全部 17 支豆子的 51 张高清 PNG（front/back/spread）
├── archive/index.html                 # 【② 自动派生层】单文件响应式三栏网页（豆卡馆 / 轨迹 / 图书馆含关系图谱，约 290 KB）
├── exports/                           # 【② 自动派生层】无损清洗后的「咖记咔叽」回流导入 JSON
├── index.html & .nojekyll             #   GitHub Pages 根入口与静态直出声明
│
├── docs/                              # 【③ 工程决策档案】设计蓝图、PRD、迁移审计、视觉规范与 M5 蓝图
│   ├── 01-schema-blueprint.md
│   ├── 02-prd-and-spec.md
│   ├── 03-m1-migration-audit.md
│   ├── 04-card-style-research-and-spec.md
│   ├── 05-m3-m4-delivery-summary.md
│   ├── 06-m5-living-growth-prd.md
│   └── assets/
│
└── .agents/skills/coffee-bean-card/   # 【④ 自动化引擎层】完整 Agent Skill（Obsidian 默认隐藏）
    ├── SKILL.md                       #   端到端工作流与四维生长协议
    ├── references/                    #   运行时精简规范（schema / design-tokens / knowledge-guide）
    ├── assets/                        #   双面/双联/网页模板 + 11 枚自生长 Risograph 剪纸 SVG 图形库
    └── scripts/                       #   6 个确定性 Python CLI（建库校验 / 出图 / 编网页 / 增量同步 / 回流导出）
```

> **维护铁律**：`data/*.json` 是唯一事实源；`knowledge/`、`cards/`、`archive/index.html` 全部由脚本确定性自动生成，**永不手工改渲染产物**。

---

## 💰 手冲克价分档标准

| 档位 | 名称 | 克价区间（`¥/g`） | 百克价参考 | 单杯成本（按 `15g` 粉） |
| :---: | :--- | :--- | :--- | :--- |
| **T1** | 口粮性价比档 | `≤ ¥0.20` | ≤ ¥20 / 100g | ≤ ¥3.00 |
| **T2** | 进阶日常档 | `¥0.21 – ¥0.45` | ¥21 – ¥45 / 100g | ¥3.15 – ¥6.75 |
| **T3** | 精品微批档 | `¥0.46 – ¥0.80` | ¥46 – ¥80 / 100g | ¥6.90 – ¥12.00 |
| **T4** | 高阶赏味档 | `> ¥0.80` | > ¥80 / 100g | > ¥12.00 |

---

## 🛠️ 本地 Vault 与脚本速查

```bash
# 拉取到本地直接用 Obsidian 打开作为咖啡风土 Vault
git clone https://github.com/ruihan1/coffee-journal.git

# 校验数据契约 & 同步 Markdown 知识与口味共识手账
python3 .agents/skills/coffee-bean-card/scripts/db_ops.py validate
python3 .agents/skills/coffee-bean-card/scripts/db_ops.py sync-md

# 标记某支豆子喝完并补录碎碎念
python3 .agents/skills/coffee-bean-card/scripts/db_ops.py update-bean 202612-001 \
  --status finished --repurchase 会回购 --personal-note "凉了红糖苹果香很稳"

# 查看 T1–T4 克价与烘焙商统计
python3 .agents/skills/coffee-bean-card/scripts/db_ops.py stats

# 渲染单支或全部豆子的三图一组（front / back / spread）
python3 .agents/skills/coffee-bean-card/scripts/render_card.py 202609-007
python3 .agents/skills/coffee-bean-card/scripts/render_card.py --all

# 重新编译单文件响应式三栏网页 archive/index.html（推送后自动同步至 GitHub Pages）
python3 .agents/skills/coffee-bean-card/scripts/build_archive.py

# 咖记咔叽无损增量同步（先预演，确认后加 --apply 与 --export-out 回吐导入包）
python3 .agents/skills/coffee-bean-card/scripts/sync_cajicaji.py <backup.json>
python3 .agents/skills/coffee-bean-card/scripts/export_cajicaji.py
```

---

<div align="center">
<sub>Crafted with pour-over curiosity · Living Growth, Spec-First &amp; Deterministic Rendering</sub>
</div>
