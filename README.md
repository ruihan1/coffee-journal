<div align="center">

# ☕ Coffee Journal

**个人手冲咖啡豆卡档案馆 · 3:4 Risograph 剪纸双面小票 · 风土知识 Obsidian Vault**

[![Beans](https://img.shields.io/badge/Beans-17%20支-191613?style=flat-square)](./data/beans.json)
[![Knowledge](https://img.shields.io/badge/Knowledge-58%20条风土笔记-558E74?style=flat-square)](./knowledge)
[![Cards](https://img.shields.io/badge/Cards-51%20张%203:4%20豆卡-E59C38?style=flat-square)](./cards)
[![Archive](https://img.shields.io/badge/Web%20Archive-PC%20%26%20Mobile-DC4C35?style=flat-square)](./archive/index.html)
[![Skill](https://img.shields.io/badge/Agent%20Skill-coffee--bean--card-547F9F?style=flat-square)](./.agents/skills/coffee-bean-card/SKILL.md)

*把每一袋喝过的手冲咖啡，沉淀成一张有呼吸感的双面小票豆卡、一份可跨豆串联的风土图书馆，和一个手机随时翻阅的极简归档博客。*

</div>

---

## ✨ 豆卡成品预览（v3.0 · 暖白通底 × Risograph 剪纸 × 中英分行小票）

每支豆子由确定性渲染引擎一键产出 **三图一组**：`1200×1600px` 3:4 正面封面（小红书图 1 / 打印正面）、`1200×1600px` 3:4 反面点阵小票（小红书图 2 / 打印背面）、以及 `2640×1840px` 深黑磨砂展台双联图。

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

## 🧩 核心特性

- **双面低密度小票美学**：正面暖白棉纸 + 醒目衬线烘焙商大主标 + 可扩展 Risograph 剪纸 SVG 图形库 + 14 芒星烘焙/档位小章 + 双色倾斜风味贴纸；反面等宽字体中英分行 Dot Leader 点阵参数清单 + 居中条形码，实体打印省墨、小红书左滑惊艳。
- **信息详略弹性兼容**：4 个核心字段即可建档出卡，缺省项自动优雅跳过绝不留白行；同时原生支持**单品**与**单国/多产国手冲拼配**。
- **可生长的风土知识图谱**：按 **产地树（国家→产区→次产区→村）/ 处理站与庄园 / 咖啡品种 / 处理方式 / 烘焙商** 5 大实体解耦沉淀，自动双向反链你喝过的每一支豆子。
- **单文件响应式网页（豆卡馆 + 图书馆）**：[`archive/index.html`](./archive/index.html) 零依赖离线自包含（约 133 KB），手机与电脑直接打开，支持克价分档（T1–T4）筛选、正反翻卡与豆卡↔图书馆双向跳转。
- **克价档位复盘 & 咖记咔叽回流**：自动派生克价（`¥/g`）、百克价与 `15g` 单杯豆本钱；支持无损回流导出至「咖记咔叽」小程序。

---

## 🗂️ 项目结构一览（4 层解耦设计）

```text
coffee-journal/
├── data/                              # 【① 单一事实源】6 张结构化 JSON 表（所有脚本与网页的唯一真源）
│   ├── beans.json                     #   豆子主库（支持单品 & blend_components 拼配）
│   ├── origins.json                   #   4 级产地知识树（parent_id 自引用）
│   ├── producers.json                 #   处理站 / 庄园 / 合作社词典
│   ├── varieties.json                 #   豆种词典（别名归并 + 血统风味）
│   ├── processes.json                 #   处理与发酵工艺词典
│   └── roasters.json                  #   烘焙商词典（别名归并 + 风格印象）
│
├── knowledge/                         # 【① 人类阅读层 / Obsidian Vault】由脚本自动同步的 58 份 Markdown 笔记
│   ├── origins/  producers/  varieties/  processes/  roasters/
│
├── cards/                             # 【② 成品输出层】全部豆子的 3 图一组高清 PNG（front / back / spread）
├── archive/                           # 【② 网页展示层】单文件响应式极简博客（index.html：豆卡馆 + 图书馆）
├── exports/                           # 【② 外部回流层】无损清洗后的「咖记咔叽」可导入备份 JSON
├── index.html                         #   GitHub Pages 根入口（自动跳转至 ./archive/）
│
├── docs/                              # 【③ 工程决策档案】Schema 蓝图、PRD、迁移审计、风格调研与参考图
│   ├── 01-schema-blueprint.md
│   ├── 02-prd-and-spec.md
│   ├── 03-m1-migration-audit.md
│   ├── 04-card-style-research-and-spec.md
│   ├── 05-m3-m4-delivery-summary.md
│   └── assets/                        #   5 张原始风格参考图
│
└── .agents/skills/coffee-bean-card/   # 【④ 自动化引擎层】完整 Agent Skill（Obsidian 默认隐藏）
    ├── SKILL.md                       #   LLM 端到端工作流指令
    ├── references/                    #   运行时精简规范（schema / design-tokens / knowledge-guide）
    ├── assets/                        #   HTML 渲染模板 + 7 枚 Risograph 剪纸 SVG 图形库
    └── scripts/                       #   5 个确定性 Python CLI（建库校验 / 出图 / 编网页 / 迁移 / 回流）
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

## 🛠️ 本地使用与常用命令

### 1. 作为 Obsidian Vault 本地管理
```bash
git clone https://github.com/ruihan1/coffee-journal.git
```
直接用 Obsidian 打开克隆下来的 `coffee-journal` 文件夹，即可浏览 `knowledge/` 下的 58 份风土笔记（`.agents/` 隐藏目录不会被 Obsidian 显示；如也不想看到 `docs/`，可在 Obsidian 设置中将其加入“排除文件”）。

### 2. 确定性脚本速查
```bash
# 校验全部 JSON 数据契约 & 同步更新 Markdown 知识手账
python3 .agents/skills/coffee-bean-card/scripts/db_ops.py validate
python3 .agents/skills/coffee-bean-card/scripts/db_ops.py sync-md

# 查看按 T1–T4 克价档位与烘焙商聚合的统计数据
python3 .agents/skills/coffee-bean-card/scripts/db_ops.py stats

# 渲染单支或全部豆子的三图一组（front / back / spread）
python3 .agents/skills/coffee-bean-card/scripts/render_card.py 202609-007
python3 .agents/skills/coffee-bean-card/scripts/render_card.py --all

# 重新编译单文件响应式归档网页 archive/index.html
python3 .agents/skills/coffee-bean-card/scripts/build_archive.py

# 导出无损清洗后的「咖记咔叽」回流导入 JSON
python3 .agents/skills/coffee-bean-card/scripts/export_cajicaji.py
```

---

## 🌐 发布至 GitHub Pages（手机随时访问）

本仓库已内置根目录跳转页 [`index.html`](./index.html)，开启 GitHub Pages 后即可通过 `https://ruihan1.github.io/coffee-journal/` 直接访问「豆卡馆 + 图书馆」：

1. 若为 GitHub 免费账号，先在仓库 `Settings → General → Danger Zone → Change visibility` 切换为 **Public**（GitHub Pro 账号私有库也可直接开启）；
2. 前往 `Settings → Pages → Build and deployment`：
   - **Source** 选择 `Deploy from a branch`
   - **Branch** 选择 `main`，目录选择 `/ (root)`，点击 **Save**；
3. 等待约 30–60 秒，即可在手机或电脑浏览器直接打开你的个人咖啡档案馆。

---

<div align="center">
<sub>Crafted with pour-over curiosity · Spec-First &amp; Deterministic Rendering</sub>
</div>
