---
name: coffee-bean-card
description: 记录手冲咖啡豆、规范化清洗商详与豆袋信息、沉淀产地/处理站/豆种/处理法/烘焙商知识库、生成 3:4 暖白底 Risograph 剪纸双面小票豆卡（正面+反面+黑底双联三图一组）、编译自适应 PC/手机的单文件「豆卡馆 + 图书馆」Archive HTML，并支持按克价档位（T1–T4）复盘与导出咖记咔叽回流备份。当用户要记录新咖啡豆、补录碎碎念/回购标签、生成豆卡、查阅或归纳咖啡产区/处理站/烘焙商知识、或刷新咖啡归档网页时触发。
---

# 手冲咖啡豆卡与风土知识库（Coffee Bean Card Skill）

本 Skill 围绕 **「结构化单一事实源 + 确定性脚本渲染 + 渐进式咖啡知识沉淀」** 运作，把“买豆 → 建档 → 出卡 → 学风土 → 刷网页 → 克价复盘”串成零手工排版的完整闭环。

## 一、定位数据工作区（Vault Root）

数据与 Skill 源码严格解耦：
- 默认数据目录：优先当前工作目录（若存在 `data/beans.json`），否则为 `/home/antigravity/ruihan1/coffee-journal`（用户挂载的个人 GitHub Vault）。
- 绝对路径参考：
  - 脚本目录：`<skill_dir>/scripts/`
  - 规范手册：`<skill_dir>/references/`（`schema.md`、`design-tokens.md`、`knowledge-guide.md`）
  - 静态模板与剪纸图库：`<skill_dir>/assets/templates/`、`<skill_dir>/assets/motifs/`

> **核心工程红线**：
> 1. **严禁编造缺失参数**：商详或用户未提供的海拔、采收季、处理站、村名一律留 `null`。
> 2. **严禁手画豆卡**：永远使用 `scripts/render_card.py` 进行像素级确定性出图；永远使用 `scripts/build_archive.py` 编译单文件网页。
> 3. **先读规范再改库**：首次写库前务必查阅 `references/schema.md` 与 `references/knowledge-guide.md`。

---

## 二、核心工作流

### 工作流 A：录入新豆子（商详文案 / 豆袋照片 / 口述）
1. **三刀切分与提取**（遵循 `references/schema.md` 与 `references/knowledge-guide.md`）：
   - **去噪**：过滤电商营销堆砌词与“非实物水果”免责声明；
   - **分离风味与口感**：风味物象进 `flavor_notes`，酸甜醇厚质感进 `mouthfeel_notes`；
   - **单豆参数 vs 实体知识**：批次/采收/克重/价格/烘焙度/故事留单豆；可复用的产区、处理站、豆种、处理法、烘焙商沉淀进 5 张实体表。
2. **实体查重与三级知识核实**：
   - 先检索 `data/roasters.json`、`origins.json`、`producers.json`、`varieties.json`、`processes.json` 的 `canonical_name` 与 `aliases` 复用已有 ID；
   - 出现新实体时按 Level 1（用户一手原文）→ Level 2（行业公认常识）→ Level 3（必要时联网核实权威资料，冷门宁缺毋滥）新增知识词条。
3. **写库校验与同步**：
   - 将豆子 JSON 写入临时文件并调用 `python3 <skill_dir>/scripts/db_ops.py add-bean <tmp.json>`（自动计算 `price_per_g`、`price_per_100g`、`cost_per_cup_15g`、`price_tier` T1–T4、`search_key`，强制 Schema 校验并同步生成 `knowledge/**/*.md`）。
   - 执行 `python3 <skill_dir>/scripts/db_ops.py validate` 确认零错误。
4. **渲染 3 图一组豆卡 + 刷新 Archive 网页**：
   - 出图：`python3 <skill_dir>/scripts/render_card.py <BEAN_ID>`（产出 `*_front.png`、`*_back.png`、`*_spread.png` 至 `<vault>/cards/`）。
   - 刷网页：`python3 <skill_dir>/scripts/build_archive.py`（编译单文件响应式 `<vault>/archive/index.html`）。
5. **（可选）扩充剪纸图形库**：若新豆第一风味极具特色且 `assets/motifs/` 尚无对应图形，遵循 `references/design-tokens.md`（无黑描边、手工剪纸不规则外形、内置 `id="riso"` 微噪点滤镜、`{{PRIMARY}}`/`{{SECONDARY}}`/`{{LEAF}}` 色彩占位）新增一枚 SVG 并在 `render_card.py` 注册。

### 工作流 B：事后补录碎碎念 / 评分 / 回购意愿 / 商详参数
- 快速补评/短评：
  ```bash
  python3 <skill_dir>/scripts/db_ops.py update-bean <BEAN_ID> \
    --rating 4.5 --repurchase 会回购 --personal-note "凉下来桃子甜感很突出"
  ```
- 若补录产地/处理站/风味等深层字段，直接更新 `data/*.json` 后跑：
  ```bash
  python3 <skill_dir>/scripts/db_ops.py validate
  python3 <skill_dir>/scripts/db_ops.py sync-md
  python3 <skill_dir>/scripts/render_card.py <BEAN_ID>
  python3 <skill_dir>/scripts/build_archive.py
  ```

### 工作流 C：克价档位最爱、烘焙商画像与风土复盘
- 运行确定性统计脚本获取精准聚合数据（严禁凭空口算）：
  ```bash
  python3 <skill_dir>/scripts/db_ops.py stats
  ```
- 结合 `knowledge/` 下的双向反链笔记，回答诸如“T1/T2 档最推荐哪几支”“我喝过哪些古吉/Testi 豆子”“同一生豆不同烘焙商的对比”等问题。

### 工作流 D：导出咖记咔叽（Cajicaji）回流导入备份
- 保留原小程序所有冲煮记录与方案外键不变，仅回填清洗修正后的豆子档案：
  ```bash
  python3 <skill_dir>/scripts/export_cajicaji.py
  ```

### 工作流 E：批量重绘与 Git Vault 同步
- 模板或数据大改后一键重绘全部豆卡并刷新网页：
  ```bash
  python3 <skill_dir>/scripts/render_card.py --all
  python3 <skill_dir>/scripts/build_archive.py
  ```
- 若处于已连接的 Git 仓库中且用户需要同步，提交变更并推送至 `origin main`。
