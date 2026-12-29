#!/usr/bin/env python3
"""Compile coffee-journal data + Risograph SVG motifs into a single self-contained
responsive HTML archive (豆卡馆 + 图书馆) readable offline on PC and mobile.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
TEMPLATE_PATH = SKILL_ROOT / "assets" / "templates" / "archive-blog.html"
MOTIFS_DIR = SKILL_ROOT / "assets" / "motifs"
sys.path.insert(0, str(SCRIPT_DIR))

from db_ops import CoffeeDB, DEFAULT_DATA_ROOT, PRICE_TIER_META, STATUS_META  # noqa: E402
from render_card import ARCHIVE_BASE_URL, fmt_altitude, format_channel, generate_qr_svg, pick_motif_theme  # noqa: E402


def build_archive(db: CoffeeDB, out_path: Path) -> Path:
    roasters = db.index_by_id("roasters")
    producers = db.index_by_id("producers")
    varieties = db.index_by_id("varieties")
    processes = db.index_by_id("processes")

    # v4.0 Swiss bilingual archive uses lightweight geometric SVG marks + per-bean QR codes
    motifs_map: dict[str, str] = {}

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
        st_code = b.get("status") or "drinking"
        st_info = STATUS_META.get(st_code, STATUS_META["drinking"])

        eb = dict(b)
        eb["_theme"] = {
            "id": tid,
            "svg": svg_name,
            "primary": primary,
            "secondary": secondary,
            "leaf": leaf,
            "stickers": [bg for bg, _ in stickers],
        }
        eb["_status"] = st_code
        eb["_status_label"] = st_info["label"]
        eb["_is_active"] = st_info["active"]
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
        qr_svg = generate_qr_svg(f"{ARCHIVE_BASE_URL}#{bid}", 156).replace('width="156" height="156" ', "")
        eb["_qr_svg"] = qr_svg
        eb["_milestones"] = []
        enriched_beans.append(eb)

    # Auto-derive chronological milestones & Journey analytics
    origins_by_id = db.index_by_id("origins")
    chrono_beans = sorted(enriched_beans, key=lambda x: (x.get("purchase_date") or "9999-99-99", x["id"]))

    seen_countries: set[str] = set()
    seen_processes: set[str] = set()
    seen_ultralight = False
    seen_t3 = False
    seen_t4 = False

    # Detect same-day, same-roaster, same-producer A/B roast experiments
    ab_groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for eb in chrono_beans:
        if eb.get("purchase_date") and eb.get("roaster_id") and eb.get("producer_id"):
            ab_groups[(eb["purchase_date"], eb["roaster_id"], eb["producer_id"])].append(eb)
    ab_bean_ids: set[str] = set()
    for grp in ab_groups.values():
        roasts = {g.get("roast_level") for g in grp if g.get("roast_level")}
        if len(grp) >= 2 and len(roasts) >= 2:
            for g in grp:
                ab_bean_ids.add(g["id"])

    for idx, eb in enumerate(chrono_beans):
        ms: list[str] = []
        if idx == 0:
            ms.append("入坑第一袋")
        # Countries linked to this bean
        country_names = [
            origins_by_id[oid]["name_zh"]
            for oid in eb["_origin_chain_ids"]
            if oid in origins_by_id and origins_by_id[oid].get("level") == "country"
        ]
        for cn in sorted(set(country_names)):
            if cn not in seen_countries:
                seen_countries.add(cn)
                ms.append(f"首次{cn}")
        for prid in eb["_process_ids"]:
            if prid in processes and prid not in seen_processes:
                seen_processes.add(prid)
                pname = processes[prid]["name_zh"]
                if idx > 0:
                    ms.append(f"首次{pname}")
        if eb.get("roast_level") == "极浅" and not seen_ultralight:
            seen_ultralight = True
            ms.append("首次极浅烘")
        if eb.get("price_tier") == "T3" and not seen_t3:
            seen_t3 = True
            ms.append("首次 T3 精品档")
        if eb.get("price_tier") == "T4" and not seen_t4:
            seen_t4 = True
            ms.append("首次 T4 高阶档")
        if eb["id"] in ab_bean_ids:
            ms.append("同豆双烘度对照")
        eb["_milestones"] = ms[:3]

    # Build Journey trend datasets
    price_series = []
    roast_months: dict[str, Counter[str]] = defaultdict(Counter)
    process_counter: Counter[str] = Counter()
    country_counter: Counter[str] = Counter()
    flavor_counter: Counter[str] = Counter()
    motif_usage: dict[str, dict[str, Any]] = {}

    for eb in chrono_beans:
        r_name = roasters.get(eb["roaster_id"], {}).get("canonical_name", "")
        if eb.get("price_per_g") is not None:
            price_series.append(
                {
                    "id": eb["id"],
                    "date": eb.get("purchase_date") or "",
                    "label": eb["product_name"],
                    "roaster": r_name,
                    "ppg": round(float(eb["price_per_g"]), 2),
                    "tier": eb.get("price_tier") or "",
                    "roast": eb.get("roast_level") or "",
                    "status": eb["_status"],
                }
            )
        ym = (eb.get("purchase_date") or "")[:7]
        if ym:
            rl = eb.get("roast_level") or "未标"
            roast_months[ym][rl] += 1
        for prid in set(eb["_process_ids"]):
            if prid in processes:
                process_counter[processes[prid]["name_zh"]] += 1
        c_names = {
            origins_by_id[oid]["name_zh"]
            for oid in eb["_origin_chain_ids"]
            if oid in origins_by_id and origins_by_id[oid].get("level") == "country"
        }
        for cn in c_names:
            country_counter[cn] += 1
        for fl in eb.get("flavor_notes") or []:
            flavor_counter[fl] += 1
        svg_key = eb["_theme"]["svg"]
        if svg_key not in motif_usage:
            motif_usage[svg_key] = {
                "svg": svg_key,
                "primary": eb["_theme"]["primary"],
                "secondary": eb["_theme"]["secondary"],
                "leaf": eb["_theme"]["leaf"],
                "count": 0,
            }
        motif_usage[svg_key]["count"] += 1

    roast_by_month = [
        {"month": ym, "counts": dict(roast_months[ym]), "total": sum(roast_months[ym].values())}
        for ym in sorted(roast_months.keys())
    ]

    journey_data = {
        "tasteProfile": db.taste_profile or {},
        "motifTotal": len(motifs_map),
        "usedMotifs": sorted(motif_usage.values(), key=lambda x: x["count"], reverse=True),
        "priceSeries": price_series,
        "roastByMonth": roast_by_month,
        "processCounts": [{"name": k, "count": v} for k, v in process_counter.most_common()],
        "countryCounts": [{"name": k, "count": v} for k, v in country_counter.most_common()],
        "topFlavors": [{"name": k, "count": v} for k, v in flavor_counter.most_common(10)],
    }

    # Enrich library entities with backlinks, first_unlocked dates, and exploration depth
    beans_by_id = db.index_by_id("beans")

    def calc_first_unlocked(bids: list[str]) -> str:
        dates = sorted(
            (beans_by_id[bid].get("purchase_date") or "")[:7]
            for bid in bids
            if bid in beans_by_id and beans_by_id[bid].get("purchase_date")
        )
        return dates[0] if dates else ""

    def calc_processes_explored(bids: list[str]) -> list[str]:
        seen = []
        for bid in bids:
            b = beans_by_id.get(bid)
            if not b:
                continue
            pids = [b["process_id"]] if b.get("process_id") else []
            for c in b.get("blend_components", []):
                if c.get("process_id"):
                    pids.append(c["process_id"])
            for pid in pids:
                if pid in processes:
                    nm = processes[pid]["name_zh"]
                    if nm not in seen:
                        seen.append(nm)
        return seen

    enriched_roasters = []
    for r in db.tables["roasters"]:
        bids = beans_by_roaster[r["id"]]
        prices = [beans_by_id[bid]["price_per_g"] for bid in bids if beans_by_id[bid].get("price_per_g") is not None]
        er = dict(r)
        er["_bean_ids"] = bids
        er["_avg_ppg"] = round(sum(prices) / len(prices), 2) if prices else None
        er["_first_unlocked"] = calc_first_unlocked(bids)
        er["_processes_explored"] = calc_processes_explored(bids)
        enriched_roasters.append(er)

    enriched_origins = []
    for o in db.tables["origins"]:
        bids = beans_by_origin[o["id"]]
        eo = dict(o)
        eo["_path_zh"] = db.format_origin_path(o["id"], sep=" → ")
        eo["_bean_ids"] = bids
        eo["_first_unlocked"] = calc_first_unlocked(bids)
        eo["_processes_explored"] = calc_processes_explored(bids)
        enriched_origins.append(eo)

    enriched_producers = []
    for p in db.tables["producers"]:
        bids = beans_by_producer[p["id"]]
        ep = dict(p)
        ep["_origin_path"] = db.format_origin_path(p.get("origin_id"), sep=" → ")
        ep["_bean_ids"] = bids
        ep["_first_unlocked"] = calc_first_unlocked(bids)
        enriched_producers.append(ep)

    enriched_varieties = []
    for v in db.tables["varieties"]:
        bids = beans_by_variety[v["id"]]
        ev = dict(v)
        ev["_bean_ids"] = bids
        ev["_first_unlocked"] = calc_first_unlocked(bids)
        enriched_varieties.append(ev)

    enriched_processes = []
    for p in db.tables["processes"]:
        bids = beans_by_process[p["id"]]
        ep = dict(p)
        ep["_bean_ids"] = bids
        ep["_first_unlocked"] = calc_first_unlocked(bids)
        enriched_processes.append(ep)

    # Build deterministic semantic knowledge graph (nodes + typed directed edges)
    graph_nodes: list[dict[str, Any]] = []
    graph_edges: list[dict[str, Any]] = []
    edge_seen: set[tuple[str, str, str]] = set()
    degree_counter: Counter[str] = Counter()

    def add_edge(src: str, tgt: str, rel: str, label: str, **extra: Any) -> None:
        key = (src, tgt, rel)
        if key in edge_seen or src == tgt:
            return
        edge_seen.add(key)
        e = {"source": src, "target": tgt, "rel": rel, "label": label}
        e.update(extra)
        graph_edges.append(e)
        degree_counter[src] += 1
        degree_counter[tgt] += 1

    # Nodes
    for o in enriched_origins:
        graph_nodes.append(
            {
                "id": f"origin:{o['id']}",
                "rawId": o["id"],
                "kind": "origin",
                "subkind": o.get("level") or "region",
                "label": o["name_zh"],
                "sublabel": o.get("name_en") or "",
                "firstUnlocked": o.get("_first_unlocked") or "",
                "beanCount": len(o.get("_bean_ids") or []),
            }
        )
        if o.get("parent_id") and o["parent_id"] in origins_by_id:
            add_edge(f"origin:{o['id']}", f"origin:{o['parent_id']}", "part_of", "属于")

    for pr in enriched_producers:
        graph_nodes.append(
            {
                "id": f"producer:{pr['id']}",
                "rawId": pr["id"],
                "kind": "producer",
                "subkind": pr.get("producer_type") or "washing_station",
                "label": pr["name_zh"],
                "sublabel": pr.get("name_en") or "",
                "firstUnlocked": pr.get("_first_unlocked") or "",
                "beanCount": len(pr.get("_bean_ids") or []),
            }
        )
        if pr.get("origin_id") and pr["origin_id"] in origins_by_id:
            add_edge(f"producer:{pr['id']}", f"origin:{pr['origin_id']}", "located_in", "位于")

    for v in enriched_varieties:
        short_v = v["canonical_name"].replace("Heirloom 埃塞原生种", "Heirloom")
        graph_nodes.append(
            {
                "id": f"variety:{v['id']}",
                "rawId": v["id"],
                "kind": "variety",
                "subkind": "variety",
                "label": short_v,
                "sublabel": v.get("name_en") or "",
                "firstUnlocked": v.get("_first_unlocked") or "",
                "beanCount": len(v.get("_bean_ids") or []),
            }
        )

    for proc in enriched_processes:
        graph_nodes.append(
            {
                "id": f"process:{proc['id']}",
                "rawId": proc["id"],
                "kind": "process",
                "subkind": proc.get("category") or "washed",
                "label": proc["name_zh"],
                "sublabel": proc.get("name_en") or "",
                "firstUnlocked": proc.get("_first_unlocked") or "",
                "beanCount": len(proc.get("_bean_ids") or []),
            }
        )

    for r in enriched_roasters:
        graph_nodes.append(
            {
                "id": f"roaster:{r['id']}",
                "rawId": r["id"],
                "kind": "roaster",
                "subkind": r.get("city") or "",
                "label": r["canonical_name"],
                "sublabel": r.get("city") or "",
                "firstUnlocked": r.get("_first_unlocked") or "",
                "beanCount": len(r.get("_bean_ids") or []),
            }
        )

    for eb in enriched_beans:
        bid = eb["id"]
        b_nid = f"bean:{bid}"
        r_name = roasters.get(eb["roaster_id"], {}).get("canonical_name", "")
        graph_nodes.append(
            {
                "id": b_nid,
                "rawId": bid,
                "kind": "bean",
                "subkind": eb.get("bean_type") or "single_origin",
                "label": eb["product_name"],
                "sublabel": " · ".join(x for x in (r_name, eb.get("price_tier") or "") if x),
                "repurchase": eb.get("repurchase"),
                "status": eb["_status"],
                "tier": eb.get("price_tier"),
                "color": eb["_theme"]["primary"],
                "beanCount": 1,
            }
        )

        # Roaster -> Bean
        if eb.get("roaster_id") in roasters:
            add_edge(f"roaster:{eb['roaster_id']}", b_nid, "roasted", "烘焙")

        # Producers & direct origins (handling single_origin + blend_components cleanly)
        prod_origin_pairs: set[str] = set()
        for prid in eb["_producer_ids"]:
            if prid in producers:
                add_edge(f"producer:{prid}", b_nid, "produced", "出品")
                p_oid = producers[prid].get("origin_id")
                if p_oid:
                    prod_origin_pairs.add(p_oid)

        leaf_origins: list[str] = []
        if eb.get("origin_id") and eb["origin_id"] in origins_by_id:
            leaf_origins.append(eb["origin_id"])
        for c in eb.get("blend_components", []):
            c_oid = c.get("origin_id")
            if c_oid and c_oid in origins_by_id and c_oid not in leaf_origins:
                leaf_origins.append(c_oid)
        for oid in leaf_origins:
            # Mark whether a producer already bridges this exact origin (avoids redundant triangles when producers are visible)
            via_prod = oid in prod_origin_pairs
            add_edge(b_nid, f"origin:{oid}", "origin_of", "产自", viaProducer=via_prod)

        for vid in eb["_variety_ids"]:
            if vid in varieties:
                add_edge(b_nid, f"variety:{vid}", "variety", "豆种")

        for pid in eb["_process_ids"]:
            if pid in processes:
                add_edge(b_nid, f"process:{pid}", "process", "处理")

    for gn in graph_nodes:
        gn["degree"] = degree_counter.get(gn["id"], 0)

    payload = {
        "beans": enriched_beans,
        "roasters": enriched_roasters,
        "origins": enriched_origins,
        "producers": enriched_producers,
        "varieties": enriched_varieties,
        "processes": enriched_processes,
        "references": db.references or [],
        "motifs": motifs_map,
        "journey": journey_data,
        "graph": {
            "nodes": graph_nodes,
            "edges": graph_edges,
        },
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
