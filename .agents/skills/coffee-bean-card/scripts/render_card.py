#!/usr/bin/env python3
"""Render v3.0 3-image coffee bean card sets (Front + Back + Dark Spread).

- *_front.png  : 1200x1600px (3:4) Warm-white archival paper, hole punch, commanding
                 editorial serif Roaster hero + Bean subtitle, floating Risograph
                 paper-cut SVG flavor motif + contrasting 12-point starburst seal,
                 bilingual separated terroir, and dual-tone angled flavor stickers.
- *_back.png   : 1200x1600px (3:4) Warm-white receipt paper, symmetrical hole punch,
                 quiet story/memo, bilingual stacked dot-leader specs, centered barcode.
- *_spread.png : 2640x1840px Matte obsidian charcoal stage displaying Front & Back side by side.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import math
import sys
import tempfile
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
TEMPLATES_DIR = SKILL_ROOT / "assets" / "templates"
MOTIFS_DIR = SKILL_ROOT / "assets" / "motifs"
FRONT_TPL = TEMPLATES_DIR / "card-front-3x4.html"
BACK_TPL = TEMPLATES_DIR / "card-back-3x4.html"
SPREAD_TPL = TEMPLATES_DIR / "card-spread-dark.html"

sys.path.insert(0, str(SCRIPT_DIR))

from db_ops import CoffeeDB, DEFAULT_DATA_ROOT, PRICE_TIER_META  # noqa: E402

# Dual-tone Risograph themes: (theme_id, motif_svg, primary, secondary, leaf, sticker_tones, keywords)
# Sticker tones follow disciplined dual-tone clash: [primary-tint, secondary-tint, warm-stone, soft-cream]
MOTIF_THEMES = [
    (
        "melon-pop",
        "melon_slice.svg",
        "#DF5548",
        "#78B494",
        "#5B9476",
        [("#F4B8B1", "#191613"), ("#CBE4D6", "#191613"), ("#EFE8DB", "#191613"), ("#E5887E", "#191613")],
        ["西瓜", "哈密瓜"],
    ),
    (
        "apple-vermilion",
        "apple.svg",
        "#DC4C35",
        "#94C3AA",
        "#618E74",
        [("#F3BDB4", "#191613"), ("#CDE3D6", "#191613"), ("#EFE7DA", "#191613"), ("#EAB88C", "#191613")],
        ["苹果", "富士苹果", "栗子", "红糖", "红豆沙"],
    ),
    (
        "berry-rose",
        "berry_cluster.svg",
        "#C84968",
        "#EBB962",
        "#6B8F71",
        [("#EBB4C2", "#191613"), ("#F5DDA9", "#191613"), ("#EFE8DC", "#191613"), ("#DC8A9F", "#191613")],
        ["玫瑰", "草莓", "覆盆子", "蔓越莓", "红莓", "红酒", "黑话梅", "黑色水果", "葡萄", "石榴"],
    ),
    (
        "apricot-sun",
        "peach_apricot.svg",
        "#E59C38",
        "#C69FD8",
        "#699173",
        [("#F6D69E", "#191613"), ("#E2CDE9", "#191613"), ("#EFE8DC", "#191613"), ("#F0BA77", "#191613")],
        ["杏桃", "桃子", "水蜜桃", "白桃", "蜜桃", "蜂蜜", "黄糖"],
    ),
    (
        "citrus-lemon",
        "citrus_lemon.svg",
        "#D9B52E",
        "#C29BD6",
        "#5F8C70",
        [("#F3E19B", "#191613"), ("#E1CCE9", "#191613"), ("#EFE8DC", "#191613"), ("#EED178", "#191613")],
        ["柠檬", "佛手柑", "甜橙", "柑橘", "沙糖橘", "红西柚", "青柠", "青桔"],
    ),
    (
        "floral-botanical",
        "blossom.svg",
        "#558E74",
        "#E7A384",
        "#4A7D65",
        [("#C6DFD2", "#191613"), ("#F3CEBC", "#191613"), ("#EFE8DC", "#191613"), ("#A8CEBC", "#191613")],
        ["茉莉", "玉兰", "白花", "花香", "细腻花朵", "青苹果", "橙花"],
    ),
    (
        "lychee-honey",
        "lychee.svg",
        "#D94C5E",
        "#F0B95A",
        "#5B8E6E",
        [("#F2B8C0", "#191613"), ("#F7DFA8", "#191613"), ("#EFE8DC", "#191613"), ("#CBE2D4", "#191613")],
        ["荔枝", "荔枝蜜", "龙眼", "桂圆"],
    ),
    (
        "tropical-gold",
        "tropical_pineapple.svg",
        "#E4A72D",
        "#E07898",
        "#4F8A68",
        [("#F6DC9D", "#191613"), ("#F2C4D2", "#191613"), ("#EFE8DC", "#191613"), ("#C7E0D0", "#191613")],
        ["菠萝", "凤梨", "芒果", "百香果", "番石榴", "木瓜", "热带水果"],
    ),
    (
        "tea-botanical",
        "tea_leaf.svg",
        "#4E8264",
        "#E7B86A",
        "#79A688",
        [("#C3DDD0", "#191613"), ("#F3DFAF", "#191613"), ("#EFE8DC", "#191613"), ("#D7E6DC", "#191613")],
        ["乌龙", "绿茶", "红茶", "白茶", "伯爵茶", "花茶", "茶感", "茶韵"],
    ),
    (
        "cocoa-roast",
        "cocoa_nut.svg",
        "#8B573C",
        "#D9A76A",
        "#68896B",
        [("#DFC4B2", "#191613"), ("#F0D9B5", "#191613"), ("#EFE8DC", "#191613"), ("#CEDCC9", "#191613")],
        ["可可", "黑巧", "巧克力", "坚果", "榛果", "杏仁", "焦糖", "奶油", "太妃糖"],
    ),
    (
        "cherry-cellar",
        "cherry_wine.svg",
        "#9C334E",
        "#E6B86C",
        "#5D8669",
        [("#E5B5C1", "#191613"), ("#F4DFB4", "#191613"), ("#EFE8DC", "#191613"), ("#C9DEC8", "#191613")],
        ["樱桃", "车厘子", "李子", "黑布林", "朗姆", "威士忌", "酒香", "葡萄酒", "白兰地"],
    ),
]
DEFAULT_MOTIF_THEME = (
    "coffee-mystery",
    "coffee_drip.svg",
    "#547F9F",
    "#E39C68",
    "#5E8B71",
    [("#CADBE8", "#191613"), ("#F2CCB0", "#191613"), ("#EFE8DC", "#191613"), ("#A8C5DA", "#191613")],
)
STICKER_ANGLES = [-2.0, 1.5, -1.2, 1.8, -1.5, 1.1]


def esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def pick_motif_theme(bean: dict[str, Any]) -> tuple[str, str, str, str, str, list[tuple[str, str]]]:
    flavors = bean.get("flavor_notes") or []
    # Match first-listed flavor note preferentially for strongest semantic resonance, then fallback to full list
    if flavors:
        first = flavors[0]
        for tid, svg_name, pri, sec, leaf, stickers, kws in MOTIF_THEMES:
            if any(kw in first for kw in kws):
                return tid, svg_name, pri, sec, leaf, stickers
        joined = " ".join(flavors)
        for tid, svg_name, pri, sec, leaf, stickers, kws in MOTIF_THEMES:
            if any(kw in joined for kw in kws):
                return tid, svg_name, pri, sec, leaf, stickers
    return DEFAULT_MOTIF_THEME


def load_motif_svg(svg_filename: str, primary: str, secondary: str, leaf: str) -> str:
    raw = (MOTIFS_DIR / svg_filename).read_text(encoding="utf-8")
    return (
        raw.replace("{{PRIMARY}}", primary)
        .replace("{{SECONDARY}}", secondary)
        .replace("{{LEAF}}", leaf)
    )


def generate_starburst_svg(top_txt: str, sub_txt: str, fill_color: str) -> str:
    """Generate a Mother-inspired 14-point Risograph starburst roast badge."""
    cx, cy = 66, 66
    r_outer, r_inner = 60, 42
    pts = []
    spikes = 14
    for i in range(spikes * 2):
        angle = math.pi * i / spikes - math.pi / 2
        r = r_outer if i % 2 == 0 else r_inner
        pts.append(f"{cx + r * math.cos(angle):.1f},{cy + r * math.sin(angle):.1f}")
    poly = " ".join(pts)
    sub_el = (
        f'<text x="66" y="83" text-anchor="middle" font-family="Noto Sans Mono CJK SC, monospace" '
        f'font-size="11.5" font-weight="700" fill="#191613" opacity="0.82">{esc(sub_txt)}</text>'
        if sub_txt
        else ""
    )
    main_y = "65" if sub_txt else "73"
    return (
        '<svg viewBox="0 0 132 132" xmlns="http://www.w3.org/2000/svg">'
        f'<polygon points="{poly}" fill="{fill_color}" opacity="0.9" />'
        f'<text x="66" y="{main_y}" text-anchor="middle" font-family="Bitstream Charter, Noto Serif CJK SC, serif" '
        f'font-size="21" font-weight="700" fill="#191613">{esc(top_txt)}</text>'
        f"{sub_el}"
        "</svg>"
    )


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

    _, motif_svg_file, primary, secondary, leaf, sticker_tones = pick_motif_theme(bean)
    motif_svg = load_motif_svg(motif_svg_file, primary, secondary, leaf)

    roaster = roasters.get(bean["roaster_id"], {})
    roaster_name = roaster.get("canonical_name", "UNKNOWN")

    # Commanding editorial serif Roaster headline (sized cleanly alongside the 340px right motif)
    rlen = len(roaster_name)
    is_cjk = any("\u4e00" <= ch <= "\u9fff" for ch in roaster_name)
    if is_cjk:
        roaster_font = 114 if rlen <= 4 else (96 if rlen <= 6 else 78)
    else:
        roaster_font = 122 if rlen <= 7 else (98 if rlen <= 11 else 80)

    bean_name = bean.get("display_title") or bean["product_name"]
    bean_font = 52 if len(bean_name) <= 7 else (44 if len(bean_name) <= 11 else 38)

    lot = bean.get("lot_name")
    bean_en_html = (
        f'<div class="bean-name-en">/ {esc(lot)}</div>'
        if lot and lot.lower() not in bean_name.lower()
        else ""
    )

    roast_lvl = bean.get("roast_level")
    agtron = bean.get("agtron")
    star_main = f"{roast_lvl}烘" if roast_lvl else ("拼配" if bean["bean_type"] == "blend" else "手冲")
    star_sub = f"AG#{agtron:g}" if agtron is not None else (bean.get("price_tier") or "ARCHIVE")
    starburst_svg = generate_starburst_svg(star_main, star_sub, secondary)

    origin_chain = db.resolve_origin_chain(bean.get("origin_id"))
    proc = processes.get(bean.get("process_id") or "")

    # Terroir block: Country, Region, Station, Variety, Process — CN & EN separated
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

    # Dual-tone restrained flavor stickers (if empty -> #待解锁 + #迷)
    flavors = bean.get("flavor_notes") or []
    stickers = []
    y_offsets = [-6, 8, -4, 9, -6, 6]
    if flavors:
        for i, note in enumerate(flavors):
            bg, fg = sticker_tones[i % len(sticker_tones)]
            ang = STICKER_ANGLES[i % len(STICKER_ANGLES)]
            dy = y_offsets[i % len(y_offsets)]
            stickers.append(
                f'<span class="sticker" style="background:{bg};color:{fg};transform:translateY({dy}px) rotate({ang}deg);">#{esc(note)}</span>'
            )
    else:
        bg1, fg1 = sticker_tones[0]
        bg2, fg2 = sticker_tones[1]
        stickers.append(f'<span class="sticker" style="background:{bg1};color:{fg1};transform:translateY(-6px) rotate(-1.8deg);">#待解锁</span>')
        stickers.append(f'<span class="sticker" style="background:{bg2};color:{fg2};transform:translateY(8px) rotate(1.6deg);">#迷</span>')

    if roast_lvl:
        roast_short = f"{roast_lvl}烘" + (f" · AG#{agtron:g}" if agtron is not None else "")
    else:
        roast_short = "HANDPOUR"

    tpl = FRONT_TPL.read_text(encoding="utf-8")
    reps = {
        "{{PAGE_TITLE}}": esc(f"FRONT · {bean['id']} {roaster_name} {bean_name}"),
        "{{PRIMARY_COLOR}}": primary,
        "{{SECONDARY_COLOR}}": secondary,
        "{{ROASTER_FONT_SIZE}}": str(roaster_font),
        "{{BEAN_FONT_SIZE}}": str(bean_font),
        "{{TERROIR_COLS}}": str(terroir_cols),
        "{{BEAN_ID}}": esc(bean["id"]),
        "{{TYPE_EN}}": "Handpour Blend" if bean["bean_type"] == "blend" else "Single Origin",
        "{{ROASTER_NAME}}": esc(roaster_name),
        "{{BEAN_NAME_ZH}}": esc(bean_name),
        "{{BEAN_NAME_EN_HTML}}": bean_en_html,
        "{{STARBURST_SVG}}": starburst_svg,
        "{{MOTIF_SVG}}": motif_svg,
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

    n_rows = len(rows)
    row_gap = 15 if n_rows >= 11 else (19 if n_rows >= 9 else 24)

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
    parser = argparse.ArgumentParser(description="Render v3.0 3-image coffee bean cards (front/back/spread)")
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
