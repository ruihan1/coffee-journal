# M3 & M4 交付总览：Archive 网页、全量 51 张豆卡、Skill 安装与咖记咔叽回流备份

> **阶段说明**：本文档记录 M3 & M4 里程碑的首发交付基线；后续「豆卡馆（在喝豆架）/ 轨迹 / 图书馆」三栏架构、11 枚自生长图标与咖记咔叽增量同步升级详见 [06-m5-living-growth-prd.md](./06-m5-living-growth-prd.md)。

## 一、M3：单文件响应式归档页（`archive/index.html`）
- **生成脚本**：`.agents/skills/coffee-bean-card/scripts/build_archive.py`
- **模板源码**：`.agents/skills/coffee-bean-card/assets/templates/archive-blog.html`
- **核心特性**：
  - 单文件自包含（M3 首发版约 133 KB，M5 升级三栏后约 206 KB），零外部网络请求，手机（iOS 文件 / Safari / 微信 / Android）与电脑浏览器离线双击即可浏览；同时已通过 GitHub Pages 公开部署至 [https://ruihan1.github.io/coffee-journal/](https://ruihan1.github.io/coffee-journal/)。
  - **豆卡馆（Archive）**：按 v3.0 暖白底 + Risograph 剪纸图形 + 双色风味贴纸实时渲染全部 17 支豆卡；支持关键词检索、克价档位（T1–T4）、烘焙商、处理法、排序及“仅看会回购”筛选；点击卡片弹出双面详情抽屉（支持「正面封面 / 反面小票」切换 + 完整故事/碎碎念 + 点击知识标签直达图书馆）。
  - **图书馆（Library）**：分为「产地风土（国家→产区→次产区树状缩进）」「处理站与庄园」「咖啡品种」「处理方式」「烘焙商图鉴」5 个子视图；每条词条底部自动聚合“喝过的相关豆子”，点击豆子芯片直接跳回豆卡馆并打开对应卡片。
- **双端验证**：已通过无头 Chrome 对 PC（`1440×900`）与手机窄屏（`390×844`）进行实机截图检查，零 JS 报错、零横向溢出。

---

## 二、M4：全量出图 & `coffee-bean-card` Skill 正式安装
- **全量豆卡产出（`cards/`）**：已为全部 **17 支历史豆子**批量生成 v3.0 三图一组高清 PNG（共 **51 张**）：
  - `*_front.png`（`1200×1600px` 3:4 暖白剪纸正面，适配小红书图 1 / 打印正面）
  - `*_back.png`（`1200×1600px` 3:4 暖白中英分行点阵小票反面，适配小红书图 2 / 打印背面）
  - `*_spread.png`（`2640×1840px` 深黑磨砂展台双联预览图）
- **Skill 封装与安装**：
  - 源码位于仓库 `.agents/skills/coffee-bean-card/`（含 `SKILL.md`、3 份 `references/` 规范、4 份 `assets/templates/`、7 枚 `assets/motifs/*.svg`、5 个确定性 Python CLI 脚本），同时已通过 `save_skill` 正式安装至账号自定义技能库，跨对话自动可用。

---

## 三、咖记咔叽（Cajicaji）无损清洗回流导入版
- **导出脚本**：`.agents/skills/coffee-bean-card/scripts/export_cajicaji.py`
- **交付文件**：`exports/咖记咔叽-清洗修正导入版-2026-12-12.json`
- **安全保证**：
  - 100% 保留原备份中的 61 条 `brewingRecords`（且所有 `selectedBeanId` 与 `supplies[].id` 保持原 ID 不变，冲煮关联零丢失）、7 套 `userMethods`、个人偏好与剩余克重；
  - 精准回填清洗规范后的 17 支豆子档案：统一品牌名（`PINCLE` / `BIG SUR` / `IRIS COFFEE`）、规范化产区与庄园处理站、修复串位字段（如马森秋 `74158`、野地温泉去除错误海拔 `74158` 并补全黑咖风味、淡雪白桃补水洗与 Agtron `89.2`、辛鹿花野归正乌拉嘎 Lecho、苹果派补齐 Mutovu × Kanzu 双站成分、米兰西瓜补全 Finca Milán 庄园信息）、清除免责声明噪声并整理故事与碎碎念。
