# 双面手冲咖啡豆卡视觉规范（Design Tokens v3.0 · 定稿）

本规范融合了 `RATIO` 正反面小票、`RIFF & ROAST` 纸感菜单、`Mother` 白底大剪纸图形 + 星芒印章与 `A Sweet Pause` 手工版画质感，统一指导豆卡 PNG 渲染与 Archive 网页。

---

## 一、核心视觉基调：暖白通底 × Risograph 剪纸图形 × 双色轻撞

1. **正反面统一暖白棉纸底（`#FAF7F0`）**：
   - 彻底去除整张满铺彩色底色，留出大面积干净纸面呼吸感；
   - 实体打印极度省墨，手机/小红书浏览清爽耐看、不过度甜腻。
2. **正面视觉锚点（`1200 × 1600 px`，3:4）**：
   - **左上圆打孔 + 右上极简编号**；
   - **醒目主图形（`assets/motifs/*.svg`）**：一枚无黑描边、带 Risograph 孔版微噪点肌理的手工剪纸风味图形（桃杏/苹果/柑橘/西瓜/浆果/花朵/手冲咖啡豆），悬浮于正面右上呼吸区；
   - **互补色 12 芒星小印章 + 微波点装饰**：类似 `Mother` 标签上的俏皮星芒章（内嵌烘焙度如 `浅烘` / `极浅` / `中深`），与主图形形成**双色轻撞**；
   - **优雅全衬线标题与风土**：正面中英文统一为雕塑感衬线体（`Bitstream Charter` + 思源宋体），烘焙商超大主标（`92–134px`）领衔、豆名副标（`48–56px`）紧随其下；彩色主色调极细分割线分隔国家/产区/庄园/豆种/处理法；
   - **底部 `TASTE PROFILE` 贴纸框**：倾斜贴纸遵循该豆的**双色轻撞色板**（主色浅晕 + 互补撞色 + 暖纸灰白），无风味词时显示 `#待解锁` / `#迷`。
3. **反面暖白小票（`1200 × 1600 px`，3:4）**：
   - 右上对称打孔 + 顶部可选轻盈斜体 `(Origin Story)` / `(Tasting Memo)` + **经典等宽中英分行 Dot Leader 清单**（英文大字号主键在上、中文小字号注脚紧贴正下方）+ 底部居中条形码。
4. **三图一组输出**：
   - `*_front.png`（1200×1600）、`*_back.png`（1200×1600）、`*_spread.png`（2640×1840 深炭黑磨砂展台双联预览）。

---

## 二、图形库（`assets/motifs/`）与双色轻撞色板

图形全部以可动态着色的纯矢量 SVG 维护在 `assets/motifs/`，通过 `{{PRIMARY}}`、`{{SECONDARY}}`、`{{LEAF}}` 注入色彩，并统一叠加 Risograph 孔版微颗粒滤镜：

| 主题 ID | 剪纸图形 | 主色（大图形/分割线） | 互补撞色（星芒章/波点/副贴纸） | 触发风味关键词 |
| :--- | :--- | :---: | :---: | :--- |
| `apricot-sun` | `peach_apricot.svg` | `#E79F3C`（暖杏金黄） | `#C69ED8`（柔和丁香紫） | 杏桃、桃子、水蜜桃、白桃、蜜桃、蜂蜜、黄糖 |
| `apple-vermilion` | `apple.svg` | `#DF4D36`（复古朱红） | `#98C4AE`（鼠尾草薄荷） | 苹果、富士苹果、栗子、红糖、红豆沙、焦糖 |
| `citrus-lemon` | `citrus_lemon.svg` | `#DFC13C`（柠檬姜黄） | `#C59FD9`（淡紫星芒） | 柠檬、佛手柑、甜橙、柑橘、沙糖橘、红西柚、青柠 |
| `melon-pop` | `melon_slice.svg` | `#E3564B`（西瓜珊瑚红） | `#7BB696`（瓜皮青绿） | 西瓜、哈密瓜、石榴 |
| `berry-rose` | `berry_cluster.svg` | `#C94B69`（覆盆子玫红） | `#EAB866`（奶油杏黄） | 玫瑰、草莓、覆盆子、蔓越莓、红莓、红酒、黑话梅、黑色水果、葡萄 |
| `floral-botanical` | `blossom.svg` | `#558E74`（森林鼠尾草） | `#E7A384`（暖陶杏粉） | 茉莉、玉兰、白花、花香、细腻花朵、青苹果、橙花 |
| `tropical-gold` | `tropical_pineapple.svg` | `#E4A72D`（热带凤梨金） | `#E07898`（火龙果粉） | 菠萝、凤梨、芒果、百香果、荔枝、番石榴、木瓜、热带水果 |
| `tea-botanical` | `tea_leaf.svg` | `#4E8264`（焙茶青绿） | `#E7B86A`（蜂蜜茶金） | 乌龙、绿茶、红茶、白茶、伯爵茶、花茶、茶感、茶韵 |
| `cocoa-roast` | `cocoa_nut.svg` | `#8B573C`（烘焙可可棕） | `#D9A76A`（烘烤榛果金） | 可可、黑巧、巧克力、坚果、榛果、杏仁、焦糖、奶油、太妃糖 |
| `cherry-cellar` | `cherry_wine.svg` | `#9C334E`（酒渍樱桃红） | `#E6B86C`（橡木桶琥珀） | 樱桃、车厘子、李子、黑布林、朗姆、威士忌、酒香、葡萄酒、白兰地 |
| `coffee-mystery` | `coffee_drip.svg` | `#547F9F`（复古钢蓝） | `#E39C68`（赤陶橘） | 拼配默认 / 无风味词（`#待解锁` / `#迷`）兜底 |

> **图标自生长协议（Icon Self-Growth Protocol）**：当录入新豆子的首位主风味落出现有 11 枚 SVG 之外且具备清晰物象（例如薄荷、无花果、百里香、桂花、芭乐等），按以下规范当场扩充图形库：
> 1. 画布统一 `viewBox="0 0 260 260"`，保留 `<filter id="riso">` 纸质微噪点滤镜；
> 2. 采用手工剪纸不规则色块，**无黑色外描边**，细节用暖白 `#FAF7F0` 镂空高光表现；
> 3. 色彩严格复用 `{{PRIMARY}}` / `{{SECONDARY}}` / `{{LEAF}}` 三个插槽；
> 4. 在 `scripts/render_card.py` 的 `MOTIF_THEMES` 注册双色撞色色板与触发关键词，`build_archive.py` 将自动打包并点亮「轨迹」页风味邮票收藏。

---

## 三、字体选型与中英混排原则（Typography System）

- **正面 · 优雅中英衬线体**：`"Bitstream Charter", "Liberation Serif", "Noto Serif CJK SC", "Songti SC", Georgia, serif`
  - 烘焙商超大主标 `92–134px`（醒目第一眼），豆名副标 `48–56px`，风土与贴纸统一端正衬线，英文批次/微标可用轻盈斜体。
- **反面 · 小票等宽体 + 叙事衬线体**：
  - Dot Leader 主键与数值：`"Noto Sans Mono CJK SC", "Courier 10 Pitch", "Menlo", "DejaVu Sans Mono", monospace`（英文 `20px` Bold 在上，中文 `12.5px` Muted 紧贴正下方）；
  - 故事与碎碎念：`"Bitstream Charter", "Noto Serif CJK SC", serif`。
