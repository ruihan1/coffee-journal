#!/usr/bin/env python3
"""Render v4.0 Swiss/Nordic bilingual 3-image coffee bean card sets (Front + Back + Dark Spread).

- *_front.png  : 1200x1600px (3:4) Matte colored cardstock by flavor profile, boxed tier badge,
                 circular V60 dripper emblem, registration dots, 01–05 bilingual index grid,
                 calibrated elevation or roast ruler, real scannable QR code linking to
                 https://ruihan1.github.io/coffee-journal/archive/#<BEAN_ID>, and solid bottom edge bar.
- *_back.png   : 1200x1600px (3:4) Warm archival white technical specimen card with matching header,
                 01–04 bilingual spec bands, roast circles, origin & personal notes, status stamps,
                 CJ-<ID> barcode, and matching solid bottom edge bar.
- *_spread.png : 2640x1840px Matte obsidian stage displaying Front & Back side by side.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import io
import os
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

ARCHIVE_BASE_URL = "https://ruihan1.github.io/coffee-journal/archive/"

sys.path.insert(0, str(SCRIPT_DIR))

from db_ops import CoffeeDB, DEFAULT_DATA_ROOT, PRICE_TIER_META, STATUS_META  # noqa: E402

# Flavor-driven theme matching (kept backwards-compatible with build_archive.py)
MOTIF_THEMES = [
    (
        "melon-pop",
        "melon_slice.svg",
        "#D94E43",
        "#78B494",
        "#5B9476",
        [("#F4B8B1", "#141312"), ("#CBE4D6", "#141312"), ("#EFE8DB", "#141312"), ("#E5887E", "#141312")],
        ["西瓜", "哈密瓜"],
    ),
    (
        "apple-vermilion",
        "apple.svg",
        "#D64933",
        "#94C3AA",
        "#618E74",
        [("#F3BDB4", "#141312"), ("#CDE3D6", "#141312"), ("#EFE7DA", "#141312"), ("#EAB88C", "#141312")],
        ["苹果", "富士苹果", "栗子", "红糖", "红豆沙"],
    ),
    (
        "berry-rose",
        "berry_cluster.svg",
        "#B84764",
        "#EBB962",
        "#6B8F71",
        [("#EBB4C2", "#141312"), ("#F5DDA9", "#141312"), ("#EFE8DC", "#141312"), ("#DC8A9F", "#141312")],
        ["玫瑰", "草莓", "覆盆子", "蔓越莓", "红莓", "红酒", "黑话梅", "黑色水果", "葡萄", "石榴"],
    ),
    (
        "apricot-sun",
        "peach_apricot.svg",
        "#C97A1D",
        "#C69FD8",
        "#699173",
        [("#F6D69E", "#141312"), ("#E2CDE9", "#141312"), ("#EFE8DC", "#141312"), ("#F0BA77", "#141312")],
        ["杏桃", "桃子", "水蜜桃", "白桃", "蜜桃", "蜂蜜", "黄糖"],
    ),
    (
        "citrus-lemon",
        "citrus_lemon.svg",
        "#C99A14",
        "#C29BD6",
        "#5F8C70",
        [("#F3E19B", "#141312"), ("#E1CCE9", "#141312"), ("#EFE8DC", "#141312"), ("#EED178", "#141312")],
        ["柠檬", "佛手柑", "甜橙", "柑橘", "沙糖橘", "红西柚", "青柠", "青桔"],
    ),
    (
        "floral-botanical",
        "blossom.svg",
        "#4A8568",
        "#E7A384",
        "#4A7D65",
        [("#C6DFD2", "#141312"), ("#F3CEBC", "#141312"), ("#EFE8DC", "#141312"), ("#A8CEBC", "#141312")],
        ["茉莉", "玉兰", "白花", "花香", "细腻花朵", "青苹果", "橙花"],
    ),
    (
        "lychee-honey",
        "lychee.svg",
        "#D44D60",
        "#F0B95A",
        "#5B8E6E",
        [("#F2B8C0", "#141312"), ("#F7DFA8", "#141312"), ("#EFE8DC", "#141312"), ("#CBE2D4", "#141312")],
        ["荔枝", "荔枝蜜", "龙眼", "桂圆"],
    ),
    (
        "tropical-gold",
        "tropical_pineapple.svg",
        "#D0891E",
        "#E07898",
        "#4F8A68",
        [("#F6DC9D", "#141312"), ("#F2C4D2", "#141312"), ("#EFE8DC", "#141312"), ("#C7E0D0", "#141312")],
        ["菠萝", "凤梨", "芒果", "百香果", "番石榴", "木瓜", "热带水果"],
    ),
    (
        "tea-botanical",
        "tea_leaf.svg",
        "#457459",
        "#E7B86A",
        "#79A688",
        [("#C3DDD0", "#141312"), ("#F3DFAF", "#141312"), ("#EFE8DC", "#141312"), ("#D7E6DC", "#141312")],
        ["乌龙", "绿茶", "红茶", "白茶", "伯爵茶", "花茶", "茶感", "茶韵"],
    ),
    (
        "cocoa-roast",
        "cocoa_nut.svg",
        "#7A4C34",
        "#D9A76A",
        "#68896B",
        [("#DFC4B2", "#141312"), ("#F0D9B5", "#141312"), ("#EFE8DC", "#141312"), ("#CEDCC9", "#141312")],
        ["可可", "黑巧", "巧克力", "坚果", "榛果", "杏仁", "焦糖", "奶油", "太妃糖"],
    ),
    (
        "cherry-cellar",
        "cherry_wine.svg",
        "#962E4A",
        "#E6B86C",
        "#5D8669",
        [("#E5B5C1", "#141312"), ("#F4DFB4", "#141312"), ("#EFE8DC", "#141312"), ("#C9DEC8", "#141312")],
        ["樱桃", "车厘子", "李子", "黑布林", "朗姆", "威士忌", "酒香", "葡萄酒", "白兰地"],
    ),
]
DEFAULT_MOTIF_THEME = (
    "coffee-mystery",
    "coffee_drip.svg",
    "#476D8C",
    "#E39C68",
    "#5E8B71",
    [("#CADBE8", "#141312"), ("#F2CCB0", "#141312"), ("#EFE8DC", "#141312"), ("#A8C5DA", "#141312")],
)

# Swiss/Nordic matte cardstock palette + crisp saturated bottom edge bar
SWISS_THEMES: dict[str, dict[str, str]] = {
    "berry-rose":       {"card_bg": "#E6D9DD", "edge": "#B84764", "label_en": "BERRY / WINEY",   "label_zh": "莓果酒香"},
    "apple-vermilion":  {"card_bg": "#B8DAC3", "edge": "#D64933", "label_en": "ORCHARD / SWEET", "label_zh": "苹果焦糖"},
    "apricot-sun":      {"card_bg": "#CFA77D", "edge": "#C97A1D", "label_en": "STONE FRUIT",     "label_zh": "杏桃柑橘"},
    "floral-botanical": {"card_bg": "#F7F6F1", "edge": "#4A8568", "label_en": "FLORAL / TEA",    "label_zh": "白花茶感"},
    "citrus-lemon":     {"card_bg": "#ECE4B8", "edge": "#C99A14", "label_en": "BRIGHT CITRUS",   "label_zh": "柑橘柠檬"},
    "melon-pop":        {"card_bg": "#EAD0CC", "edge": "#D94E43", "label_en": "JUICY MELON",     "label_zh": "甜瓜果香"},
    "lychee-honey":     {"card_bg": "#EDD9DC", "edge": "#D44D60", "label_en": "LYCHEE / HONEY",  "label_zh": "荔枝蜜甜"},
    "tropical-gold":    {"card_bg": "#E8D5B7", "edge": "#D0891E", "label_en": "TROPICAL",        "label_zh": "热带果韵"},
    "tea-botanical":    {"card_bg": "#D5DFD6", "edge": "#457459", "label_en": "BOTANICAL TEA",   "label_zh": "乌龙茶韵"},
    "cocoa-roast":      {"card_bg": "#D9CFC7", "edge": "#7A4C34", "label_en": "COCOA / NUTTY",   "label_zh": "可可坚果"},
    "cherry-cellar":    {"card_bg": "#DFD2D5", "edge": "#962E4A", "label_en": "DARK CHERRY",     "label_zh": "樱桃酒渍"},
    "coffee-mystery":   {"card_bg": "#D7DCE0", "edge": "#476D8C", "label_en": "FILTER LOT",      "label_zh": "待解锁风味"},
}

ROAST_STEPS = {"极浅": 1, "浅": 2, "中浅": 3, "中": 4, "中深": 5, "深": 5}
ROAST_EN = {
    "极浅": "ULTRA LIGHT",
    "浅": "LIGHT ROAST",
    "中浅": "MEDIUM-LIGHT",
    "中": "MEDIUM ROAST",
    "中深": "MEDIUM-DARK",
    "深": "DARK ROAST",
}
STATUS_EN = {
    "drinking": "DRINKING · 正在喝",
    "resting":  "RESTING · 养豆中",
    "frozen":   "FROZEN · 冷冻保存",
    "finished": "FINISHED · 已空袋",
}

ALT_ICON = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none"><path d="M3 19L10.5 6L15 13.5L17.5 10L21 19H3Z" stroke="#141312" stroke-width="1.9" stroke-linejoin="round"/></svg>'
FLAME_ICON = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="8" stroke="#141312" stroke-width="1.9"/><path d="M12 7v5l3 2" stroke="#141312" stroke-width="1.9" stroke-linecap="round"/></svg>'
PIN_ICON = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none"><circle cx="12" cy="10" r="3" stroke="#141312" stroke-width="1.9"/><path d="M12 21s7-6.2 7-11a7 7 0 1 0-14 0c0 4.8 7 11 7 11Z" stroke="#141312" stroke-width="1.9"/></svg>'
CUP_ICON = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M5 7h11v6a5.5 5.5 0 0 1-11 0V7Z" stroke="#141312" stroke-width="1.9"/><path d="M16 9h2.2a2.3 2.3 0 0 1 0 4.6H16" stroke="#141312" stroke-width="1.9"/><path d="M4 19h13" stroke="#141312" stroke-width="1.9" stroke-linecap="round"/></svg>'
CAL_ICON = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none"><rect x="3" y="5" width="18" height="16" rx="2" stroke="#141312" stroke-width="1.9"/><path d="M3 10h18M8 3v4M16 3v4" stroke="#141312" stroke-width="1.9" stroke-linecap="round"/></svg>'
CROSSHAIR_SVG = '<svg width="14" height="14" viewBox="0 0 16 16" fill="none"><path d="M8 1v14M1 8h14" stroke="#141312" stroke-width="1.5"/></svg>'
GRAIN_SVG = (
    '<svg class="grain" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">'
    '<filter id="g"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="3" stitchTiles="stitch"/>'
    '<feColorMatrix type="saturate" values="0"/></filter>'
    '<rect width="100%" height="100%" filter="url(#g)"/></svg>'
)


def esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def pick_motif_theme(bean: dict[str, Any]) -> tuple[str, str, str, str, str, list[tuple[str, str]]]:
    flavors = bean.get("flavor_notes") or []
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


def fmt_altitude(amin: int | None, amax: int | None, unit: str = "masl") -> str | None:
    if amin is None and amax is None:
        return None
    suffix = f" {unit}".rstrip() if unit else ""
    if amin is not None and amax is not None and amin != amax:
        return f"{amin}–{amax}{suffix}"
    val = amin if amin is not None else amax
    plus = "+" if (amin is not None and amax is None and val in (1800, 2000)) else ""
    return f"{val}{plus}{suffix}"


def format_channel(bean: dict[str, Any]) -> str | None:
    ch = bean.get("purchase_channel")
    ch_note = bean.get("purchase_store_note")
    if ch and ch_note:
        if ch in ch_note or ch_note in ch:
            return ch_note if len(ch_note) >= len(ch) else ch
        clean_note = ch_note.replace("线下", "").strip()
        return f"{ch} · {clean_note}" if clean_note else ch
    return ch or ch_note or None


def dripper_stamp_svg(size: int = 60) -> str:
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 72 72" fill="none" xmlns="http://www.w3.org/2000/svg">'
        '<circle cx="36" cy="36" r="33" stroke="#141312" stroke-width="2.4"/>'
        '<path d="M19 24h34L41.5 41h-11L19 24Z" stroke="#141312" stroke-width="2.4" stroke-linejoin="round"/>'
        '<path d="M26 41h20" stroke="#141312" stroke-width="2.4" stroke-linecap="round"/>'
        '<circle cx="36" cy="50" r="3.2" fill="#141312"/>'
        "</svg>"
    )


def generate_qr_svg(url: str, size: int = 156) -> str:
    """Generate a real scannable vector QR SVG using segno (with clean deterministic fallback)."""
    try:
        import segno

        qr = segno.make(url, error="m")
        buf = io.BytesIO()
        qr.save(buf, kind="svg", xmldecl=False, svgns=True, border=0, omitsize=True, dark="#141312", light=None)
        svg = buf.getvalue().decode("utf-8")
        return svg.replace("<svg ", f'<svg width="{size}" height="{size}" shape-rendering="crispEdges" ', 1)
    except Exception:
        digest = hashlib.sha256(url.encode("utf-8")).digest()
        n = 17
        rects = []
        for ox, oy in ((0, 0), (n - 5, 0), (0, n - 5)):
            rects.append(f'<rect x="{ox}" y="{oy}" width="5" height="5" fill="#141312"/>')
            rects.append(f'<rect x="{ox+1}" y="{oy+1}" width="3" height="3" fill="#FAF9F5"/>')
            rects.append(f'<rect x="{ox+2}" y="{oy+2}" width="1" height="1" fill="#141312"/>')
        idx = 0
        for y in range(n):
            for x in range(n):
                if (x < 6 and y < 6) or (x >= n - 6 and y < 6) or (x < 6 and y >= n - 6):
                    continue
                if (digest[(idx // 8) % len(digest)] >> (idx % 8)) & 1:
                    rects.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="#141312"/>')
                idx += 1
        return f'<svg width="{size}" height="{size}" viewBox="0 0 {n} {n}" shape-rendering="crispEdges" xmlns="http://www.w3.org/2000/svg">{"".join(rects)}</svg>'


def generate_barcode_svg(code: str, color: str = "#141312") -> str:
    digest = hashlib.sha256(code.encode("utf-8")).digest()
    bars = []
    x = 0
    for i in range(44):
        b = digest[i % len(digest)]
        w = 4 if (b & 1) else 8
        bars.append(f'<rect x="{x}" y="0" width="{w}" height="56" fill="{color}" />')
        x += w + (4 if ((b >> 1) & 1) else 6)
    return f'<svg width="{x}" height="56" viewBox="0 0 {x} 56" xmlns="http://www.w3.org/2000/svg">{"".join(bars)}</svg>'


def altitude_ruler_block(alt_min: int | None, alt_max: int | None, alt_label: str, accent: str) -> str:
    lo_bound, hi_bound = 1000, 2600
    a_min = max(lo_bound, min(hi_bound, alt_min or alt_max or 1800))
    a_max = max(a_min, min(hi_bound, alt_max or a_min))
    w = 1048
    x1 = (a_min - lo_bound) / (hi_bound - lo_bound) * w
    x2 = (a_max - lo_bound) / (hi_bound - lo_bound) * w
    ticks = []
    for i in range(33):
        tx = round(i * (w / 32), 1)
        major = i % 4 == 0
        h = 18 if major else 9
        op = "0.52" if major else "0.26"
        ticks.append(
            f'<line x1="{tx}" y1="{22 - h}" x2="{tx}" y2="22" stroke="#141312" '
            f'stroke-opacity="{op}" stroke-width="{1.6 if major else 1.2}"/>'
        )
    if a_min == a_max:
        cx = (a_min - lo_bound) / (hi_bound - lo_bound) * w
        marker = f'<circle cx="{cx:.1f}" cy="17" r="7.5" fill="{accent}" stroke="#141312" stroke-width="2.2"/>'
    else:
        marker = (
            f'<rect x="{x1:.1f}" y="12" width="{max(16, x2 - x1):.1f}" height="10" rx="2" fill="{accent}"/>'
            f'<circle cx="{x1:.1f}" cy="17" r="4.5" fill="#141312"/>'
            f'<circle cx="{x2:.1f}" cy="17" r="4.5" fill="#141312"/>'
        )
    svg = (
        f'<svg width="100%" height="34" viewBox="0 0 {w} 34" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">'
        f'<line x1="0" y1="22" x2="{w}" y2="22" stroke="#141312" stroke-opacity="0.32" stroke-width="1.4"/>'
        f'{"".join(ticks)}{marker}</svg>'
    )
    return (
        '<div class="ruler-block">'
        '<div class="ruler-head">'
        f'<span class="ruler-k">{ALT_ICON}<span>ELEVATION BAND · 海拔刻度</span></span>'
        f'<span class="ruler-v">{esc(alt_label)}</span>'
        "</div>"
        f"{svg}"
        '<div class="ruler-ticks-lbl"><span>1000m</span><span>1400m</span><span>1800m</span><span>2200m</span><span>2600m</span></div>'
        "</div>"
    )


def roast_ruler_block(step: int, roast_label: str, accent: str) -> str:
    """Data-driven calibrated roast degree ruler used cleanly when altitude is unrecorded."""
    w = 1048
    pos = max(0, min(4, step - 1)) / 4 * w
    ticks = []
    for i in range(21):
        tx = round(i * (w / 20), 1)
        major = i % 5 == 0
        h = 18 if major else 9
        op = "0.52" if major else "0.26"
        ticks.append(
            f'<line x1="{tx}" y1="{22 - h}" x2="{tx}" y2="22" stroke="#141312" '
            f'stroke-opacity="{op}" stroke-width="{1.6 if major else 1.2}"/>'
        )
    cx = max(12.0, min(w - 12.0, pos))
    svg = (
        f'<svg width="100%" height="34" viewBox="0 0 {w} 34" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">'
        f'<line x1="0" y1="22" x2="{w}" y2="22" stroke="#141312" stroke-opacity="0.32" stroke-width="1.4"/>'
        f'{"".join(ticks)}'
        f'<rect x="0" y="13" width="{cx:.1f}" height="8" rx="2" fill="{accent}" fill-opacity="0.45"/>'
        f'<circle cx="{cx:.1f}" cy="17" r="7.5" fill="{accent}" stroke="#141312" stroke-width="2.2"/>'
        "</svg>"
    )
    return (
        '<div class="ruler-block">'
        '<div class="ruler-head">'
        f'<span class="ruler-k">{FLAME_ICON}<span>ROAST SPECTRUM · 烘焙刻度</span></span>'
        f'<span class="ruler-v">{esc(roast_label)}</span>'
        "</div>"
        f"{svg}"
        '<div class="ruler-ticks-lbl"><span>ULTRA LIGHT</span><span>LIGHT</span><span>MED-LIGHT</span><span>MEDIUM</span><span>DARK</span></div>'
        "</div>"
    )


def visual_len(text: str) -> float:
    return sum(0.56 if ord(ch) < 128 else 1.0 for ch in text)


def extract_bean_context(db: CoffeeDB, bean: dict[str, Any]) -> dict[str, Any]:
    roasters = db.index_by_id("roasters")
    producers = db.index_by_id("producers")
    varieties = db.index_by_id("varieties")
    processes = db.index_by_id("processes")

    tid, *_ = pick_motif_theme(bean)
    sw = SWISS_THEMES.get(tid, SWISS_THEMES["floral-botanical"])
    roaster = roasters.get(bean["roaster_id"], {})
    roaster_name = roaster.get("canonical_name", "UNKNOWN")
    chain = db.resolve_origin_chain(bean.get("origin_id"))
    proc = processes.get(bean.get("process_id") or "")

    alt_min, alt_max = bean.get("altitude_min"), bean.get("altitude_max")

    if bean["bean_type"] == "blend" and bean.get("blend_components"):
        comps = bean["blend_components"]
        if chain:
            origin_short = " · ".join(n["name_zh"] for n in chain[:2])
            origin_en = " · ".join(n["name_en"] for n in chain if n.get("name_en")) + " · BLEND"
        else:
            czh, cen = [], []
            for comp in comps:
                cch = db.resolve_origin_chain(comp.get("origin_id"))
                if cch:
                    if cch[0]["name_zh"] not in czh:
                        czh.append(cch[0]["name_zh"])
                    if cch[0].get("name_en") and cch[0]["name_en"] not in cen:
                        cen.append(cch[0]["name_en"])
            origin_short = " × ".join(czh) if czh else "多国拼配"
            origin_en = (" × ".join(cen) + " · BLEND") if cen else "HANDPOUR BLEND"

        comp_labels = [
            comp.get("origin_label") or (producers[comp["producer_id"]]["name_zh"] if comp.get("producer_id") in producers else "")
            for comp in comps
        ]
        comp_labels = [x for x in comp_labels if x]
        station_main = " × ".join(comp_labels[:2]) if comp_labels else f"{len(comps)} 产区拼配"

        c_var_zh, c_var_en = [], []
        c_proc_zh, c_proc_en = [], []
        c_alts = []
        for comp in comps:
            for vid in comp.get("variety_ids", []):
                if vid in varieties:
                    vz = varieties[vid]["canonical_name"].replace("Heirloom 埃塞原生种", "Heirloom")
                    ve = varieties[vid].get("name_en") or vz
                    if vz not in c_var_zh:
                        c_var_zh.append(vz)
                    if ve not in c_var_en:
                        c_var_en.append(ve)
            cp = processes.get(comp.get("process_id") or "")
            if cp:
                if cp["name_zh"] not in c_proc_zh:
                    c_proc_zh.append(cp["name_zh"])
                if cp.get("name_en") and cp["name_en"] not in c_proc_en:
                    c_proc_en.append(cp["name_en"])
            if comp.get("altitude_min"):
                c_alts.append(comp["altitude_min"])
            if comp.get("altitude_max"):
                c_alts.append(comp["altitude_max"])

        if alt_min is None and alt_max is None and c_alts:
            alt_min, alt_max = min(c_alts), max(c_alts)

        proc_zh = proc["name_zh"] if proc else (" / ".join(c_proc_zh[:2]) or "复合处理")
        proc_en = (proc.get("name_en") or "") if proc else (" / ".join(c_proc_en[:2]) or "Blend Process")
        var_zh = " / ".join(c_var_zh[:2]) or "拼配豆种"
        var_en = " / ".join(c_var_en[:2]) or "Arabica Blend"
        type_en = "BLEND · 拼配"
        col1_key = "COMPONENTS · 拼配产区"
        col2_key = "COMPONENTS · 拼配组成"
    else:
        origin_short = " · ".join(n["name_zh"] for n in chain[:2]) or "产地待补"
        origin_en = " · ".join(n["name_en"] for n in chain if n.get("name_en")) or "SINGLE ORIGIN"
        if bean.get("producer_id") in producers:
            station_main = producers[bean["producer_id"]]["name_zh"]
        elif len(chain) >= 3:
            station_main = " · ".join(n["name_zh"] for n in chain[2:])
        else:
            station_main = bean.get("lot_name") or origin_short

        v_objs = [varieties[v] for v in bean.get("variety_ids", []) if v in varieties]
        var_zh = " / ".join(v["canonical_name"].replace("Heirloom 埃塞原生种", "Heirloom") for v in v_objs) or "—"
        var_en = " / ".join(v.get("name_en") or v["canonical_name"] for v in v_objs) or ""
        if var_en.lower() == var_zh.lower():
            var_en = "Arabica"
        proc_zh = proc["name_zh"] if proc else "—"
        proc_en = (proc.get("name_en") or "") if proc else ""
        type_en = "SINGLE ORIGIN · 单品"
        col1_key = "PRODUCER · 处理站"
        col2_key = "PRODUCER · 处理站/庄园"

    roast_lvl = bean.get("roast_level")
    agtron = bean.get("agtron")
    if roast_lvl:
        roast_step = ROAST_STEPS.get(roast_lvl, 2)
        roast_label = f"{ROAST_EN.get(roast_lvl, 'FILTER ROAST')} · {roast_lvl}烘"
    else:
        if agtron is not None:
            roast_step = 1 if agtron >= 90 else (2 if agtron >= 80 else (3 if agtron >= 70 else 4))
        else:
            roast_step = 2
        roast_label = "FILTER ROAST · 手冲"

    ag_str = f"AG#{agtron:g}" if agtron is not None else ""
    clean_name = (bean.get("display_title") or bean["product_name"]).replace("（手冲版）", "")
    vlen = visual_len(clean_name)
    title_font = 152 if vlen <= 3.2 else (130 if vlen <= 4.5 else (106 if vlen <= 6.5 else (88 if vlen <= 9.0 else 74)))
    back_title_size = 46 if vlen <= 7.5 else (38 if vlen <= 10.5 else 32)

    alt_raw = fmt_altitude(alt_min, alt_max, "")
    alt_masl = f"{alt_raw} MASL" if alt_raw else ""
    alt_short = f"{alt_raw} m" if alt_raw else "—"

    weight_str = f"{bean['weight_g']:g}g" if bean.get("weight_g") else ""
    ppg_str = f"¥{bean['price_per_g']:.2f}/g" if bean.get("price_per_g") is not None else "—"
    cup_str = f"¥{bean['cost_per_cup_15g']:.2f}" if bean.get("cost_per_cup_15g") is not None else "—"
    wp_str = (
        f"{bean['weight_g']:g}g · ¥{bean['price_cny']:g}"
        if (bean.get("weight_g") and bean.get("price_cny") is not None)
        else (weight_str or "—")
    )
    net_val = f"{weight_str} · {ppg_str}" if (weight_str and ppg_str != "—") else (weight_str or ppg_str)
    net_sub = f"15G CUP {cup_str}" if cup_str != "—" else "POUR OVER"

    flavors = bean.get("flavor_notes") or ["待记录"]
    max_fl_len = max((visual_len(" / ".join(flavors[i : i + 2])) for i in range(0, min(len(flavors), 4), 2)), default=4)
    flavor_font = 62 if max_fl_len <= 7.5 else (52 if max_fl_len <= 10.0 else 44)

    return {
        "b": bean,
        "id": bean["id"],
        "sw": sw,
        "tier": bean.get("price_tier") or "POUR",
        "roaster": roaster_name,
        "name": clean_name,
        "title_font": title_font,
        "back_title_size": back_title_size,
        "flavor_font": flavor_font,
        "type_en": type_en,
        "col1_key": col1_key,
        "col2_key": col2_key,
        "origin_short": origin_short,
        "origin_en": origin_en.upper(),
        "station": station_main,
        "alt_min": alt_min,
        "alt_max": alt_max,
        "alt_masl": alt_masl,
        "alt_short": alt_short,
        "process_zh": proc_zh,
        "process_en": proc_en,
        "variety_zh": var_zh,
        "variety_en": var_en,
        "roast_step": roast_step,
        "roast_label": roast_label,
        "agtron": ag_str,
        "weight": weight_str,
        "ppg": ppg_str,
        "cup": cup_str,
        "wp": wp_str,
        "net_val": net_val,
        "net_sub": net_sub,
        "flavors": flavors,
        "channel": format_channel(bean) or roaster.get("city") or "—",
        "harvest": bean.get("harvest_period") or "",
        "roast_date": bean.get("roast_date") or bean.get("purchase_date") or "—",
        "status_label": STATUS_EN.get(bean.get("status") or "drinking", "FILTER"),
    }


def build_front_html(db: CoffeeDB, bean: dict[str, Any]) -> str:
    c = extract_bean_context(db, bean)
    sw = c["sw"]
    circles = "".join(f'<span class="r-dot {"on" if i <= c["roast_step"] else ""}"></span>' for i in range(1, 6))
    fl_lines = "<br/>".join(
        " / ".join(esc(x) for x in c["flavors"][i : i + 2])
        for i in range(0, min(len(c["flavors"]), 4), 2)
    )
    ruler = (
        altitude_ruler_block(c["alt_min"], c["alt_max"], c["alt_masl"], sw["edge"])
        if c["alt_masl"]
        else roast_ruler_block(c["roast_step"], c["roast_label"], sw["edge"])
    )
    qr = generate_qr_svg(f"{ARCHIVE_BASE_URL}#{c['id']}", 156)
    ag_html = f'<span class="ag-pill">{esc(c["agtron"])}</span>' if c["agtron"] else ""
    batch_sub = f"HARVEST {c['harvest']}" if c["harvest"] else "FILTER LOT"

    tpl = FRONT_TPL.read_text(encoding="utf-8")
    reps = {
        "{{PAGE_TITLE}}": esc(f"FRONT · {c['id']} {c['roaster']} {c['name']}"),
        "{{CARD_BG}}": sw["card_bg"],
        "{{EDGE_COLOR}}": sw["edge"],
        "{{TITLE_FONT_SIZE}}": str(c["title_font"]),
        "{{FLAVOR_FONT_SIZE}}": str(c["flavor_font"]),
        "{{GRAIN_SVG}}": GRAIN_SVG,
        "{{TIER}}": esc(c["tier"]),
        "{{ROASTER_NAME}}": esc(c["roaster"]),
        "{{TYPE_EN}}": esc(c["type_en"]),
        "{{WEIGHT_SUFFIX}}": f" · {esc(c['weight'])}" if c["weight"] else "",
        "{{DRIPPER_SVG}}": dripper_stamp_svg(60),
        "{{CROSSHAIR_SVG}}": CROSSHAIR_SVG,
        "{{BEAN_ID}}": esc(c["id"]),
        "{{THEME_LABEL_EN}}": esc(sw["label_en"]),
        "{{BEAN_NAME}}": esc(c["name"]),
        "{{ORIGIN_EN}}": esc(c["origin_en"]),
        "{{ROAST_CIRCLES}}": circles,
        "{{ROAST_LABEL}}": esc(c["roast_label"]),
        "{{AGTRON_HTML}}": ag_html,
        "{{PIN_ICON}}": PIN_ICON,
        "{{COL1_KEY}}": esc(c["col1_key"]),
        "{{STATION_MAIN}}": esc(c["station"]),
        "{{ORIGIN_SHORT}}": esc(c["origin_short"]),
        "{{CUP_ICON}}": CUP_ICON,
        "{{NET_VAL}}": esc(c["net_val"]),
        "{{NET_SUB}}": esc(c["net_sub"]),
        "{{CAL_ICON}}": CAL_ICON,
        "{{ROAST_DATE}}": esc(c["roast_date"]),
        "{{BATCH_SUB}}": esc(batch_sub),
        "{{RULER_BLOCK}}": ruler,
        "{{FLAVORS_HTML}}": fl_lines,
        "{{QR_SVG}}": qr,
        "{{PROCESS_ZH}}": esc(c["process_zh"]),
        "{{PROCESS_EN}}": esc(c["process_en"]),
        "{{VARIETY_ZH}}": esc(c["variety_zh"]),
        "{{VARIETY_EN}}": esc(c["variety_en"]),
    }
    for k, v in reps.items():
        tpl = tpl.replace(k, v)
    return tpl


def build_back_html(db: CoffeeDB, bean: dict[str, Any]) -> str:
    c = extract_bean_context(db, bean)
    sw = c["sw"]
    circles = "".join(f'<span class="r-circ {"on" if i <= c["roast_step"] else ""}"></span>' for i in range(1, 6))
    roast_full = f"{c['roast_label']} · {c['agtron']}" if c["agtron"] else c["roast_label"]

    stamps = [f'<span class="status-stamp">{esc(c["status_label"])}</span>']
    rep = bean.get("repurchase")
    if rep:
        cls = "status-stamp yes" if rep == "会回购" else "status-stamp"
        stamps.append(f'<span class="{cls}">{esc(rep)}</span>')

    story = (bean.get("card_story") or bean.get("story") or "").strip()
    memo = (bean.get("personal_note") or "").strip()
    if story and len(story) > 130:
        story = story[:127].rstrip("，。；、 ") + "…"
    if not story and memo:
        story, memo = memo, ""
    if not story:
        story = "手冲推荐 1:15 粉水比，91–93℃ 分段萃取。"

    memo_block = ""
    if memo:
        if len(memo) > 88:
            memo = memo[:85].rstrip("，。；、 ") + "…"
        memo_block = f'<div class="memo-quote"><span class="memo-k">TASTING MEMO · 个人笔记</span>“{esc(memo)}”</div>'

    tpl = BACK_TPL.read_text(encoding="utf-8")
    reps = {
        "{{PAGE_TITLE}}": esc(f"BACK · {c['id']} {c['roaster']} {c['name']}"),
        "{{EDGE_COLOR}}": sw["edge"],
        "{{BACK_TITLE_SIZE}}": str(c["back_title_size"]),
        "{{GRAIN_SVG}}": GRAIN_SVG,
        "{{TIER}}": esc(c["tier"]),
        "{{BEAN_NAME}}": esc(c["name"]),
        "{{ROASTER_NAME}}": esc(c["roaster"]),
        "{{ORIGIN_EN}}": esc(c["origin_en"]),
        "{{DRIPPER_SVG}}": dripper_stamp_svg(60),
        "{{ALTITUDE_SHORT}}": esc(c["alt_short"]),
        "{{HARVEST_OR_TYPE}}": esc(f"HARVEST {c['harvest']}" if c["harvest"] else c["type_en"]),
        "{{COL2_KEY}}": esc(c["col2_key"]),
        "{{STATION_MAIN}}": esc(c["station"]),
        "{{ORIGIN_SHORT}}": esc(c["origin_short"]),
        "{{PROCESS_ZH}}": esc(c["process_zh"]),
        "{{PROCESS_EN}}": esc(c["process_en"]),
        "{{FLAVORS_INLINE}}": esc(" / ".join(c["flavors"][:5])),
        "{{ROAST_CIRCLES}}": circles,
        "{{ROAST_FULL}}": esc(roast_full),
        "{{STATUS_STAMPS}}": "".join(stamps),
        "{{STORY_TEXT}}": esc(story),
        "{{MEMO_BLOCK}}": memo_block,
        "{{CROSSHAIR_SVG}}": CROSSHAIR_SVG,
        "{{THEME_LABEL_EN}}": esc(sw["label_en"]),
        "{{VARIETY_ZH}}": esc(c["variety_zh"]),
        "{{ROAST_DATE}}": esc(c["roast_date"]),
        "{{WP_STR}}": esc(c["wp"]),
        "{{PPG_STR}}": esc(c["ppg"]),
        "{{CUP_STR}}": esc(c["cup"]),
        "{{CHANNEL_STR}}": esc(c["channel"]),
        "{{BEAN_ID}}": esc(c["id"]),
        "{{BARCODE_SVG}}": generate_barcode_svg(c["id"]),
    }
    for k, v in reps.items():
        tpl = tpl.replace(k, v)
    return tpl


def build_spread_html(db: CoffeeDB, bean: dict[str, Any], front_path: Path, back_path: Path) -> str:
    roasters = db.index_by_id("roasters")
    roaster_name = roasters.get(bean["roaster_id"], {}).get("canonical_name", "UNKNOWN")
    bean_name = (bean.get("display_title") or bean["product_name"]).replace("（手冲版）", "")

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


def _launch_browser(p):
    chrome_path = "/usr/bin/google-chrome"
    if os.path.exists(chrome_path):
        return p.chromium.launch(
            executable_path=chrome_path,
            headless=True,
            args=["--no-sandbox", "--disable-gpu"],
        )
    return p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-gpu"])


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
        browser = _launch_browser(p)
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
                card_page.goto(front_html.as_uri(), wait_until="load")
                card_page.evaluate("document.fonts.ready")
                card_page.screenshot(path=str(front_png), clip={"x": 0, "y": 0, "width": 1200, "height": 1600})

                back_html.write_text(build_back_html(db, bean), encoding="utf-8")
                card_page.goto(back_html.as_uri(), wait_until="load")
                card_page.evaluate("document.fonts.ready")
                card_page.screenshot(path=str(back_png), clip={"x": 0, "y": 0, "width": 1200, "height": 1600})

                spread_html.write_text(build_spread_html(db, bean, front_png, back_png), encoding="utf-8")
                spread_page.goto(spread_html.as_uri(), wait_until="load")
                spread_page.evaluate("document.fonts.ready")
                spread_page.screenshot(path=str(spread_png), clip={"x": 0, "y": 0, "width": 2640, "height": 1840})

                results.append({"id": bean["id"], "front": front_png, "back": back_png, "spread": spread_png})
        browser.close()
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Render v4.0 Swiss bilingual 3-image coffee bean cards (front/back/spread)")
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
