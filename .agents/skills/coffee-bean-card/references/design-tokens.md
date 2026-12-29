# 双面手冲咖啡豆卡与网站视觉规范（Design Tokens v4.0 · 瑞士中英混排体系）

本规范统一指导 **3:4 正反面豆卡 PNG**、**深炭黑双联图** 与 **Coffee Journal 网页归档（豆卡馆 + 轨迹 + 图书馆）**，以北欧/瑞士精品烘焙商实体豆袋标签与技术标本卡为视觉原型。

---

## 一、核心视觉基调：90/8/2 纸感秩序 × 中英混排瑞士版式

1. **网页端（`archive/index.html`）**：
   - **90% 暖纸中性底**：页底 `#F4F1EA`、卡片表面 `#FBF9F5`、弹窗托盘 `#E6E1D7`；
   - **8% 浓缩深棕墨与细线**：主文字 `#1C1815`、次文字 `#5C554E`、辅助文字 `#8F877D`、细分隔线 `#E3DDD2`；
   - **2% 强调与风味色**：品牌赤陶 `#B8422A`（报头句点、当前导航点、会回购标记、养豆满 14 天高亮）与每张豆卡底部 `4px` 实色底边条；
   - **严格去 AI 味约束**：全站单一无衬线字体（`Inter` + `PingFang SC` / `Noto Sans CJK SC` + `tabular-nums`）、锁定字号阶梯 `12 / 14 / 16 / 20 / 24 / 32px`、4px 网格间距、圆角 `≤ 4px`、零 `backdrop-filter`、零套娃卡片、零左侧竖条。
2. **正面 3:4 豆卡（`1200 × 1600 px` · 彩色哑光特种纸）**：
   - 顶部建筑感报头：`[T1–T4]` 线框档位章 + 烘焙商 + `SINGLE ORIGIN / BLEND` + 三点印刷套准点 + 圆形 V60 滤杯徽章；
   - 主体编目：`01 + NO.<BEAN_ID>` + 风味系英文标 + 超大无衬线豆名 + 大写英文产区副标；
   - 虚线烘焙带：5 圆点烘焙度（`● ● ○ ○ ○`）+ 中英烘焙度 + `[AG#]` 框；
   - 仪器参数带：处理站 / 规格克价 / 烘焙批次三列微图标参数 + **数据驱动海拔刻度尺（`1000m–2600m`）**（无海拔记录时自动切换为烘焙光谱刻度尺）；
   - 风味与扫码带：`02 TASTE NOTES / 风味轮廓` 大字号风味词 + 带取景角标的**真实可扫二维码**（扫码直达 `https://ruihan1.github.io/coffee-journal/archive/#<BEAN_ID>`）；
   - 底部三列（`03 REGION` / `04 PROCESS` / `05 VARIETY`）+ `24px` 实色主题底边条。
3. **反面 3:4 豆卡（`1200 × 1600 px` · `#FAF9F5` 暖白技术卡）**：
   - 与正面共享同一套报头、V60 徽章、三点套准点、`01–04` 编目网格与实色底边条；
   - 完整呈现 `01 MASL / PRODUCER / PROCESS`、`02 TASTE NOTES`、`03 ROAST & ORIGIN / BREW NOTES`（含状态章、回购章与个人碎碎念）、`04 ROASTED / NET / UNIT / 15G CUP` 及 `CJ-<ID>` 条形码。
4. **三图一组输出**：
   - `*_front.png`（1200×1600）、`*_back.png`（1200×1600）、`*_spread.png`（2640×1840 深炭黑双联图）。

---

## 二、风味色谱（`SWISS_THEMES`）

每支豆按首位风味词自动匹配专属**哑光特种纸底色（`card_bg`）+ 高辨识实色底边（`edge`）**，并同步驱动网页端底边条、弹窗正面纸色与「轨迹」页「风味色谱」统计：

| 主题 ID | 中文色谱 | 英文标 | 正面纸底 `card_bg` | 实色底边 `edge` | 触发风味关键词 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `berry-rose` | 莓果酒香 | `BERRY / WINEY` | `#E6D9DD` | `#B84764` | 草莓、玫瑰、覆盆子、蔓越莓、红莓、红酒、葡萄、石榴 |
| `apple-vermilion` | 苹果焦糖 | `ORCHARD / SWEET` | `#B8DAC3` | `#D64933` | 苹果、富士苹果、栗子、红糖、红豆沙 |
| `apricot-sun` | 杏桃柑橘 | `STONE FRUIT` | `#CFA77D` | `#C97A1D` | 杏桃、桃子、水蜜桃、白桃、蜜桃、蜂蜜、黄糖 |
| `floral-botanical` | 白花茶感 | `FLORAL / TEA` | `#F7F6F1` | `#4A8568` | 茉莉、玉兰、白花、花香、细腻花朵、青苹果、橙花 |
| `citrus-lemon` | 柑橘柠檬 | `BRIGHT CITRUS` | `#ECE4B8` | `#C99A14` | 柠檬、佛手柑、甜橙、柑橘、沙糖橘、红西柚、青柠、青桔 |
| `melon-pop` | 甜瓜果香 | `JUICY MELON` | `#EAD0CC` | `#D94E43` | 西瓜、哈密瓜 |
| `lychee-honey` | 荔枝蜜甜 | `LYCHEE / HONEY` | `#EDD9DC` | `#D44D60` | 荔枝、荔枝蜜、龙眼、桂圆 |
| `tropical-gold` | 热带果韵 | `TROPICAL` | `#E8D5B7` | `#D0891E` | 菠萝、凤梨、芒果、百香果、番石榴、木瓜、热带水果 |
| `tea-botanical` | 乌龙茶韵 | `BOTANICAL TEA` | `#D5DFD6` | `#457459` | 乌龙、绿茶、红茶、白茶、伯爵茶、花茶、茶感、茶韵 |
| `cocoa-roast` | 可可坚果 | `COCOA / NUTTY` | `#D9CFC7` | `#7A4C34` | 可可、黑巧、巧克力、坚果、榛果、杏仁、焦糖、奶油、太妃糖 |
| `cherry-cellar` | 樱桃酒渍 | `DARK CHERRY` | `#DFD2D5` | `#962E4A` | 樱桃、车厘子、李子、黑布林、朗姆、威士忌、酒香 |
| `coffee-mystery` | 待解锁风味 | `FILTER LOT` | `#D7DCE0` | `#476D8C` | 拼配默认 / 无风味词兜底 |

---

## 三、字体规范

- **全系统唯一字体栈**：`"Inter", "PingFang SC", "Noto Sans CJK SC", -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif`
- **数字对齐**：克价、海拔、编号、日期统一启用 `font-variant-numeric: tabular-nums`。
