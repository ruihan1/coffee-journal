# Coffee Journal — 手冲咖啡豆卡与风土知识 Vault

个人手冲咖啡豆档案库、3:4 暖白底 Risograph 剪纸双面小票豆卡收藏馆、自适应 PC/手机的单文件极简博客归档页（**豆卡馆 + 图书馆**），以及可直接作为 **Obsidian Vault** 打开的 58 份风土/处理站/品种/烘焙商知识手账。

## 目录结构

```text
coffee-journal/
├── data/                             # 结构化单一事实源（6 张 JSON 表：17 支豆子 + 58 实体知识）
├── knowledge/                        # 自动同步的 Markdown 知识手账（可直接用 Obsidian 打开）
│   ├── origins/                      # 19 级产地风土树（国家 → 产区 → 次产区）
│   ├── producers/                    # 10 座处理站 / 庄园 / 合作社
│   ├── varieties/                    # 11 个咖啡品种档案
│   ├── processes/                    # 5 种处理与发酵工艺科普
│   └── roasters/                     # 13 家烘焙商画像与均价记录
├── cards/                            # 全部 17 支豆子的三图一组高清豆卡（共 51 张 PNG：front / back / spread）
├── archive/
│   └── index.html                    # 单文件自包含响应式网页（豆卡馆 + 图书馆，PC/手机离线直接打开）
├── exports/
│   └── 咖记咔叽-清洗修正导入版-2026-12-12.json  # 可直接导回「咖记咔叽」小程序的无损修正备份
├── docs/                             # 完整项目设计、调研、PRD 与里程碑交付文档
│   ├── 01-schema-blueprint.md
│   ├── 02-prd-and-spec.md
│   ├── 03-m1-migration-audit.md
│   ├── 04-card-style-research-and-spec.md
│   ├── 05-m3-m4-delivery-summary.md
│   └── assets/                       # 5 张视觉风格参考原图
└── .agents/skills/coffee-bean-card/  # 完整 Skill 源码（SKILL.md / references / assets / scripts）
```

## 里程碑交付状态
- [x] **M1**：数据底座与 17 支历史手冲豆子清洗迁移，沉淀 58 份风土与实体知识手账
- [x] **M2**：v3.0 暖白通底 × Risograph 剪纸图形 × 双色轻撞双面小票豆卡定稿（`front` / `back` / 黑底 `spread` 三图一组）
- [x] **M3**：单文件响应式极简博客 Archive 网页（**豆卡馆 + 图书馆**，双向联动，PC/手机双端验收通过）
- [x] **M4**：批量渲染全部 17 支历史豆子 51 张高清豆卡 + 安装 `coffee-bean-card` Skill + 生成咖记咔叽无损回流导入版 JSON
