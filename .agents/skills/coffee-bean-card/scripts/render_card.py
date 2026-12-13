#!/usr/bin/env python3
"""Render v2.0 3-image coffee bean card sets (Front + Back + Dark Spread).

- *_front.png  : 1200x1600px (3:4) Pastel colored stock, hole punch, Roaster-first hero,
                 bilingual separated terroir, and angled color-tape flavor stickers.
- *_back.png   : 1200x1600px (3:4) Warm-white receipt paper, symmetrical hole punch,
                 quiet story/memo, bilingual stacked dot-leader specs, centered barcode.
- *_spread.png : 2640x1840px Matte obsidian charcoal stage displaying Front & Back side by side.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import sys
import tempfile
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
TEMPLATES_DIR = SKILL_ROOT / "assets" / "templates"
FRONT_TPL = TEMPLATES_DIR / "card-front-3x4.html"
BACK_TPL = TEMPLATES_DIR / "card-back-3x4.html"
SPREAD_TPL = TEMPLATES_DIR / "card-spread-dark.html"

sys.path.insert(0, str(SCRIPT_DIR))

from db_ops import CoffeeDB, DEFAULT_DATA_ROOT, PRICE_TIER_META  # noqa: E402

# Pastel front paper palette (low-saturation specialty card stock)
PAPER_THEMES = [
    ("melon-coral", "#EE9B74", ["西瓜", "哈密瓜"]),
    ("berry-lilac", "#D7B4DC", ["覆盆子", "蔓越莓", "红莓", "红酒", "黑话梅", "黑色水果", "葡萄", "石榴"]),
    ("peach-blush", "#F0C6C8", ["水蜜桃", "白桃", "玫瑰", "草莓", "樱桃"]),
    ("apricot-ochre", "#F0BE73", ["杏桃", "桃子", "甜橙", "柑橘", "沙糖橘", "佛手柑", "蜂蜜"]),
    ("floral-mint", "#B2D6C0", ["茉莉", "玉兰", "白花", "花香", "细腻花朵", "青苹果", "青柠", "柠檬"]),
    ("caramel-clay", "#D4A88C", ["苹果", "栗子", "红糖", "红豆沙", "黄糖", "焦糖", "巧克力", "可可", "香料", "红茶"]),
]
DEFAULT_PAPER = ("slate-mist", "#BDD3DF")

# Semantic tape sticker palette (vibrant yet tasteful paper-tape tones contrasting against paper stock)
STICKER_PALETTE = [
    ("#F6C978", ["杏桃", "甜橙", "柑橘", "沙糖橘", "蜂蜜", "黄糖", "柠檬", "佛手柑"]),
    ("#EA8E9D", ["草莓", "玫瑰", "覆盆子", "蔓越莓", "红莓", "红酒", "水蜜桃", "白桃", "桃子", "蜜桃", "西瓜", "石榴"]),
    ("#94C7A8", ["茉莉", "玉兰", "青苹果", "青柠", "花香", "细腻花朵", "哈密瓜", "白花"]),
    ("#92C1E2", ["黑话梅", "黑色水果", "葡萄", "红茶", "花蜜"]),
    ("#DF9F6E", ["苹果", "栗子", "红糖", "红豆沙", "焦糖", "巧克力", "可可", "香料", "苹果汁", "红西柚"]),
]
FALLBACK_STICKER_COLORS = ["#FAF4E8", "#F4C27F", "#E998A6", "#9ECBB0", "#9BC4E2", "#E2B28A"]
STICKER_ANGLES = [-2.1, 1.5, -1.2, 1.9, -1.6, 1.1]


def esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def pick_paper_color(bean: dict[str, Any]) -> tuple[str, str]:
    joined = " ".join(bean.get("flavor_notes") or [])
    for theme_id, hex_color, kws in PAPER_THEMES:
        if any(kw in joined for kw in kws):
            return theme_id, hex_color
    return DEFAULT_PAPER


def hex_distance(c1: str, c2: str) -> float:
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    return ((r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2) ** 0.5


def pick_sticker_color(note: str, paper_hex: str, idx: int, used: set[str]) -> str:
    candidate = None
    for color, kws in STICKER_PALETTE:
        if any(kw in note for kw in kws):
            candidate = color
            break
    if candidate is not None and candidate not in used and hex_distance(candidate, paper_hex) >= 60:
        used.add(candidate)
        return candidate
    rotated = FALLBACK_STICKER_COLORS[idx % len(FALLBACK_STICKER_COLORS):] + FALLBACK_STICKER_COLORS
    for alt in rotated:
        if alt not in used and hex_distance(alt, paper_hex) >= 62:
            used.add(alt)
            return alt
    for alt in rotated:
        if hex_distance(alt, paper_hex) >= 58:
            used.add(alt)
            return alt
    return "#FAF4E8"


def fmt_altitude(amin: int | None, amax: int | None, unit: str = "masl") -> str | None:
    if amin is None and amax is None:
        return None
    if amin is not None and amax is not None and amin != amax:
        return f"{amin}–{amax} {unit}"
    val = amin if amin is not None else amax
    suffix = f"+ {unit}" if (amin is not None and amax is None and val in (1800, 2000)) else f" {unit}"
    return f"{val}{suffix}"


def generate_barcode_svg(code: str, color: str = "#191613") -> str:
    digest = hashlib.sha256(code.encode("utf-8")).digest()
    bars = []
    x = 0
    for i in range(46):
        b = digest[i % len(digest)]
        w = 2 if (b & 1) else 5
        if i % 8 == 0:
            w = 6
        bars.append(f'<rect x="{x}" y="0" width="{w}" height="74" fill="{color}" />')
        gap = 2 if ((b >> 1) & 1) else 4
        x += w + gap
    return f'<svg width="{x}" height="74" viewBox="0 0 {x} 74" xmlns="http://www.w3.org/2000/svg">{"".join(bars)}</svg>'


def format_channel(bean: dict[str, Any]) -> str | None:
    ch = bean.get("purchase_channel")
    ch_note = bean.get("purchase_store_note")
    if ch and ch_note:
        if ch in ch_note or ch_note in ch:
            return ch_note if len(ch_note) >= len(ch) else ch
        clean_note = ch_note.replace("线下", "").strip()
        return f"{ch} · {clean_note}" if clean_note else ch
    return ch or ch_note or None


def build_front_html(db: CoffeeDB, bean: dict[str, Any]) -> str:
    roasters = db.index_by_id("roasters")
    producers = db.index_by_id("producers")
    varieties = db.index_by_id("varieties")
    processes = db.index_by_id("processes")

    _, paper_hex = pick_paper_color(bean)
    roaster = roasters.get(bean["roaster_id"], {})
    roaster_name = roaster.get("canonical_name", "UNKNOWN")

    # Roaster is the BIG commanding editorial serif headline
    rlen = len(roaster_name)
    is_cjk = any("\u4e00" <= ch <= "\u9fff" for ch in roaster_name)
    if is_cjk:
        roaster_font = 122 if rlen <= 4 else (106 if rlen <= 6 else 88)
    else:
        roaster_font = 134 if rlen <= 7 else (112 if rlen <= 11 else 92)

    bean_name = bean.get("display_title") or bean["product_name"]
    bean_font = 56 if len(bean_name) <= 8 else (48 if len(bean_name) <= 12 else 42)

    # Optional English subtitle for bean name (lot_name if Latin/concise)
    lot = bean.get("lot_name")
    bean_en_html = (
        f'<div class="bean-name-en">/ {esc(lot)}</div>'
        if lot and lot.lower() not in bean_name.lower()
        else ""
    )

    origin_chain = db.resolve_origin_chain(bean.get("origin_id"))
    proc = processes.get(bean.get("process_id") or "")

    # Terroir block: detailed Country, Region, Station, Variety, Process — CN & EN separated
    if bean["bean_type"] == "blend" and bean.get("blend_components"):
        if origin_chain:
            orig_en = " · ".join(n["name_en"] for n in origin_chain if n.get("name_en")) + " · SINGLE-ORIGIN BLEND"
            orig_zh = " · ".join(n["name_zh"] for n in origin_chain) + " · 单国拼配"
        else:
            countries_zh, countries_en = [], []
            for c in bean["blend_components"]:
                ch = db.resolve_origin_chain(c.get("origin_id"))
                if ch:
                    if ch[0]["name_zh"] not in countries_zh:
                        countries_zh.append(ch[0]["name_zh"])
                    if ch[0].get("name_en") and ch[0]["name_en"] not in countries_en:
                        countries_en.append(ch[0]["name_en"])
            orig_en = " × ".join(countries_en) + " · BLEND" if countries_en else "MULTI-ORIGIN BLEND"
            orig_zh = " × ".join(countries_zh) + " · 手冲拼配" if countries_zh else "手冲拼配"

        comp_rows = []
        for idx, c in enumerate(bean["blend_components"], 1):
            c_lbl = c.get("origin_label") or db.format_origin_path(c.get("origin_id"))
            c_proc = processes.get(c.get("process_id") or "")
            c_proc_txt = f"{c_proc['name_zh']} {c_proc['name_en']}" if c_proc else ""
            c_vars = [
                varieties[v]["canonical_name"].replace("Heirloom 埃塞原生种", "Heirloom")
                for v in c.get("variety_ids", [])
                if v in varieties
            ]
            # Keep blend variety summary clean on Front
            v_str = " / ".join(c_vars[:3]) + ("…" if len(c_vars) > 3 else "")
            right_parts = [x for x in (v_str, c_proc_txt) if x]
            comp_rows.append(
                '<div class="blend-front-row">'
                '<div class="blend-front-left">'
                f'<span class="blend-num">{idx:02d}</span>'
                f'<span class="blend-name">{esc(c_lbl)}</span>'
                "</div>"
                f'<div class="blend-right">{esc(" · ".join(right_parts))}</div>'
                "</div>"
            )

        terroir_cols = 1
        terroir_html = (
            '<div class="origin-group">'
            f'<div class="origin-en">{esc(orig_en)}</div>'
            f'<div class="origin-zh">{esc(orig_zh)}</div>'
            "</div>"
            f'<div class="blend-front-list">{"".join(comp_rows)}</div>'
        )
    else:
        orig_en = " · ".join(n["name_en"] for n in origin_chain if n.get("name_en"))
        orig_zh = " · ".join(n["name_zh"] for n in origin_chain) or "产地待补"

        items: list[tuple[str, str, str]] = []
        if bean.get("producer_id") and bean["producer_id"] in producers:
            pr = producers[bean["producer_id"]]
            items.append(("STATION / FARM · 庄园处理站", pr["name_zh"], pr.get("name_en") or ""))
        if bean.get("variety_ids"):
            v_zh = " / ".join(varieties[v]["canonical_name"] for v in bean["variety_ids"] if v in varieties)
            v_en = " / ".join(varieties[v].get("name_en") or "" for v in bean["variety_ids"] if v in varieties)
            items.append(("VARIETY · 豆种", v_zh, v_en))
        if proc:
            items.append(("PROCESS · 处理法", proc["name_zh"], proc.get("name_en") or ""))

        terroir_cols = max(1, min(3, len(items)))
        cols_html = ""
        if items:
            cells = []
            for lbl, vzh, ven in items:
                en_sub = f'<div class="t-val-en">{esc(ven)}</div>' if ven and ven.lower() != vzh.lower() else ""
                cells.append(
                    '<div class="t-item">'
                    f'<div class="t-label">{esc(lbl)}</div>'
                    f'<div class="t-val-zh">{esc(vzh)}</div>'
                    f"{en_sub}"
                    "</div>"
                )
            cols_html = f'<div class="terroir-cols">{"".join(cells)}</div>'

        terroir_html = (
            '<div class="origin-group">'
            + (f'<div class="origin-en">{esc(orig_en)}</div>' if orig_en else "")
            + f'<div class="origin-zh">{esc(orig_zh)}</div>'
            + "</div>"
            + cols_html
        )

    # Flavor Stickers (if empty -> #待解锁 + #迷)
    flavors = bean.get("flavor_notes") or []
    stickers = []
    used_colors: set[str] = set()
    y_offsets = [-6, 8, -4, 10, -6, 6]
    if flavors:
        for i, note in enumerate(flavors):
            bg = pick_sticker_color(note, paper_hex, i, used_colors)
            ang = STICKER_ANGLES[i % len(STICKER_ANGLES)]
            dy = y_offsets[i % len(y_offsets)]
            stickers.append(
                f'<span class="sticker" style="background:{bg};transform:translateY({dy}px) rotate({ang}deg);">#{esc(note)}</span>'
            )
    else:
        stickers.append('<span class="sticker" style="background:#FAF5EA;transform:translateY(-6px) rotate(-1.8deg);">#待解锁</span>')
        stickers.append('<span class="sticker" style="background:#E6E1D8;transform:translateY(8px) rotate(1.6deg);">#迷</span>')

    roast_lvl = bean.get("roast_level")
    agtron = bean.get("agtron")
    if roast_lvl:
        roast_short = f"{roast_lvl}烘" + (f" AG#{agtron:g}" if agtron is not None else "")
    else:
        roast_short = "HANDPOUR"

    tpl = FRONT_TPL.read_text(encoding="utf-8")
    reps = {
        "{{PAGE_TITLE}}": esc(f"FRONT · {bean['id']} {roaster_name} {bean_name}"),
        "{{PAPER_BG}}": paper_hex,
        "{{ROASTER_FONT_SIZE}}": str(roaster_font),
        "{{BEAN_FONT_SIZE}}": str(bean_font),
        "{{TERROIR_COLS}}": str(terroir_cols),
        "{{BEAN_ID}}": esc(bean["id"]),
        "{{TYPE_EN}}": "HANDPOUR BLEND" if bean["bean_type"] == "blend" else "SINGLE ORIGIN",
        "{{ROASTER_NAME}}": esc(roaster_name),
        "{{BEAN_NAME_ZH}}": esc(bean_name),
        "{{BEAN_NAME_EN_HTML}}": bean_en_html,
        "{{TERROIR_HTML}}": terroir_html,
        "{{STICKERS_HTML}}": "".join(stickers),
        "{{ROAST_SHORT}}": esc(roast_short),
    }
    for k, v in reps.items():
        tpl = tpl.replace(k, v)
    return tpl


def build_back_html(db: CoffeeDB, bean: dict[str, Any]) -> str:
    roasters = db.index_by_id("roasters")
    producers = db.index_by_id("producers")
    varieties = db.index_by_id("varieties")
    processes = db.index_by_id("processes")

    roaster = roasters.get(bean["roaster_id"], {})
    roaster_name = roaster.get("canonical_name", "UNKNOWN")
    bean_name = bean.get("display_title") or bean["product_name"]

    # Build quiet upper notes (Story + Personal Memo)
    note_blocks = []
    story = bean.get("card_story") or bean.get("story")
    if story:
        if len(story) > 90:
            story = story[:87].rstrip("，。；、 ") + "…"
        note_blocks.append(
            '<div class="note-block">'
            '<div class="note-tag"><span>(Origin Story · 豆子故事)</span></div>'
            f'<div class="note-body">{esc(story)}</div>'
            "</div>"
        )

    memo = bean.get("personal_note")
    if memo:
        verdict_parts = []
        if bean.get("rating") is not None:
            verdict_parts.append(f"★ {bean['rating']:g}")
        if bean.get("repurchase"):
            verdict_parts.append(bean["repurchase"])
        vchip = f'<span class="verdict-chip">{esc(" · ".join(verdict_parts))}</span>' if verdict_parts else ""
        note_blocks.append(
            '<div class="note-block">'
            f'<div class="note-tag"><span>(Tasting Memo · 碎碎念)</span>{vchip}</div>'
            f'<div class="note-body memo">“{esc(memo)}”</div>'
            "</div>"
        )

    notes_html = f'<div class="notes-stack">{"".join(note_blocks)}</div>' if note_blocks else ""

    # Build stacked bilingual dot-leader rows: (en_key, zh_key, main_val, sub_val)
    rows: list[tuple[str, str, str, str]] = []
    origin_chain = db.resolve_origin_chain(bean.get("origin_id"))
    proc = processes.get(bean.get("process_id") or "")

    if bean["bean_type"] == "blend" and bean.get("blend_components"):
        for idx, c in enumerate(bean["blend_components"], 1):
            c_lbl = c.get("origin_label") or db.format_origin_path(c.get("origin_id"))
            c_proc = processes.get(c.get("process_id") or "", {}).get("name_zh", "")
            c_vars = [
                varieties[v]["canonical_name"].replace("Heirloom 埃塞原生种", "Heirloom")
                for v in c.get("variety_ids", [])
                if v in varieties
            ]
            c_alt = fmt_altitude(c.get("altitude_min"), c.get("altitude_max"), "m")
            sub_bits = [x for x in (" / ".join(c_vars[:3]), c_proc, c_alt) if x]
            rows.append((f"blend {idx:02d}", f"拼配成分 {idx:02d}", c_lbl, " · ".join(sub_bits)))
    else:
        if origin_chain:
            zh_path = " · ".join(n["name_zh"] for n in origin_chain)
            en_path = " · ".join(n["name_en"] for n in origin_chain if n.get("name_en"))
            rows.append(("origin", "产地", zh_path, en_path))
        if bean.get("producer_id") and bean["producer_id"] in producers:
            pr = producers[bean["producer_id"]]
            rows.append(("station", "处理站 / 庄园", pr["name_zh"], pr.get("name_en") or ""))
        if bean.get("lot_name"):
            rows.append(("lot", "批次名", bean["lot_name"], ""))
        alt_str = fmt_altitude(bean.get("altitude_min"), bean.get("altitude_max"), "masl")
        if alt_str:
            rows.append(("altitude", "海拔", alt_str, ""))
        if bean.get("variety_ids"):
            v_zh = " / ".join(varieties[v]["canonical_name"] for v in bean["variety_ids"] if v in varieties)
            v_en = " / ".join(varieties[v].get("name_en") or "" for v in bean["variety_ids"] if v in varieties)
            rows.append(("variety", "豆种", v_zh, v_en if v_en.lower() != v_zh.lower() else ""))
        if proc:
            rows.append(("process", "处理方式", proc["name_zh"], proc.get("name_en") or ""))

    if bean.get("harvest_period"):
        rows.append(("harvest", "采收季", bean["harvest_period"], ""))

    roast_lvl = bean.get("roast_level")
    agtron = bean.get("agtron")
    if roast_lvl or agtron is not None:
        r_main = f"#{roast_lvl}烘" if roast_lvl else f"Agtron #{agtron:g}"
        r_sub = f"Agtron #{agtron:g}" if (roast_lvl and agtron is not None) else ""
        rows.append(("roast profile", "烘焙度", r_main, r_sub))

    ch_str = format_channel(bean)
    roaster_city = roaster.get("city")
    r_sub_bits = [x for x in (roaster_city, ch_str) if x]
    rows.append(("roasted by", "烘焙商 / 渠道", roaster_name, " · ".join(r_sub_bits)))

    if bean.get("roast_date") or bean.get("purchase_date"):
        dt = bean.get("roast_date") or bean.get("purchase_date")
        dt_sub = f"购入 {bean['purchase_date']}" if (bean.get("roast_date") and bean.get("purchase_date") and bean["roast_date"] != bean["purchase_date"]) else ""
        rows.append(("roast date", "烘焙日期", dt, dt_sub))

    w = bean.get("weight_g")
    p = bean.get("price_cny")
    if w or p is not None:
        wp_main = f"{w:g} g" + (f" · ¥{p:g}" if p is not None else "")
        rows.append(("net weight", "规格 / 实付", wp_main, ""))

    ppg = bean.get("price_per_g")
    if ppg is not None:
        tier = bean.get("price_tier")
        tier_zh = PRICE_TIER_META[tier]["name"] if tier in PRICE_TIER_META else ""
        cup = bean.get("cost_per_cup_15g")
        sub_bits = [x for x in (f"{tier} {tier_zh}".strip(), f"15g 单杯 ¥{cup:.2f}" if cup is not None else "") if x]
        rows.append(("unit price", "克价 / 档位", f"¥{ppg:.2f} / g", " · ".join(sub_bits)))

    # Dynamic vertical spacing so sparse receipts breathe and dense receipts never overflow
    n_rows = len(rows)
    if n_rows >= 11:
        row_gap = 15
    elif n_rows >= 9:
        row_gap = 19
    else:
        row_gap = 24

    rows_html = []
    for k_en, k_zh, v_main, v_sub in rows:
        sub_html = f'<span class="dl-v-sub">{esc(v_sub)}</span>' if v_sub else ""
        rows_html.append(
            '<div class="dl-row">'
            '<div class="dl-key">'
            f'<span class="dl-k-en">{esc(k_en)}</span>'
            f'<span class="dl-k-zh">{esc(k_zh)}</span>'
            "</div>"
            '<div class="dl-dots"></div>'
            '<div class="dl-val">'
            f'<span class="dl-v-main">{esc(v_main)}</span>'
            f"{sub_html}"
            "</div>"
            "</div>"
        )

    tpl = BACK_TPL.read_text(encoding="utf-8")
    reps = {
        "{{PAGE_TITLE}}": esc(f"BACK · {bean['id']} {roaster_name} {bean_name}"),
        "{{ROASTER_NAME}}": esc(roaster_name),
        "{{BEAN_NAME_ZH}}": esc(bean_name),
        "{{BEAN_ID}}": esc(bean["id"]),
        "{{NOTES_HTML}}": notes_html,
        "{{ROW_GAP}}": str(row_gap),
        "{{RECEIPT_ROWS_HTML}}": "".join(rows_html),
        "{{BARCODE_SVG}}": generate_barcode_svg(bean["id"]),
    }
    for k, v in reps.items():
        tpl = tpl.replace(k, v)
    return tpl


def build_spread_html(db: CoffeeDB, bean: dict[str, Any], front_path: Path, back_path: Path) -> str:
    roasters = db.index_by_id("roasters")
    roaster_name = roasters.get(bean["roaster_id"], {}).get("canonical_name", "UNKNOWN")
    bean_name = bean.get("display_title") or bean["product_name"]

    tpl = SPREAD_TPL.read_text(encoding="utf-8")
    reps = {
        "{{PAGE_TITLE}}": esc(f"SPREAD · {bean['id']} {roaster_name} {bean_name}"),
        "{{ROASTER_NAME}}": esc(roaster_name),
        "{{BEAN_NAME_ZH}}": esc(bean_name),
        "{{BEAN_ID}}": esc(bean["id"]),
        "{{FRONT_IMG_URI}}": front_path.resolve().as_uri(),
        "{{BACK_IMG_URI}}": back_path.resolve().as_uri(),
    }
    for k, v in reps.items():
        tpl = tpl.replace(k, v)
    return tpl


def safe_filename(text: str) -> str:
    return "".join(c for c in text if c.isalnum() or c in ("-", "_", "（", "）")).strip()


def render_beans(
    db: CoffeeDB,
    bean_ids: list[str],
    out_dir: Path,
) -> list[dict[str, Path]]:
    from playwright.sync_api import sync_playwright

    out_dir.mkdir(parents=True, exist_ok=True)
    beans_by_id = db.index_by_id("beans")
    roasters = db.index_by_id("roasters")
    targets = []
    for bid in bean_ids:
        if bid not in beans_by_id:
            raise ValueError(f"Unknown bean id: {bid}")
        targets.append(beans_by_id[bid])

    results: list[dict[str, Path]] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/google-chrome",
            headless=True,
            args=["--no-sandbox", "--disable-gpu"],
        )
        card_page = browser.new_page(viewport={"width": 1200, "height": 1600}, device_scale_factor=1)
        spread_page = browser.new_page(viewport={"width": 2640, "height": 1840}, device_scale_factor=1)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            for bean in targets:
                rname = safe_filename(roasters[bean["roaster_id"]]["canonical_name"])
                bname = safe_filename(bean["product_name"])
                stem = f"{bean['id']}_{rname}_{bname}"

                front_html = tmp / f"{stem}_front.html"
                back_html = tmp / f"{stem}_back.html"
                spread_html = tmp / f"{stem}_spread.html"

                front_png = out_dir / f"{stem}_front.png"
                back_png = out_dir / f"{stem}_back.png"
                spread_png = out_dir / f"{stem}_spread.png"

                front_html.write_text(build_front_html(db, bean), encoding="utf-8")
                card_page.goto(front_html.as_uri(), wait_until="networkidle")
                card_page.evaluate("document.fonts.ready")
                card_page.screenshot(path=str(front_png), clip={"x": 0, "y": 0, "width": 1200, "height": 1600})

                back_html.write_text(build_back_html(db, bean), encoding="utf-8")
                card_page.goto(back_html.as_uri(), wait_until="networkidle")
                card_page.evaluate("document.fonts.ready")
                card_page.screenshot(path=str(back_png), clip={"x": 0, "y": 0, "width": 1200, "height": 1600})

                spread_html.write_text(build_spread_html(db, bean, front_png, back_png), encoding="utf-8")
                spread_page.goto(spread_html.as_uri(), wait_until="networkidle")
                spread_page.evaluate("document.fonts.ready")
                spread_page.screenshot(path=str(spread_png), clip={"x": 0, "y": 0, "width": 2640, "height": 1840})

                results.append({"id": bean["id"], "front": front_png, "back": back_png, "spread": spread_png})
        browser.close()
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Render v2.0 3-image coffee bean cards (front/back/spread)")
    parser.add_argument("--root", type=Path, default=DEFAULT_DATA_ROOT, help="coffee-journal root")
    parser.add_argument("--out-dir", type=Path, default=None, help="Output directory (defaults to <root>/cards)")
    parser.add_argument("--all", action="store_true", help="Render all beans in database")
    parser.add_argument("bean_ids", nargs="*", help="Specific bean IDs to render")
    args = parser.parse_args()

    db = CoffeeDB(args.root)
    out_dir = args.out_dir or (args.root / "cards")
    ids = [b["id"] for b in db.tables["beans"]] if args.all else args.bean_ids
    if not ids:
        parser.error("Provide one or more bean IDs or pass --all")

    results = render_beans(db, ids, out_dir)
    for r in results:
        print(f"RENDERED SET {r['id']}:")
        print(f"  front : {r['front']}")
        print(f"  back  : {r['back']}")
        print(f"  spread: {r['spread']}")


if __name__ == "__main__":
    main()
