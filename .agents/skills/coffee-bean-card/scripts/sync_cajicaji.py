#!/usr/bin/env python3
"""Lossless incremental sync between a Cajicaji (咖记咔叽) backup JSON and coffee-journal.

Design principles:
1. Vault (data/beans.json) is the single source of truth for cleaned terroir, stories,
   flavor notes, roasters, and personal notes. Existing cleaned metadata is NEVER overwritten.
2. Because Cajicaji's remainingWeight is only manually zeroed out when a bag is finished,
   sync treats `remainingWeight <= 0` strictly as a boolean "finished" status signal
   (promoting drinking/resting/frozen -> finished), without displaying noisy gram counts.
3. Newly discovered supplies (not yet matched by legacy_id) are extracted into a clean
   review report so the Agent can normalize metadata, update knowledge, expand motif SVGs,
   and render 3-image card sets.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from db_ops import CoffeeDB, DEFAULT_DATA_ROOT  # noqa: E402
from export_cajicaji import export_to_cajicaji  # noqa: E402


def analyze_cajicaji_sync(
    db: CoffeeDB,
    backup_path: Path,
    apply_changes: bool = False,
    finished_date: str | None = None,
) -> dict[str, Any]:
    raw = json.loads(backup_path.read_text(encoding="utf-8"))
    supplies = raw.get("supplies", [])

    by_legacy = {b["legacy_id"]: (idx, b) for idx, b in enumerate(db.tables["beans"]) if b.get("legacy_id")}
    export_day = finished_date or (raw.get("exportDate") or datetime.now().strftime("%Y-%m-%d"))[:10]

    promoted_finished: list[dict[str, Any]] = []
    status_notices: list[dict[str, Any]] = []
    new_candidates: list[dict[str, Any]] = []
    unchanged_count = 0

    for sup in supplies:
        sid = sup.get("id")
        rem = sup.get("remainingWeight")
        is_empty = rem is not None and float(rem) <= 0

        if sid in by_legacy:
            idx, bean = by_legacy[sid]
            cur_status = bean.get("status") or "drinking"
            if is_empty and cur_status != "finished":
                promoted_finished.append(
                    {
                        "bean_id": bean["id"],
                        "product_name": bean["product_name"],
                        "old_status": cur_status,
                        "new_status": "finished",
                        "finished_date": bean.get("finished_date") or export_day,
                    }
                )
                if apply_changes:
                    bean["status"] = "finished"
                    if not bean.get("finished_date"):
                        bean["finished_date"] = export_day
                    db.tables["beans"][idx] = db.enrich_bean(bean)
            elif not is_empty and cur_status == "finished":
                status_notices.append(
                    {
                        "bean_id": bean["id"],
                        "product_name": bean["product_name"],
                        "note": "Vault 已标为已空袋，但咖记咔叽仍有余量；已保留 Vault 状态，未覆盖。",
                    }
                )
            else:
                unchanged_count += 1
        else:
            new_candidates.append(
                {
                    "legacy_id": sid,
                    "brand": sup.get("brand"),
                    "name": sup.get("name"),
                    "purchase_date": sup.get("purchaseDate"),
                    "weight_g": sup.get("weight") or sup.get("totalWeight"),
                    "price_cny": sup.get("price"),
                    "origin_raw": sup.get("origin"),
                    "process_raw": sup.get("process"),
                    "roast_raw": sup.get("roastLevel"),
                    "flavors_raw": sup.get("flavorNotes") or sup.get("flavors"),
                    "notes_raw": sup.get("notes") or sup.get("description"),
                    "suggested_status": "finished" if is_empty else "drinking",
                }
            )

    if apply_changes and promoted_finished:
        errs = db.validate_all()
        if errs:
            raise ValueError(f"Validation failed after sync: {errs}")
        db.save()
        db.sync_knowledge_markdown()

    return {
        "backup_file": str(backup_path),
        "applied": apply_changes,
        "total_supplies_in_backup": len(supplies),
        "unchanged_matched": unchanged_count,
        "promoted_to_finished": promoted_finished,
        "status_notices": status_notices,
        "new_bean_candidates": new_candidates,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Lossless incremental sync from a Cajicaji backup JSON")
    parser.add_argument("backup_json", type=Path, help="Path to newly exported Cajicaji JSON backup")
    parser.add_argument("--root", type=Path, default=DEFAULT_DATA_ROOT, help="Vault root directory")
    parser.add_argument("--apply", action="store_true", help="Apply status promotions to data/beans.json")
    parser.add_argument("--finished-date", type=str, default=None, help="Override finished_date (YYYY-MM-DD)")
    parser.add_argument("--export-out", type=Path, default=None, help="Optional path to write updated Cajicaji import JSON")
    args = parser.parse_args()

    db = CoffeeDB(args.root)
    report = analyze_cajicaji_sync(
        db=db,
        backup_path=args.backup_json,
        apply_changes=args.apply,
        finished_date=args.finished_date,
    )
    if args.export_out:
        export_summary = export_to_cajicaji(db, args.backup_json, args.export_out)
        report["roundtrip_export"] = export_summary

    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
