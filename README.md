# Coffee Journal — 手冲咖啡豆卡与风土知识 Vault

个人手冲咖啡豆档案库、3:4 复古票据风豆卡收藏馆，以及可直接作为 **Obsidian Vault** 打开的风土/处理站/品种/烘焙商知识库。

## 目录结构

```text
coffee-journal/
├── data/                         # 结构化单一事实源（beans / roasters / origins / producers / varieties / processes）
├── knowledge/                    # 自动同步的 Markdown 知识手账（可直接用 Obsidian 打开作为 Vault）
│   ├── origins/                  # 产地风土（国家 → 产区 → 次产区/区域 → 村）
│   ├── producers/                # 处理站 / 庄园 / 合作社
│   ├── varieties/                # 咖啡品种
│   ├── processes/                # 处理方式
│   └── roasters/                 # 烘焙商画像与记录
├── cards/                        # 3:4 复古票据风高清豆卡 PNG（1200×1600px，适配小红书与未来打印）
├── archive/                      # 单文件响应式网页（index.html：豆卡馆 + 图书馆，PC/手机点开即看）
└── .agents/skills/coffee-bean-card/  # Skill 源码（SKILL.md / references / assets / scripts，Obsidian 默认隐藏且 Antigravity 自动发现）
```

## 当前进度
- [x] **M1**：数据底座与 17 支历史手冲豆子清洗迁移，初始化 55 份风土与实体知识手账
- [ ] **M2**：3:4 复古票据风豆卡视觉定型与渲染引擎
- [ ] **M3**：单文件响应式 Archive 归档页（「豆卡馆」+「图书馆」）
- [ ] **M4**：Skill 封装安装与全量出图验收
