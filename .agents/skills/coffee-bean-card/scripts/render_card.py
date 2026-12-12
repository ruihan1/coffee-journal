#!/usr/bin/env python3
"""Render deterministic 3:4 (1200x1600px) vintage-ticket coffee bean cards to PNG.

Uses the local HTML template + headless Google Chrome via Playwright so typography,
paper texture, and layout are 100% consistent offline.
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
TEMPLATE_PATH = SKILL_ROOT / "assets" / "templates" / "vintage-ticket-3x4.html"
sys.path.insert(0, str(SCRIPT_DIR))

from db_ops import CoffeeDB, DEFAULT_DATA_ROOT, PRICE_TIER_META  # noqa: E402

FLAVOR_THEMES = [
    (
        "melon-vermilion",
        "#BD4B3D",
        "#F6E5E2",
        ["西瓜", "哈密瓜"],
    ),
    (
        "berry-burgundy",
        "#8F3443",
        "#F4E4E6",
        ["玫瑰", "草莓", "覆盆子", "蔓越莓", "红莓", "红酒", "黑话梅", "黑色水果", "石榴", "葡萄"],
    ),
    (
        "apricot-terracotta",
        "#B8562E",
        "#F6E8DF",
        ["水蜜桃", "白桃", "杏桃", "桃子", "蜜桃", "甜橙", "柑橘", "沙糖橘", "红西柚", "佛手柑"],
    ),
    (
        "floral-sage",
        "#46695B",
        "#E3ECE8",
        ["茉莉", "玉兰", "白花", "花香", "细腻花朵", "青苹果", "青柠", "柠檬"],
    ),
    (
        "amber-roast",
        "#945B2A",
        "#F3E9DC",
        ["苹果", "栗子", "红糖", "红豆沙", "黄糖", "焦糖", "蜂蜜", "巧克力", "可可", "香料", "红茶"],
    ),
]
DEFAULT_THEME = ("classic-espresso", "#5C4332", "#ECE5DB")


def pick_theme(bean: dict[str, Any]) -> tuple[str, str, str]:
    joined = " ".join(bean.get("flavor_notes") or [])
    for name, accent, soft, keywords in FLAVOR_THEMES:
        if any(kw in joined for kw in keywords):
            return name, accent, soft
    return DEFAULT_THEME


def esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def generate_barcode_svg(code: str, color: str = "#2E251F") -> str:
    """Deterministic vintage ticket barcode SVG generated from bean ID."""
    digest = hashlib.sha256(code.encode("utf-8")).digest()
    bars = []
    x = 0
    for i in range(44):
        b = digest[i % len(digest)]
        w = 2 if (b & 1) else 4
        if i % 7 == 0:
            w = 5
        bars.append(f'<rect x="{x}" y="0" width="{w}" height="42" fill="{color}" />')
        gap = 2 if ((b >> 1) & 1) else 3
        x += w + gap
    return f'<svg width="{x}" height="42" viewBox="0 0 {x} 42" xmlns="http://www.w3.org/2000/svg">{"".join(bars)}</svg>'


def fmt_altitude(amin: int | None, amax: int | None) -> str | None:
    if amin is None and amax is None:
        return None
    if amin is not None and amax is not None and amin != amax:
        return f"{amin}–{amax}m"
    val = amin if amin is not None else amax
    return f"{val}m+" if (amin is not None and amax is None and val in (1800, 2000)) else f"{val}m"


def build_card_html(db: CoffeeDB, bean: dict[str, Any]) -> str:
    roasters = db.index_by_id("roasters")
    producers = db.index_by_id("producers")
    varieties = db.index_by_id("varieties")
    processes = db.index_by_id("processes")

    _, accent, accent_soft = pick_theme(bean)
    roaster = roasters.get(bean["roaster_id"], {})
    roaster_name = roaster.get("canonical_name", "UNKNOWN ROASTER")
    roaster_city = roaster.get("city")
    roaster_sub_html = (
        f'<span class="eyebrow-sep">/</span><span class="eyebrow-sub">{esc(roaster_city)}</span>'
        if roaster_city
        else ""
    )

    title = bean.get("display_title") or bean["product_name"]
    title_size = 70 if len(title) <= 7 else (58 if len(title) <= 11 else 48)

    # Origin line
    origin_chain = db.resolve_origin_chain(bean.get("origin_id"))
    if bean["bean_type"] == "blend":
        if origin_chain:
            origin_zh = " · ".join(n["name_zh"] for n in origin_chain) + " · 单国拼配"
            origin_en = " · ".join(n["name_en"] for n in origin_chain if n.get("name_en")) + " · BLEND"
        else:
            comp_countries = []
            for c in bean.get("blend_components", []):
                ch = db.resolve_origin_chain(c.get("origin_id"))
                lbl = ch[0]["name_zh"] if ch else (c.get("origin_label") or "")
                if lbl and lbl not in comp_countries:
                    comp_countries.append(lbl)
            origin_zh = " × ".join(comp_countries) + " 手冲拼配" if comp_countries else "手冲拼配"
            origin_en = "MULTI-ORIGIN POUR-OVER BLEND"
    else:
        origin_zh = " · ".join(n["name_zh"] for n in origin_chain) or "产地待补"
        origin_en = " · ".join(n["name_en"] for n in origin_chain if n.get("name_en"))

    origin_en_html = f'<div class="origin-en">{esc(origin_en)}</div>' if origin_en else ""

    # Stamp (Roast level + Agtron or Rating)
    roast_lvl = bean.get("roast_level")
    agtron = bean.get("agtron")
    if roast_lvl or agtron is not None:
        main_txt = f"{roast_lvl}烘" if roast_lvl and not roast_lvl.endswith("烘") else (roast_lvl or "ROAST")
        sub_txt = f"AG #{agtron:g}" if agtron is not None else "POUR-OVER"
        stamp_html = (
            '<div class="stamp-box">'
            '<div class="stamp-kicker">ROAST PROFILE</div>'
            f'<div class="stamp-main">{esc(main_txt)}</div>'
            f'<div class="stamp-sub">{esc(sub_txt)}</div>'
            "</div>"
        )
    else:
        stamp_html = ""

    # Process short tag
    proc = processes.get(bean.get("process_id") or "")
    proc_name = proc["name_zh"] if proc else ("多工艺拼配" if bean["bean_type"] == "blend" else "")
    process_short_tag = f"PROCESS · {proc_name}" if proc_name else ""

    # Flavors
    flavors = bean.get("flavor_notes") or []
    if flavors:
        flavor_pills_html = "".join(f'<span class="flavor-pill">{esc(f)}</span>' for f in flavors)
    else:
        flavor_pills_html = '<span class="flavor-empty">风味描述待补充 · 欢迎喝后记录</span>'

    mouthfeel = bean.get("mouthfeel_notes") or []
    mouthfeel_html = (
        f'<div class="mouthfeel-row"><strong>MOUTHFEEL / 质感</strong>{" · ".join(esc(m) for m in mouthfeel)}</div>'
        if mouthfeel
        else ""
    )

    # Adaptive Spec Section
    spec_cols = 3
    spec_val_size = 22
    if bean["bean_type"] == "blend" and bean.get("blend_components"):
        rows_html = []
        for idx, comp in enumerate(bean["blend_components"], 1):
            lbl = comp.get("origin_label") or db.format_origin_path(comp.get("origin_id"))
            c_proc = processes.get(comp.get("process_id") or "", {}).get("name_zh", "")
            c_vars = " / ".join(
                varieties[v]["canonical_name"].replace("Heirloom 埃塞原生种", "Heirloom")
                for v in comp.get("variety_ids", [])
                if v in varieties
            )
            c_alt = fmt_altitude(comp.get("altitude_min"), comp.get("altitude_max"))
            meta_parts = [p for p in (c_proc, c_vars, c_alt) if p]
            rows_html.append(
                "<tr>"
                f'<td class="blend-idx">{idx:02d}</td>'
                f'<td class="blend-origin">{esc(lbl)}</td>'
                f'<td class="blend-meta">{esc(" · ".join(meta_parts))}</td>'
                "</tr>"
            )
        comp_cnt = len(bean["blend_components"])
        spec_section_html = (
            '<div class="spec-section">'
            '<div class="section-label"><span>BLEND COMPOSITION / 拼配配方档案</span>'
            f'<span>{comp_cnt} {"COMPONENT" if comp_cnt == 1 else "COMPONENTS"}</span></div>'
            f'<table class="blend-table">{"".join(rows_html)}</table>'
            "</div>"
        )
    else:
        specs: list[tuple[str, str]] = []
        if proc:
            specs.append(("PROCESS / 处理方式", proc["name_zh"]))
        if bean.get("variety_ids"):
            vstr = " / ".join(
                varieties[v]["canonical_name"] for v in bean["variety_ids"] if v in varieties
            )
            specs.append(("VARIETY / 咖啡品种", vstr))
        if bean.get("producer_id") and bean["producer_id"] in producers:
            specs.append(("STATION · FARM / 处理站", producers[bean["producer_id"]]["name_zh"]))
        if bean.get("lot_name"):
            specs.append(("LOT / 批次名", bean["lot_name"]))
        alt_str = fmt_altitude(bean.get("altitude_min"), bean.get("altitude_max"))
        if alt_str:
            specs.append(("ALTITUDE / 海拔", alt_str))
        if bean.get("harvest_period"):
            specs.append(("HARVEST / 采收季", bean["harvest_period"]))

        # For very sparse beans (< 3 terroir specs), supplement with honest objective archive metadata
        if len(specs) < 3 and origin_chain:
            specs.insert(0, ("ORIGIN / 产国", origin_chain[0]["name_zh"]))
        if len(specs) < 3 and roast_lvl:
            r_str = f"{roast_lvl}烘" + (f" (AG #{agtron:g})" if agtron is not None else "")
            specs.append(("ROAST / 烘焙度", r_str))
        if len(specs) < 3 and bean.get("rest_days"):
            specs.append(("RESTING / 建议养豆", f"{bean['rest_days']} 天"))

        n = len(specs)
        if n <= 2:
            spec_cols = max(1, n)
            spec_val_size = 27
        elif n == 3:
            spec_cols = 3
            spec_val_size = 24
        elif n == 4:
            spec_cols = 2
            spec_val_size = 25
        else:
            spec_cols = 3
            spec_val_size = 22

        if specs:
            cells = "".join(
                f'<div class="spec-cell"><div class="spec-key">{esc(k)}</div><div class="spec-val">{esc(v)}</div></div>'
                for k, v in specs
            )
            item_lbl = "1 ITEM RECORDED" if n == 1 else f"{n} ITEMS RECORDED"
            spec_section_html = (
                '<div class="spec-section">'
                '<div class="section-label"><span>TERROIR LEDGER / 风土档案参数</span>'
                f"<span>{item_lbl}</span></div>"
                f'<div class="spec-grid">{cells}</div>'
                "</div>"
            )
        else:
            spec_section_html = ""

    # Narrative: Story + Personal Memo
    memo_txt = bean.get("personal_note")
    if memo_txt:
        story_txt = bean.get("card_story") or bean.get("story")
        max_len = 115
    else:
        story_txt = bean.get("story") or bean.get("card_story")
        max_len = 195
    if story_txt and len(story_txt) > max_len:
        story_txt = story_txt[: max_len - 3].rstrip("，。；、 ") + "…"

    story_html = (
        '<div class="story-block">'
        '<div class="section-label"><span>ORIGIN STORY / 豆子故事</span><span>ARCHIVE NOTE</span></div>'
        f'<div class="story-text">{esc(story_txt)}</div>'
        "</div>"
        if story_txt
        else ""
    )

    repurchase = bean.get("repurchase")
    rating = bean.get("rating")
    badge_parts = []
    if rating is not None:
        badge_parts.append(f"★ {rating:g}")
    if repurchase:
        badge_parts.append(repurchase)
    rep_html = (
        f'<span class="repurchase-pill">{esc(" · ".join(badge_parts))}</span>'
        if badge_parts
        else ""
    )

    memo_html = (
        '<div class="memo-box">'
        '<div class="memo-header">'
        '<span class="memo-label">MY TASTING MEMO / 我的碎碎念</span>'
        f"{rep_html}"
        "</div>"
        f'<div class="memo-text">“{esc(memo_txt)}”</div>'
        "</div>"
        if memo_txt
        else ""
    )

    # Minimalist bookplate emblem when both story & memo are empty
    if not story_html and not memo_html:
        minimal_emblem_html = (
            '<div class="minimal-emblem">'
            '<svg width="74" height="74" viewBox="0 0 68 68" fill="none" xmlns="http://www.w3.org/2000/svg">'
            '<circle cx="34" cy="34" r="30" stroke="#B6A893" stroke-width="1.5" stroke-dasharray="4 4"/>'
            '<circle cx="34" cy="34" r="22" stroke="#B6A893" stroke-width="1"/>'
            '<path d="M24 34C24 26 30 20 34 20C38 20 44 26 44 34C44 42 38 48 34 48C30 48 24 42 24 34Z" stroke="#918374" stroke-width="1.5"/>'
            '<path d="M34 20C36.5 27 31.5 41 34 48" stroke="#918374" stroke-width="1.5"/>'
            "</svg>"
            '<div class="emblem-caption">POUR-OVER ARCHIVE · FIELD RECORD</div>'
            "</div>"
        )
    else:
        minimal_emblem_html = ""

    # Stub pricing & metadata
    w = bean.get("weight_g")
    p = bean.get("price_cny")
    ppg = bean.get("price_per_g")
    cup = bean.get("cost_per_cup_15g")
    tier = bean.get("price_tier")

    weight_str = f"{w:g}g" if w else "—"
    price_str = f"¥{p:g}" if p is not None else "—"
    ppg_str = f"¥{ppg:.2f}/g" if ppg is not None else "—"
    cup_str = f"¥{cup:.2f}" if cup is not None else "—"

    if tier and tier in PRICE_TIER_META:
        tier_badge_html = (
            '<div class="tier-badge">'
            f'<div class="tier-code">{esc(tier)} TIER</div>'
            f'<div class="tier-name">{esc(PRICE_TIER_META[tier]["name"])}</div>'
            "</div>"
        )
    else:
        tier_badge_html = (
            '<div class="tier-badge">'
            '<div class="tier-code">ARCHIVE</div>'
            '<div class="tier-name">未记价</div>'
            "</div>"
        )

    date_str = bean.get("purchase_date") or bean.get("roast_date") or "—"
    ch = bean.get("purchase_channel")
    ch_note = bean.get("purchase_store_note")
    if ch and ch_note:
        if ch in ch_note or ch_note in ch:
            channel_str = ch_note if len(ch_note) >= len(ch) else ch
        else:
            clean_note = ch_note.replace("线下", "").strip()
            channel_str = f"{ch} · {clean_note}" if clean_note else ch
    else:
        channel_str = ch or ch_note or "未记渠道"

    roast_meta_parts = []
    if bean.get("roast_date"):
        roast_meta_parts.append(f"ROASTED {bean['roast_date']}")
    if bean.get("rest_days"):
        roast_meta_parts.append(f"REST {bean['rest_days']}D")
    if bean.get("price_per_100g") is not None:
        roast_meta_parts.append(f"¥{bean['price_per_100g']:g}/100G")
    roast_meta_str = " · ".join(roast_meta_parts) or "POUR-OVER PERSONAL VAULT"

    barcode_svg = generate_barcode_svg(bean["id"])
    colophon_right = f"{roaster_name} · {bean['id']}"

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    replacements = {
        "{{PAGE_TITLE}}": esc(f"{bean['id']} {roaster_name} {title}"),
        "{{ACCENT_COLOR}}": accent,
        "{{ACCENT_SOFT}}": accent_soft,
        "{{TITLE_FONT_SIZE}}": str(title_size),
        "{{SPEC_COLS}}": str(spec_cols),
        "{{SPEC_VAL_SIZE}}": str(spec_val_size),
        "{{BEAN_ID}}": esc(bean["id"]),
        "{{BEAN_TYPE_BADGE}}": "HANDPOUR BLEND · 拼配" if bean["bean_type"] == "blend" else "SINGLE ORIGIN · 单品",
        "{{ROASTER_NAME}}": esc(roaster_name),
        "{{ROASTER_SUB_HTML}}": roaster_sub_html,
        "{{DISPLAY_TITLE}}": esc(title),
        "{{ORIGIN_ZH}}": esc(origin_zh),
        "{{ORIGIN_EN_HTML}}": origin_en_html,
        "{{STAMP_HTML}}": stamp_html,
        "{{PROCESS_SHORT_TAG}}": esc(process_short_tag),
        "{{FLAVOR_PILLS_HTML}}": flavor_pills_html,
        "{{MOUTHFEEL_HTML}}": mouthfeel_html,
        "{{SPEC_SECTION_HTML}}": spec_section_html,
        "{{STORY_HTML}}": story_html,
        "{{MEMO_HTML}}": memo_html,
        "{{MINIMAL_EMBLEM_HTML}}": minimal_emblem_html,
        "{{COLOPHON_RIGHT}}": esc(colophon_right),
        "{{WEIGHT_STR}}": esc(weight_str),
        "{{PRICE_STR}}": esc(price_str),
        "{{PPG_STR}}": esc(ppg_str),
        "{{CUP_COST_STR}}": esc(cup_str),
        "{{TIER_BADGE_HTML}}": tier_badge_html,
        "{{DATE_STR}}": esc(date_str),
        "{{CHANNEL_STR}}": esc(channel_str),
        "{{ROAST_META_STR}}": esc(roast_meta_str),
        "{{BARCODE_SVG}}": barcode_svg,
    }
    for k, v in replacements.items():
        template = template.replace(k, v)
    return template


def safe_filename(text: str) -> str:
    return "".join(c for c in text if c.isalnum() or c in ("-", "_", "（", "）")).strip()


def render_beans(
    db: CoffeeDB,
    bean_ids: list[str],
    out_dir: Path,
    device_scale: int = 1,
) -> list[Path]:
    from playwright.sync_api import sync_playwright

    out_dir.mkdir(parents=True, exist_ok=True)
    beans_by_id = db.index_by_id("beans")
    roasters = db.index_by_id("roasters")
    targets = []
    for bid in bean_ids:
        if bid not in beans_by_id:
            raise ValueError(f"Unknown bean id: {bid}")
        targets.append(beans_by_id[bid])

    rendered_paths: list[Path] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/google-chrome",
            headless=True,
            args=["--no-sandbox", "--disable-gpu"],
        )
        page = browser.new_page(
            viewport={"width": 1200, "height": 1600},
            device_scale_factor=device_scale,
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            for bean in targets:
                html_str = build_card_html(db, bean)
                tmp_html = Path(tmpdir) / f"{bean['id']}.html"
                tmp_html.write_text(html_str, encoding="utf-8")
                page.goto(tmp_html.as_uri(), wait_until="networkidle")
                page.evaluate("document.fonts.ready")
                rname = safe_filename(roasters[bean["roaster_id"]]["canonical_name"])
                bname = safe_filename(bean["product_name"])
                out_path = out_dir / f"{bean['id']}_{rname}_{bname}.png"
                page.screenshot(path=str(out_path), clip={"x": 0, "y": 0, "width": 1200, "height": 1600})
                rendered_paths.append(out_path)
        browser.close()
    return rendered_paths


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 3:4 vintage-ticket coffee bean cards")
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

    paths = render_beans(db, ids, out_dir)
    for p in paths:
        print(f"RENDERED: {p}")


if __name__ == "__main__":
    main()
