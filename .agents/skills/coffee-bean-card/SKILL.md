---
name: coffee-bean-card
description: 记录手冲咖啡豆、规范化清洗商详与豆袋信息、沉淀产地/处理站/豆种/处理法/烘焙商知识库与活的个人口味共识档案、按风味自动生长 3:4 暖白底 Risograph 剪纸双面小票豆卡（正面+反面+黑底双联三图一组）、编译自适应 PC/手机的单文件「豆卡馆 + 轨迹 + 图书馆」Archive HTML，并支持豆子饮用状态流转（在喝/养豆/冷冻/已空袋）、按克价档位（T1–T4）复盘与咖记咔叽无损增量同步。当用户要记录新咖啡豆、标记喝完、补录碎碎念/回购标签、生成豆卡、查阅或归纳咖啡产区/处理站/烘焙商知识、复盘口味趋势、同步咖记咔叽备份或刷新咖啡归档网页时触发。
---

# 手冲咖啡豆卡与风土知识库（Coffee Bean Card Skill）

本 Skill 围绕 **「结构化单一事实源 + 确定性脚本渲染 + 四维生长系统（视觉 / 认知 / 时间 / 口味共识）」** 运作，把“买豆 → 历史轻提示 → 建档 → 图标自生长与出卡 → 图书馆解锁 → 轨迹复盘 → 同步回流”串成会随你的豆单一起长大的完整闭环。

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
> 3. **先读规范与口味共识再改库**：写库前务必查阅 `references/schema.md`、`references/knowledge-guide.md` 与 `<vault>/data/taste_profile.json`。

---

## 二、核心工作流

### 工作流 A：录入新豆子（商详文案 / 豆袋照片 / 口述）
1. **读口味共识 + 个人历史轻提示（助手生长）**：
   - 先查阅 `<vault>/data/taste_profile.json` 与 `data/beans.json`：若新豆与已喝豆子存在产区/处理站/同豆不同烘度对照机会，或触及用户已确认的谨慎边界（如明显增味/水果共发酵、意式 SOE），在回复中附上一句克制、有依据的轻提示。
2. **三刀切分与提取**（遵循 `references/schema.md` 与 `references/knowledge-guide.md`）：
   - **去噪**：过滤电商营销堆砌词与“非实物水果”免责声明；
   - **分离风味与口感**：风味物象进 `flavor_notes`，酸甜醇厚质感进 `mouthfeel_notes`；
   - **单豆参数 vs 实体知识**：批次/采收/克重/价格/烘焙度/故事/饮用状态（`status` 默认 `drinking` 或 `resting`）留单豆；可复用的产区、处理站、豆种、处理法、烘焙商沉淀进 5 张实体表。
3. **实体查重与三级知识核实（认知生长）**：
   - 先检索 `data/roasters.json`、`origins.json`、`producers.json`、`varieties.json`、`processes.json` 的 `canonical_name` 与 `aliases` 复用已有 ID；
   - 出现新实体（尤其是新烘焙商或处理站）时，按 Level 1（用户一手原文）→ Level 2（行业公认常识）→ Level 3（主动联网参考 `data/references.json` 权威清单交叉核实公开背景，检索不到可靠多源记录的小众网店或冷门处理站诚实留白、宁缺毋滥）新增知识词条；知识笔记与网页会自动记录「首次解锁月份」、跨豆探索深度，并同步更新 `knowledge/references.md` 与图书馆「溯源书单」。
4. **风味图标自生长检查（视觉生长）**：
   - 对照 `scripts/render_card.py` 中的 `MOTIF_THEMES` 与 `assets/motifs/`（现含 11 枚剪纸 SVG）：
   - **若新豆首位主风味落出现有图标库之外且具有明确物象**，严禁敷衍落回默认手冲图——须遵循 `references/design-tokens.md`（`viewBox="0 0 260 260"`、无黑描边、手工剪纸不规则外形、内置 `id="riso"` 微噪点滤镜、`{{PRIMARY}}`/`{{SECONDARY}}`/`{{LEAF}}` 3 色占位）新绘一枚 SVG 存入 `assets/motifs/` 并在 `render_card.py` 注册双色撞色主题与关键词。
5. **写库校验、出卡与刷新三栏网页**：
   - 写入临时 JSON 并调用 `python3 <skill_dir>/scripts/db_ops.py add-bean <tmp.json>`；
   - 执行 `python3 <skill_dir>/scripts/db_ops.py validate` 确认零错误；
   - 出图：`python3 <skill_dir>/scripts/render_card.py <BEAN_ID>`（产出 `*_front.png`、`*_back.png`、`*_spread.png` 至 `<vault>/cards/`）；
   - 刷网页：`python3 <skill_dir>/scripts/build_archive.py`（编译单文件响应式三栏 `<vault>/archive/index.html`：豆卡馆 / 轨迹 / 图书馆含语义关系图谱与溯源书单）。

### 工作流 B：标记喝完 / 补录碎碎念 / 更新口味共识
- 快速更新状态、碎碎念或回购意愿（例如用户说“苹果派喝完了”）：
  ```bash
  python3 <skill_dir>/scripts/db_ops.py update-bean <BEAN_ID> \
    --status finished --finished-date 2026-12-20 \
    --repurchase 会回购 --personal-note "凉下来苹果红糖甜感很稳"
  ```
- 若用户的碎碎念或回购反馈体现出新的明确偏好/避坑边界，主动询问并更新 `data/taste_profile.json`（随后跑 `db_ops.py sync-md` 刷新 `knowledge/taste-profile.md` 并重编 `archive/index.html`）。
- 若补录产地/处理站/风味等影响卡面的字段，同步重跑 `render_card.py <BEAN_ID>` 与 `build_archive.py`。

### 工作流 C：克价档位最爱、口味轨迹与风土复盘
- 运行确定性统计脚本获取精准聚合数据（严禁凭空口算）：
  ```bash
  python3 <skill_dir>/scripts/db_ops.py stats
  ```
- 结合 `knowledge/` 双向反链笔记与 `knowledge/taste-profile.md`，回答“T1/T2 档最推荐哪几支”“我最近口味有什么变化”“同一生豆不同烘焙商对比”等问题。

### 工作流 D：咖记咔叽（Cajicaji）定期无损增量同步与回流导出
- **定期增量同步**（用户每 2–4 周从咖记咔叽导出新备份 JSON 时）：
  ```bash
  # 先预演比对（不改库）
  python3 <skill_dir>/scripts/sync_cajicaji.py <new_backup.json>
  # 确认后应用“余量归零 → finished”状态晋升，并顺手输出最新无损回流包
  python3 <skill_dir>/scripts/sync_cajicaji.py <new_backup.json> \
    --apply --export-out exports/咖记咔叽-清洗修正导入版-YYYY-MM-DD.json
  ```
  - 规则：已入库豆子**只把 `remainingWeight <= 0` 当作已空袋信号**，绝不覆盖 Vault 已清洗的风土/故事/碎碎念，也不展示失真的精确剩余克重；新发现的豆子 ID 按工作流 A 清洗建档、生卡、刷网页。
- **单独回流导出**：
  ```bash
  python3 <skill_dir>/scripts/export_cajicaji.py
  ```

### 工作流 E：批量重绘与 Git Vault 同步
- 模板或数据大改后一键重绘全部豆卡并刷新网页：
  ```bash
  python3 <skill_dir>/scripts/render_card.py --all
  python3 <skill_dir>/scripts/build_archive.py
  ```
- 若处于已连接的 Git 仓库中且用户需要同步，提交变更并推送至对应分支 / `origin main`。
