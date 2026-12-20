#!/usr/bin/env python3
"""Export cleaned coffee-journal beans back into a 咖记咔叽 (Cajicaji) importable JSON backup.

Preserves 100% of original app metadata, userMethods, userPreferences, favorites,
and brewingRecords (keeping all original supply IDs intact so brewing records stay linked).
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from db_ops import CoffeeDB, DEFAULT_DATA_ROOT  # noqa: E402

DEFAULT_ORIGINAL_BACKUP = Path("/home/antigravity/upload/咖记咔叽-数据备份-2026-12-12.json")

ROAST_TO_CAJI = {
    "极浅": "light",
    "浅": "cinnamon",
    "中浅": "medium-light",
    "中": "medium",
    "中深": "city",
    "深": "full-city",
}

PROCESS_TO_CAJI = {
    "proc_washed": "水洗法",
    "proc_natural": "日晒法",
    "proc_honey": "蜜处理法",
    "proc_anaerobic_natural": "厌氧日晒处理法",
    "proc_nitrogen_ferm": "氮气定向发酵",
    "proc_wine_natural": "红酒日晒处理法",
}

FLAVOR_COLOR_HINTS = [
    ("#922B21", "fruity", "other_fruit", ["苹果", "桃", "杏", "西瓜", "哈密瓜", "李子", "话梅", "乌梅", "荔枝", "葡萄", "石榴"]),
    ("#E74C3C", "fruity", "berry", ["草莓", "覆盆子", "蔓越莓", "红莓", "黑色水果", "玫瑰", "花", "茉莉", "玉兰", "橙花"]),
    ("#7D3C98", "fruity", "citrus_fruit", ["柑橘", "甜橙", "橘", "青桔", "西柚", "柠檬", "青柠", "佛手柑"]),
    ("#FFC107", "sweet", "overall_sweet", ["糖", "蜜", "焦糖", "红豆沙", "吐司", "花蜜", "奶油"]),
    ("#5D4037", "nutty", "cocoa", ["可可", "巧克力", "栗子", "坚果"]),
    ("#6C3483", "sour", "alcohol", ["红酒", "酒", "威士忌"]),
    ("#BF360C", "spices", "", ["香料", "红茶"]),
]


def make_caji_flavor(note: str, existing_map: dict[str, dict[str, Any]]) -> dict[str, Any]:
    if note in existing_map:
        return copy.deepcopy(existing_map[note])
    color, cat, sub = "#8D6E63", "other", ""
    for c, cg, sc, kws in FLAVOR_COLOR_HINTS:
        if any(kw in note for kw in kws):
            color, cat, sub = c, cg, sc
            break
    return {
        "id": f"custom_{note}",
        "name": note,
        "color": color,
        "categoryId": cat,
        "displayName": note,
        "subcategoryId": sub,
    }


def fmt_alt_caji(amin: int | None, amax: int | None) -> str:
    if amin is None and amax is None:
        return ""
    if amin is not None and amax is not None and amin != amax:
        return f"{amin}-{amax}"
    return str(amin if amin is not None else amax)


def fmt_store_caji(bean: dict[str, Any]) -> str:
    ch = bean.get("purchase_channel")
    note = bean.get("purchase_store_note")
    if ch and note:
        if ch in note or note in ch:
            return note if len(note) >= len(ch) else ch
        return f"{ch}·{note}"
    return note or ch or ""


def build_caji_note(bean: dict[str, Any]) -> str:
    parts = []
    if bean.get("lot_name"):
        parts.append(f"批次：{bean['lot_name']}")
    if bean.get("harvest_period"):
        parts.append(f"采收季：{bean['harvest_period']}")
    if bean.get("agtron") is not None:
        parts.append(f"Agtron：#{bean['agtron']:g}")
    if bean.get("mouthfeel_notes"):
        parts.append("质感：" + " / ".join(bean["mouthfeel_notes"]))
    meta_line = " | ".join(parts)

    blocks = []
    if meta_line:
        blocks.append(meta_line)
    if bean.get("story"):
        blocks.append(bean["story"])
    if bean.get("personal_note"):
        prefix = f"【碎碎念 · {bean['repurchase']}】" if bean.get("repurchase") else "【碎碎念】"
        blocks.append(f"{prefix}{bean['personal_note']}")
    elif bean.get("repurchase"):
        blocks.append(f"【复购意愿】{bean['repurchase']}")
    return "\n".join(blocks)


def export_to_cajicaji(
    db: CoffeeDB,
    original_backup_path: Path,
    out_path: Path,
) -> dict[str, Any]:
    raw = json.loads(original_backup_path.read_text(encoding="utf-8"))
    out = copy.deepcopy(raw)
    out["exportDate"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")

    roasters = db.index_by_id("roasters")
    producers = db.index_by_id("producers")
    varieties = db.index_by_id("varieties")
    processes = db.index_by_id("processes")

    # Collect existing scaFlavor objects by displayName/name to preserve original dictionary IDs
    flavor_dict: dict[str, dict[str, Any]] = {}
    for s in raw.get("supplies", []):
        for fl in s.get("scaFlavors") or []:
            key = fl.get("displayName") or fl.get("name")
            if key and key not in flavor_dict:
                flavor_dict[key] = fl

    beans_by_legacy = {b["legacy_id"]: b for b in db.tables["beans"] if b.get("legacy_id")}
    renamed_map: dict[str, str] = {}
    existing_supply_ids: set[str] = set()

    def populate_supply(s: dict[str, Any], b: dict[str, Any]) -> None:
        rname = roasters[b["roaster_id"]]["canonical_name"]
        clean_name = f"{rname} · {b['product_name']}"
        if s.get("id"):
            renamed_map[s["id"]] = clean_name

        s["name"] = clean_name
        s["brand"] = rname
        s["beanMode"] = "blend" if b["bean_type"] == "blend" else "soe"
        s["soe"] = b["bean_type"] != "blend"

        # Origin & farm
        opath = db.format_origin_path(b.get("origin_id"), sep=" · ")
        if b["bean_type"] == "blend":
            if opath:
                s["origin"] = opath
            else:
                comp_origs = []
                for c in b.get("blend_components", []):
                    ch = db.resolve_origin_chain(c.get("origin_id"))
                    lbl = ch[0]["name_zh"] if ch else (c.get("origin_label") or "")
                    if lbl and lbl not in comp_origs:
                        comp_origs.append(lbl)
                s["origin"] = " / ".join(comp_origs)
            comp_farms = [
                producers[c["producer_id"]]["name_zh"]
                for c in b.get("blend_components", [])
                if c.get("producer_id") and c["producer_id"] in producers
            ]
            s["farm"] = " × ".join(comp_farms)
        else:
            s["origin"] = opath
            s["farm"] = producers[b["producer_id"]]["name_zh"] if (b.get("producer_id") and b["producer_id"] in producers) else ""

        s["altitude"] = fmt_alt_caji(b.get("altitude_min"), b.get("altitude_max"))
        s["beanVarieties"] = " / ".join(varieties[v]["canonical_name"] for v in b.get("variety_ids", []) if v in varieties)
        s["treatment"] = PROCESS_TO_CAJI.get(b.get("process_id") or "", processes.get(b.get("process_id") or "", {}).get("name_zh", ""))

        if b.get("roast_level") in ROAST_TO_CAJI:
            s["roastingDegree"] = ROAST_TO_CAJI[b["roast_level"]]
        if b.get("agtron") is not None:
            s["roastColorValue"] = b["agtron"]
            s["roastColorValueSource"] = "manual"

        if b.get("roast_date"):
            s["bakingDate"] = b["roast_date"]
        if b.get("purchase_date"):
            s["purchaseDate"] = b["purchase_date"]
        if b.get("rest_days") is not None:
            s["beanRestDays"] = str(b["rest_days"])
        if b.get("weight_g") is not None:
            s["weight"] = b["weight_g"]
        if b.get("price_cny") is not None:
            s["price"] = b["price_cny"]

        # Sync finished status -> zero remaining weight across all Cajicaji weight fields
        if b.get("status") == "finished":
            total_w = b.get("weight_g") if b.get("weight_g") is not None else s.get("weight", 0)
            s["remainingWeight"] = 0
            s["currentWeight"] = 0
            s["usedWeight"] = total_w

        s["purchaseStore"] = fmt_store_caji(b)
        s["scaFlavors"] = [make_caji_flavor(n, flavor_dict) for n in (b.get("flavor_notes") or [])]
        s["note"] = build_caji_note(b)

        # Blend components array
        if b["bean_type"] == "blend" and b.get("blend_components"):
            caji_blends = []
            for c in b["blend_components"]:
                c_orig = c.get("origin_label") or db.format_origin_path(c.get("origin_id"), sep=" · ")
                c_vars = " / ".join(varieties[v]["canonical_name"] for v in c.get("variety_ids", []) if v in varieties)
                c_proc = PROCESS_TO_CAJI.get(c.get("process_id") or "", "")
                caji_blends.append(
                    {
                        "origin": c_orig,
                        "altitude": fmt_alt_caji(c.get("altitude_min"), c.get("altitude_max")),
                        "treatment": c_proc,
                        "altitudeLow": str(c["altitude_min"]) if c.get("altitude_min") is not None else "",
                        "altitudeHigh": str(c["altitude_max"]) if c.get("altitude_max") is not None else "",
                        "beanVarieties": c_vars,
                    }
                )
            s["blendBeans"] = caji_blends

        s["updatedAt"] = out["exportDate"]

    for s in out.get("supplies", []):
        lid = s.get("id")
        if lid:
            existing_supply_ids.add(lid)
        if lid in beans_by_legacy:
            populate_supply(s, beans_by_legacy[lid])

    # Append newly added Vault beans that were not in the original Cajicaji backup
    supplies_added = 0
    for b in db.tables["beans"]:
        sid = b.get("legacy_id") or f"cj_{b['id']}"
        if sid in existing_supply_ids:
            continue
        w = b.get("weight_g") or 0
        is_fin = b.get("status") == "finished"
        new_supply: dict[str, Any] = {
            "id": sid,
            "soe": b["bean_type"] != "blend",
            "farm": "",
            "name": "",
            "note": "",
            "tags": [],
            "brand": "",
            "grind": "",
            "price": b.get("price_cny") or 0,
            "origin": "",
            "weight": w,
            "altitude": "",
            "beanMode": "blend" if b["bean_type"] == "blend" else "soe",
            "category": "Coffee Beans",
            "currency": "CNY",
            "quantity": None,
            "createdAt": out["exportDate"],
            "treatment": "",
            "updatedAt": out["exportDate"],
            "bakingDate": b.get("roast_date") or "",
            "blendBeans": [],
            "categoryId": "coffee_beans",
            "expiryDate": None,
            "scaFlavors": [],
            "usedWeight": w if is_fin else 0,
            "beanRestDays": str(b["rest_days"]) if b.get("rest_days") is not None else "10",
            "brewingTypes": ["handpour"],
            "categoryIcon": "/images/supply/coffee-beans.svg",
            "categoryName": "咖啡豆",
            "purchaseDate": b.get("purchase_date") or "",
            "usedQuantity": None,
            "beanVarieties": "",
            "currentWeight": 0 if is_fin else w,
            "purchaseStore": "",
            "productionDate": None,
            "roastingDegree": ROAST_TO_CAJI.get(b.get("roast_level") or "", "light"),
            "currentQuantity": None,
            "flavorRetention": "21",
            "remainingWeight": 0 if is_fin else w,
            "roastColorValue": b.get("agtron"),
            "visionSessionId": None,
            "remainingQuantity": None,
            "roastColorValueSource": "manual" if b.get("agtron") is not None else None,
        }
        populate_supply(new_supply, b)
        out.setdefault("supplies", []).insert(0, new_supply)
        existing_supply_ids.add(sid)
        supplies_added += 1

    # Keep brewingRecords selectedBeanName synced to clean names (while keeping selectedBeanId 100% intact)
    for rec in out.get("brewingRecords", []):
        bid = rec.get("selectedBeanId")
        if bid in renamed_map:
            rec["selectedBeanName"] = renamed_map[bid]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "output_path": str(out_path),
        "supplies_updated": len(renamed_map) - supplies_added,
        "supplies_added": supplies_added,
        "total_supplies": len(out.get("supplies", [])),
        "brewing_records_preserved": len(out.get("brewingRecords", [])),
        "user_methods_preserved": len(out.get("userMethods", [])),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Export cleaned coffee-journal data back to Cajicaji import JSON")
    parser.add_argument("--root", type=Path, default=DEFAULT_DATA_ROOT)
    parser.add_argument("--original-backup", type=Path, default=DEFAULT_ORIGINAL_BACKUP)
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output JSON path (defaults to <root>/exports/咖记咔叽-清洗修正导入版-YYYY-MM-DD.json)",
    )
    args = parser.parse_args()

    db = CoffeeDB(args.root)
    today_str = datetime.now().strftime("%Y-%m-%d")
    out_path = args.out or (args.root / "exports" / f"咖记咔叽-清洗修正导入版-{today_str}.json")
    summary = export_to_cajicaji(db, args.original_backup, out_path)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
