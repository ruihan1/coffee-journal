#!/usr/bin/env python3
"""Compile coffee-journal data + Risograph SVG motifs into a single self-contained
responsive HTML archive (豆卡馆 + 图书馆) readable offline on PC and mobile.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
TEMPLATE_PATH = SKILL_ROOT / "assets" / "templates" / "archive-blog.html"
MOTIFS_DIR = SKILL_ROOT / "assets" / "motifs"
sys.path.insert(0, str(SCRIPT_DIR))

from db_ops import CoffeeDB, DEFAULT_DATA_ROOT, PRICE_TIER_META  # noqa: E402
from render_card import fmt_altitude, format_channel, pick_motif_theme  # noqa: E402


def build_archive(db: CoffeeDB, out_path: Path) -> Path:
    roasters = db.index_by_id("roasters")
    producers = db.index_by_id("producers")
    varieties = db.index_by_id("varieties")
    processes = db.index_by_id("processes")

    # Pre-load all Risograph SVG motifs so the HTML is 100% offline self-contained
    motifs_map: dict[str, str] = {}
    for svg_file in sorted(MOTIFS_DIR.glob("*.svg")):
        motifs_map[svg_file.name] = svg_file.read_text(encoding="utf-8")

    # Reverse-link indexes for Library -> Bean Archive bidirectional linking
    beans_by_roaster = defaultdict(list)
    beans_by_origin = defaultdict(list)
    beans_by_producer = defaultdict(list)
    beans_by_variety = defaultdict(list)
    beans_by_process = defaultdict(list)

    enriched_beans: list[dict[str, Any]] = []
    for b in db.tables["beans"]:
        bid = b["id"]
        beans_by_roaster[b["roaster_id"]].append(bid)

        origin_chain = db.resolve_origin_chain(b.get("origin_id"))
        origin_chain_ids = [n["id"] for n in origin_chain]
        all_origin_ids = set(origin_chain_ids)
        for c in b.get("blend_components", []):
            for n in db.resolve_origin_chain(c.get("origin_id")):
                all_origin_ids.add(n["id"])
        for oid in all_origin_ids:
            if bid not in beans_by_origin[oid]:
                beans_by_origin[oid].append(bid)

        prod_ids = []
        if b.get("producer_id"):
            prod_ids.append(b["producer_id"])
        for c in b.get("blend_components", []):
            if c.get("producer_id") and c["producer_id"] not in prod_ids:
                prod_ids.append(c["producer_id"])
        for pid in prod_ids:
            if bid not in beans_by_producer[pid]:
                beans_by_producer[pid].append(bid)

        var_ids = list(b.get("variety_ids", []))
        for c in b.get("blend_components", []):
            for vid in c.get("variety_ids", []):
                if vid not in var_ids:
                    var_ids.append(vid)
        for vid in var_ids:
            if bid not in beans_by_variety[vid]:
                beans_by_variety[vid].append(bid)

        proc_ids = []
        if b.get("process_id"):
            proc_ids.append(b["process_id"])
        for c in b.get("blend_components", []):
            if c.get("process_id") and c["process_id"] not in proc_ids:
                proc_ids.append(c["process_id"])
        for prid in proc_ids:
            if bid not in beans_by_process[prid]:
                beans_by_process[prid].append(bid)

        # Visual theme & display strings
        tid, svg_name, primary, secondary, leaf, stickers = pick_motif_theme(b)
        proc = processes.get(b.get("process_id") or "")

        if b["bean_type"] == "blend" and b.get("blend_components"):
            if origin_chain:
                orig_zh = " · ".join(n["name_zh"] for n in origin_chain) + " · 单国拼配"
                orig_en = " · ".join(n["name_en"] for n in origin_chain if n.get("name_en")) + " · BLEND"
            else:
                czh, cen = [], []
                for c in b["blend_components"]:
                    ch = db.resolve_origin_chain(c.get("origin_id"))
                    if ch:
                        if ch[0]["name_zh"] not in czh:
                            czh.append(ch[0]["name_zh"])
                        if ch[0].get("name_en") and ch[0]["name_en"] not in cen:
                            cen.append(ch[0]["name_en"])
                orig_zh = " × ".join(czh) + " 手冲拼配" if czh else "手冲拼配"
                orig_en = " × ".join(cen) + " · BLEND" if cen else "HANDPOUR BLEND"
            comp_names = [c.get("origin_label") or db.format_origin_path(c.get("origin_id")) for c in b["blend_components"]]
            terroir_summary = " / ".join(comp_names)
        else:
            orig_zh = " · ".join(n["name_zh"] for n in origin_chain) or "产地待补"
            orig_en = " · ".join(n["name_en"] for n in origin_chain if n.get("name_en"))
            tbits = []
            if b.get("producer_id") and b["producer_id"] in producers:
                tbits.append(producers[b["producer_id"]]["name_zh"])
            if b.get("variety_ids"):
                tbits.append(" / ".join(varieties[v]["canonical_name"] for v in b["variety_ids"] if v in varieties))
            if proc:
                tbits.append(proc["name_zh"])
            terroir_summary = " · ".join(tbits)

        # Back receipt rows for modal inspector
        receipt_rows = []
        if b["bean_type"] == "blend" and b.get("blend_components"):
            for idx, c in enumerate(b["blend_components"], 1):
                c_lbl = c.get("origin_label") or db.format_origin_path(c.get("origin_id"))
                c_proc = processes.get(c.get("process_id") or "", {}).get("name_zh", "")
                c_vars = " / ".join(
                    varieties[v]["canonical_name"].replace("Heirloom 埃塞原生种", "Heirloom")
                    for v in c.get("variety_ids", [])
                    if v in varieties
                )
                c_alt = fmt_altitude(c.get("altitude_min"), c.get("altitude_max"), "m")
                receipt_rows.append(
                    {
                        "en": f"blend {idx:02d}",
                        "zh": f"拼配成分 {idx:02d}",
                        "val": c_lbl,
                        "sub": " · ".join(x for x in (c_vars, c_proc, c_alt) if x),
                    }
                )
        else:
            if origin_chain:
                receipt_rows.append({"en": "origin", "zh": "产地", "val": orig_zh, "sub": orig_en})
            if b.get("producer_id") and b["producer_id"] in producers:
                pr = producers[b["producer_id"]]
                receipt_rows.append({"en": "station", "zh": "处理站 / 庄园", "val": pr["name_zh"], "sub": pr.get("name_en") or ""})
            if b.get("lot_name"):
                receipt_rows.append({"en": "lot", "zh": "批次名", "val": b["lot_name"], "sub": ""})
            alt_str = fmt_altitude(b.get("altitude_min"), b.get("altitude_max"), "masl")
            if alt_str:
                receipt_rows.append({"en": "altitude", "zh": "海拔", "val": alt_str, "sub": ""})
            if b.get("variety_ids"):
                v_zh = " / ".join(varieties[v]["canonical_name"] for v in b["variety_ids"] if v in varieties)
                receipt_rows.append({"en": "variety", "zh": "豆种", "val": v_zh, "sub": ""})
            if proc:
                receipt_rows.append({"en": "process", "zh": "处理方式", "val": proc["name_zh"], "sub": proc.get("name_en") or ""})

        if b.get("harvest_period"):
            receipt_rows.append({"en": "harvest", "zh": "采收季", "val": b["harvest_period"], "sub": ""})
        if b.get("roast_level") or b.get("agtron") is not None:
            rm = f"#{b['roast_level']}烘" if b.get("roast_level") else f"Agtron #{b['agtron']:g}"
            rs = f"Agtron #{b['agtron']:g}" if (b.get("roast_level") and b.get("agtron") is not None) else ""
            receipt_rows.append({"en": "roast profile", "zh": "烘焙度", "val": rm, "sub": rs})
        ch_str = format_channel(b)
        r = roasters.get(b["roaster_id"], {})
        receipt_rows.append(
            {
                "en": "roasted by",
                "zh": "烘焙商 / 渠道",
                "val": r.get("canonical_name", ""),
                "sub": " · ".join(x for x in (r.get("city"), ch_str) if x),
            }
        )
        if b.get("roast_date") or b.get("purchase_date"):
            receipt_rows.append({"en": "roast date", "zh": "烘焙日期", "val": b.get("roast_date") or b.get("purchase_date"), "sub": ""})
        if b.get("weight_g") or b.get("price_cny") is not None:
            wp = f"{b['weight_g']:g} g" + (f" · ¥{b['price_cny']:g}" if b.get("price_cny") is not None else "")
            receipt_rows.append({"en": "net weight", "zh": "规格 / 实付", "val": wp, "sub": ""})
        if b.get("price_per_g") is not None:
            tier = b.get("price_tier")
            tname = PRICE_TIER_META[tier]["name"] if tier in PRICE_TIER_META else ""
            cup = b.get("cost_per_cup_15g")
            receipt_rows.append(
                {
                    "en": "unit price",
                    "zh": "克价 / 档位",
                    "val": f"¥{b['price_per_g']:.2f} / g",
                    "sub": f"{tier} {tname} · 15g 单杯 ¥{cup:.2f}" if cup is not None else f"{tier} {tname}",
                }
            )

        cards_dir = db.root / "cards"
        card_files: dict[str, str] = {}
        if cards_dir.is_dir():
            for suffix in ("spread", "front", "back"):
                matches = sorted(cards_dir.glob(f"{bid}_*_{suffix}.png"))
                if matches:
                    fname = matches[0].name
                    card_files[f"{suffix}_file"] = fname
                    card_files[f"{suffix}_url"] = f"../cards/{quote(fname)}"

        tier_code = b.get("price_tier")
        tier_name = PRICE_TIER_META[tier_code]["name"] if tier_code in PRICE_TIER_META else ""

        eb = dict(b)
        eb["_theme"] = {
            "id": tid,
            "svg": svg_name,
            "primary": primary,
            "secondary": secondary,
            "leaf": leaf,
            "stickers": [bg for bg, _ in stickers],
        }
        eb["_origin_zh"] = orig_zh
        eb["_origin_en"] = orig_en
        eb["_producer_zh"] = producers[b["producer_id"]]["name_zh"] if (b.get("producer_id") and b["producer_id"] in producers) else ""
        eb["_terroir_summary"] = terroir_summary
        eb["_channel_str"] = ch_str or ""
        eb["_price_tier_name"] = tier_name
        eb["_card_files"] = card_files
        eb["_receipt_rows"] = receipt_rows
        eb["_origin_chain_ids"] = list(all_origin_ids)
        eb["_producer_ids"] = prod_ids
        eb["_variety_ids"] = var_ids
        eb["_process_ids"] = proc_ids
        enriched_beans.append(eb)

    # Enrich library entities with backlinks and derived metrics
    beans_by_id = db.index_by_id("beans")

    enriched_roasters = []
    for r in db.tables["roasters"]:
        bids = beans_by_roaster[r["id"]]
        prices = [beans_by_id[bid]["price_per_g"] for bid in bids if beans_by_id[bid].get("price_per_g") is not None]
        er = dict(r)
        er["_bean_ids"] = bids
        er["_avg_ppg"] = round(sum(prices) / len(prices), 2) if prices else None
        enriched_roasters.append(er)

    enriched_origins = []
    for o in db.tables["origins"]:
        eo = dict(o)
        eo["_path_zh"] = db.format_origin_path(o["id"], sep=" → ")
        eo["_bean_ids"] = beans_by_origin[o["id"]]
        enriched_origins.append(eo)

    enriched_producers = []
    for p in db.tables["producers"]:
        ep = dict(p)
        ep["_origin_path"] = db.format_origin_path(p.get("origin_id"), sep=" → ")
        ep["_bean_ids"] = beans_by_producer[p["id"]]
        enriched_producers.append(ep)

    enriched_varieties = []
    for v in db.tables["varieties"]:
        ev = dict(v)
        ev["_bean_ids"] = beans_by_variety[v["id"]]
        enriched_varieties.append(ev)

    enriched_processes = []
    for p in db.tables["processes"]:
        ep = dict(p)
        ep["_bean_ids"] = beans_by_process[p["id"]]
        enriched_processes.append(ep)

    payload = {
        "beans": enriched_beans,
        "roasters": enriched_roasters,
        "origins": enriched_origins,
        "producers": enriched_producers,
        "varieties": enriched_varieties,
        "processes": enriched_processes,
        "motifs": motifs_map,
        "builtAt": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }

    tpl = TEMPLATE_PATH.read_text(encoding="utf-8")
    safe_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    html_out = tpl.replace("__ARCHIVE_DATA_JSON__", safe_json)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_out, encoding="utf-8")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build single-file responsive Coffee Journal Archive HTML")
    parser.add_argument("--root", type=Path, default=DEFAULT_DATA_ROOT)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()

    db = CoffeeDB(args.root)
    out_path = args.out or (args.root / "archive" / "index.html")
    built = build_archive(db, out_path)
    print(f"BUILT ARCHIVE: {built} ({built.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
