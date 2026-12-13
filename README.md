<div align="center">

# ☕ Coffee Journal

**个人手冲咖啡豆卡档案馆 · 3:4 Risograph 剪纸双面小票 · 风土知识 Obsidian Vault**

[![Live Site](https://img.shields.io/badge/Live%20Archive-豆卡馆%20%26%20图书馆-191613?style=flat-square)](https://ruihan1.github.io/coffee-journal/)
[![Beans](https://img.shields.io/badge/Beans-17%20支-E59C38?style=flat-square)](./data/beans.json)
[![Knowledge](https://img.shields.io/badge/Knowledge-58%20条风土笔记-558E74?style=flat-square)](./knowledge)
[![Cards](https://img.shields.io/badge/Cards-51%20张%203:4%20豆卡-DC4C35?style=flat-square)](./cards)
[![Skill](https://img.shields.io/badge/Agent%20Skill-coffee--bean--card-547F9F?style=flat-square)](./.agents/skills/coffee-bean-card/SKILL.md)

*把每一袋喝过的手冲咖啡，沉淀成一张有呼吸感的双面小票豆卡、一份可跨豆串联的风土图书馆，和一个手机随时翻阅的极简归档博客。*

👉 **在线浏览（PC & 手机自适应）**：[**https://ruihan1.github.io/coffee-journal/**](https://ruihan1.github.io/coffee-journal/)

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

## 💡 为什么做它？

传统记豆小程序像“流水账本”：字段死板、各家烘焙商信息详略差异极大、喝完一袋就沉底，既不好晒图，也学不到产地与处理站知识。**Coffee Journal** 是一个 **「AI 助理 + 个人手冲咖啡博物馆」**：

```text
丢一段商详 / 豆袋照 / 几句碎碎念给 AI
      │
      ▼
[ data/ 豆子与知识库 ]  ←── 唯一事实源（Schema 严格校验）
      │
      ├──► cards/        （小红书左滑 / 相册收藏 / 未来双面打印的 3 图一组豆卡）
      ├──► archive/      （PC & 手机随时逛的「豆卡馆 + 图书馆」单文件网页）
      ├──► knowledge/    （直接用 Obsidian 打开慢慢复习的 58 份风土手账）
      └──► exports/      （无损回流导回「咖记咔叽」小程序的修正备份）
```

---

## 💬 日常怎么用？（5 个真实对话场景）

配合已安装的 `coffee-bean-card` Skill，日常完全不需要手改 JSON 或敲命令，直接用大白话跟 AI 对话即可：

| 场景 | 直接这样说 | 系统自动帮你完成 |
| :--- | :--- | :--- |
| **1. 录一支新豆** | *“帮我记一支新豆，淘宝 38 块买了 100g，商详文案是：……”* | 清洗去噪 → 入库算克价与 T1–T4 档位 → 补新产区/处理站知识卡 → 出 3 张豆卡 → 刷新网页并推送 |
| **2. 补碎碎念/回购** | *“给《苹果派》补一句碎碎念：凉了红糖栗子香很足，标成会回购”* | 更新短评与复购标签 → 重绘反面小票 → 同步刷新线上网页 |
| **3. 克价与烘焙商复盘** | *“盘点下 T1 和 T2 档位里我最推荐回购的豆子与烘焙商”* | 运行确定性统计，输出各克价档位清单与烘焙商画像 |
| **4. 喝豆顺便学风土** | *“我喝过哪些埃塞古吉的豆子？乌拉嘎、罕贝拉和安娜索拉有啥区别？”* | 调取图书馆风土笔记 + 串联你亲口喝过的豆子横向对比 |
| **5. 晒图与回流小程序** | *“导出一版最新的咖记咔叽备份”* | 从 `cards/` 取图发小红书，从 `exports/` 取无损修正备份导回小程序 |

---

## 🗂️ 项目结构一览（4 层解耦设计）

```text
coffee-journal/
├── data/                              # 【① 单一事实源】6 张结构化 JSON 表（唯一真源）
│   ├── beans.json                     #   豆子主库（支持单品 & blend_components 拼配）
│   ├── origins.json                   #   4 级产地知识树（国家 → 产区 → 次产区 → 村）
│   ├── producers.json                 #   处理站 / 庄园 / 合作社词典
│   ├── varieties.json                 #   豆种词典（别名归并 + 血统风味）
│   ├── processes.json                 #   处理与发酵工艺词典
│   └── roasters.json                  #   烘焙商词典（别名归并 + 风格印象）
│
├── knowledge/                         # 【② 自动派生层】58 份双向反链 Obsidian Markdown 手账
├── cards/                             # 【② 自动派生层】全部 17 支豆子的 51 张高清 PNG（front/back/spread）
├── archive/index.html                 # 【② 自动派生层】单文件响应式网页（豆卡馆 + 图书馆，约 133 KB）
├── exports/                           # 【② 自动派生层】无损清洗后的「咖记咔叽」回流导入 JSON
├── index.html & .nojekyll             #   GitHub Pages 根入口与静态直出声明
│
├── docs/                              # 【③ 工程决策档案】设计蓝图、PRD、迁移记录、视觉调研与参考图
│   ├── 01-schema-blueprint.md
│   ├── 02-prd-and-spec.md
│   ├── 03-m1-migration-audit.md
│   ├── 04-card-style-research-and-spec.md
│   ├── 05-m3-m4-delivery-summary.md
│   └── assets/
│
└── .agents/skills/coffee-bean-card/   # 【④ 自动化引擎层】完整 Agent Skill（Obsidian 默认隐藏）
    ├── SKILL.md                       #   端到端工作流指令
    ├── references/                    #   运行时精简规范（schema / design-tokens / knowledge-guide）
    ├── assets/                        #   双面/双联/网页模板 + 7 枚 Risograph 剪纸 SVG 图形库
    └── scripts/                       #   5 个确定性 Python CLI（建库校验 / 出图 / 编网页 / 回流导出）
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

# 校验数据契约 & 同步 Markdown 知识手账
python3 .agents/skills/coffee-bean-card/scripts/db_ops.py validate
python3 .agents/skills/coffee-bean-card/scripts/db_ops.py sync-md

# 查看 T1–T4 克价与烘焙商统计
python3 .agents/skills/coffee-bean-card/scripts/db_ops.py stats

# 渲染单支或全部豆子的三图一组（front / back / spread）
python3 .agents/skills/coffee-bean-card/scripts/render_card.py 202609-007
python3 .agents/skills/coffee-bean-card/scripts/render_card.py --all

# 重新编译单文件响应式网页 archive/index.html（推送后自动同步至 GitHub Pages）
python3 .agents/skills/coffee-bean-card/scripts/build_archive.py

# 导出无损清洗后的「咖记咔叽」回流导入 JSON
python3 .agents/skills/coffee-bean-card/scripts/export_cajicaji.py
```

---

<div align="center">
<sub>Crafted with pour-over curiosity · Spec-First &amp; Deterministic Rendering</sub>
</div>
