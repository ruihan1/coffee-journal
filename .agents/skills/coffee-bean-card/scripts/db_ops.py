#!/usr/bin/env python3
"""Deterministic database operations for coffee-journal.

Handles schema validation, price-tier derivation, search_key construction,
entity lookups, statistics reporting, and Markdown knowledge notebook syncing.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

def _resolve_default_root() -> Path:
    candidates = [
        Path.cwd() if (Path.cwd() / "data" / "beans.json").exists() else None,
        Path("/home/antigravity/ruihan1/coffee-journal"),
        Path("/home/antigravity/coffee-journal"),
    ]
    for c in candidates:
        if c and c.exists():
            return c
    return Path("/home/antigravity/ruihan1/coffee-journal")


DEFAULT_DATA_ROOT = _resolve_default_root()

VALID_BEAN_TYPES = {"single_origin", "blend"}
VALID_ROAST_LEVELS = {"极浅", "浅", "中浅", "中", "中深", "深"}
VALID_CHANNELS = {"淘宝", "抖音", "京东", "小红书", "小程序", "线下门店", "其他"}
VALID_REPURCHASE = {"会回购", "可偶饮", "不回购"}
VALID_STATUSES = {"resting", "drinking", "frozen", "finished"}
VALID_ORIGIN_LEVELS = {"country", "region", "subregion", "village"}
VALID_PRODUCER_TYPES = {"washing_station", "estate", "cooperative", "exporter"}
VALID_PROCESS_CATEGORIES = {"washed", "natural", "honey", "experimental"}

STATUS_META = {
    "resting": {"label": "养豆中", "en": "Resting", "active": True},
    "drinking": {"label": "在喝", "en": "Drinking", "active": True},
    "frozen": {"label": "冷冻分装", "en": "Frozen", "active": True},
    "finished": {"label": "已空袋", "en": "Finished", "active": False},
}

PRICE_TIER_META = {
    "T1": {"name": "口粮性价比档", "range": "≤ ¥0.20/g"},
    "T2": {"name": "进阶日常档", "range": "¥0.21–0.45/g"},
    "T3": {"name": "精品微批档", "range": "¥0.46–0.80/g"},
    "T4": {"name": "高阶赏味档", "range": "> ¥0.80/g"},
}

TABLE_FILES = {
    "beans": "beans.json",
    "roasters": "roasters.json",
    "origins": "origins.json",
    "producers": "producers.json",
    "varieties": "varieties.json",
    "processes": "processes.json",
}

TASTE_PROFILE_FILE = "taste_profile.json"
REFERENCES_FILE = "references.json"


def compute_price_tier(price_per_g: float | None) -> str | None:
    if price_per_g is None:
        return None
    if price_per_g <= 0.20:
        return "T1"
    if price_per_g <= 0.45:
        return "T2"
    if price_per_g <= 0.80:
        return "T3"
    return "T4"


class CoffeeDB:
    def __init__(self, root: Path = DEFAULT_DATA_ROOT):
        self.root = Path(root)
        self.data_dir = self.root / "data"
        self.knowledge_dir = self.root / "knowledge"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.tables: dict[str, list[dict[str, Any]]] = {}
        self.taste_profile: dict[str, Any] | None = None
        self.references: list[dict[str, Any]] = []
        self.load()

    def load(self) -> None:
        for key, fname in TABLE_FILES.items():
            path = self.data_dir / fname
            if path.exists():
                self.tables[key] = json.loads(path.read_text(encoding="utf-8"))
            else:
                self.tables[key] = []
        tp_path = self.data_dir / TASTE_PROFILE_FILE
        if tp_path.exists():
            self.taste_profile = json.loads(tp_path.read_text(encoding="utf-8"))
        else:
            self.taste_profile = None
        ref_path = self.data_dir / REFERENCES_FILE
        if ref_path.exists():
            self.references = json.loads(ref_path.read_text(encoding="utf-8"))
        else:
            self.references = []

    def save(self) -> None:
        for key, fname in TABLE_FILES.items():
            path = self.data_dir / fname
            path.write_text(
                json.dumps(self.tables[key], ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        if self.taste_profile is not None:
            (self.data_dir / TASTE_PROFILE_FILE).write_text(
                json.dumps(self.taste_profile, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        if self.references:
            (self.data_dir / REFERENCES_FILE).write_text(
                json.dumps(self.references, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )

    def index_by_id(self, table: str) -> dict[str, dict[str, Any]]:
        return {row["id"]: row for row in self.tables[table]}

    def resolve_origin_chain(self, origin_id: str | None) -> list[dict[str, Any]]:
        if not origin_id:
            return []
        origins = self.index_by_id("origins")
        chain: list[dict[str, Any]] = []
        seen: set[str] = set()
        cur = origin_id
        while cur and cur in origins and cur not in seen:
            seen.add(cur)
            node = origins[cur]
            chain.append(node)
            cur = node.get("parent_id")
        chain.reverse()
        return chain

    def format_origin_path(self, origin_id: str | None, sep: str = " · ") -> str:
        chain = self.resolve_origin_chain(origin_id)
        return sep.join(n["name_zh"] for n in chain)

    def origin_levels_dict(self, origin_id: str | None) -> dict[str, str | None]:
        res = {"country": None, "region": None, "subregion": None, "village": None}
        for node in self.resolve_origin_chain(origin_id):
            lvl = node.get("level")
            if lvl in res:
                res[lvl] = node["name_zh"]
        return res

    def enrich_bean(self, bean: dict[str, Any]) -> dict[str, Any]:
        """Deterministically compute derived pricing, display title, and search key."""
        b = dict(bean)
        b.setdefault("display_title", b["product_name"])
        b.setdefault("variety_ids", [])
        b.setdefault("flavor_notes", [])
        b.setdefault("mouthfeel_notes", [])
        b.setdefault("blend_components", [])
        b.setdefault("brew_count", 0)
        b.setdefault("status", "drinking")
        b.setdefault("finished_date", None)

        w = b.get("weight_g")
        p = b.get("price_cny")
        if w and p is not None and w > 0:
            ppg = round(float(p) / float(w), 4)
            b["price_per_g"] = ppg
            b["price_per_100g"] = round(ppg * 100.0, 1)
            b["cost_per_cup_15g"] = round(ppg * 15.0, 2)
            b["price_tier"] = compute_price_tier(ppg)
        else:
            b["price_per_g"] = None
            b["price_per_100g"] = None
            b["cost_per_cup_15g"] = None
            b["price_tier"] = None

        roasters = self.index_by_id("roasters")
        processes = self.index_by_id("processes")
        varieties = self.index_by_id("varieties")

        roaster_name = roasters.get(b.get("roaster_id", ""), {}).get("canonical_name", "")
        origin_path = self.format_origin_path(b.get("origin_id"), sep="·")
        if not origin_path and b.get("bean_type") == "blend":
            comp_origins = []
            for comp in b.get("blend_components", []):
                lbl = self.format_origin_path(comp.get("origin_id"), sep="·") or comp.get("origin_label", "")
                if lbl and lbl not in comp_origins:
                    comp_origins.append(lbl)
            origin_path = "+".join(comp_origins) + "拼配" if comp_origins else "手冲拼配"

        proc_name = processes.get(b.get("process_id", ""), {}).get("name_zh", "")
        var_names = "/".join(
            varieties[vid]["canonical_name"] for vid in b.get("variety_ids", []) if vid in varieties
        )
        parts = [f"[{roaster_name}] {b['product_name']}" if roaster_name else b["product_name"]]
        for seg in (origin_path, proc_name, var_names, b.get("harvest_period")):
            if seg:
                parts.append(str(seg))
        b["search_key"] = " | ".join(parts)
        return b

    def validate_all(self) -> list[str]:
        errors: list[str] = []
        roasters = self.index_by_id("roasters")
        origins = self.index_by_id("origins")
        producers = self.index_by_id("producers")
        varieties = self.index_by_id("varieties")
        processes = self.index_by_id("processes")

        # Validate dictionary tables
        for o in self.tables["origins"]:
            if o.get("level") not in VALID_ORIGIN_LEVELS:
                errors.append(f"origin {o.get('id')}: invalid level {o.get('level')}")
            pid = o.get("parent_id")
            if pid and pid not in origins:
                errors.append(f"origin {o.get('id')}: missing parent_id {pid}")

        for pr in self.tables["producers"]:
            if pr.get("producer_type") not in VALID_PRODUCER_TYPES:
                errors.append(f"producer {pr.get('id')}: invalid producer_type {pr.get('producer_type')}")
            oid = pr.get("origin_id")
            if oid and oid not in origins:
                errors.append(f"producer {pr.get('id')}: missing origin_id {oid}")

        for proc in self.tables["processes"]:
            if proc.get("category") not in VALID_PROCESS_CATEGORIES:
                errors.append(f"process {proc.get('id')}: invalid category {proc.get('category')}")

        seen_bean_ids: set[str] = set()
        for b in self.tables["beans"]:
            bid = b.get("id")
            if not bid:
                errors.append("bean missing id")
                continue
            if bid in seen_bean_ids:
                errors.append(f"duplicate bean id: {bid}")
            seen_bean_ids.add(bid)

            if b.get("bean_type") not in VALID_BEAN_TYPES:
                errors.append(f"bean {bid}: invalid bean_type {b.get('bean_type')}")
            if not b.get("product_name"):
                errors.append(f"bean {bid}: missing product_name")
            if b.get("roaster_id") not in roasters:
                errors.append(f"bean {bid}: unknown roaster_id {b.get('roaster_id')}")

            if b.get("bean_type") == "single_origin":
                if not b.get("origin_id") or b.get("origin_id") not in origins:
                    errors.append(f"bean {bid}: single_origin requires valid origin_id ({b.get('origin_id')})")
            else:
                if b.get("origin_id") and b.get("origin_id") not in origins:
                    errors.append(f"bean {bid}: invalid origin_id {b.get('origin_id')}")
                for idx, comp in enumerate(b.get("blend_components", [])):
                    if comp.get("origin_id") and comp["origin_id"] not in origins:
                        errors.append(f"bean {bid} comp[{idx}]: unknown origin_id {comp['origin_id']}")
                    if comp.get("producer_id") and comp["producer_id"] not in producers:
                        errors.append(f"bean {bid} comp[{idx}]: unknown producer_id {comp['producer_id']}")
                    if comp.get("process_id") and comp["process_id"] not in processes:
                        errors.append(f"bean {bid} comp[{idx}]: unknown process_id {comp['process_id']}")
                    for vid in comp.get("variety_ids", []):
                        if vid not in varieties:
                            errors.append(f"bean {bid} comp[{idx}]: unknown variety_id {vid}")

            if b.get("producer_id") and b["producer_id"] not in producers:
                errors.append(f"bean {bid}: unknown producer_id {b['producer_id']}")
            if b.get("process_id") and b["process_id"] not in processes:
                errors.append(f"bean {bid}: unknown process_id {b['process_id']}")
            for vid in b.get("variety_ids", []):
                if vid not in varieties:
                    errors.append(f"bean {bid}: unknown variety_id {vid}")

            for alt_key in ("altitude_min", "altitude_max"):
                val = b.get(alt_key)
                if val is not None and not (500 <= int(val) <= 3200):
                    errors.append(f"bean {bid}: suspicious {alt_key}={val}")

            if b.get("roast_level") and b["roast_level"] not in VALID_ROAST_LEVELS:
                errors.append(f"bean {bid}: invalid roast_level {b['roast_level']}")
            if b.get("purchase_channel") and b["purchase_channel"] not in VALID_CHANNELS:
                errors.append(f"bean {bid}: invalid purchase_channel {b['purchase_channel']}")
            if b.get("repurchase") and b["repurchase"] not in VALID_REPURCHASE:
                errors.append(f"bean {bid}: invalid repurchase {b['repurchase']}")
            if b.get("status") and b["status"] not in VALID_STATUSES:
                errors.append(f"bean {bid}: invalid status {b['status']}")
            if b.get("rating") is not None and not (1.0 <= float(b["rating"]) <= 5.0):
                errors.append(f"bean {bid}: rating out of range {b['rating']}")

        return errors

    def next_bean_id(self, purchase_date: str | None = None) -> str:
        prefix = (purchase_date or "2026-12")[:7].replace("-", "")
        existing = [
            int(b["id"].split("-")[1])
            for b in self.tables["beans"]
            if b.get("id", "").startswith(prefix + "-")
        ]
        nxt = max(existing, default=0) + 1
        return f"{prefix}-{nxt:03d}"

    def sync_knowledge_markdown(self) -> dict[str, int]:
        """Regenerate clean human-readable Markdown knowledge notebooks from JSON tables."""
        beans = self.tables["beans"]
        roasters = self.index_by_id("roasters")
        origins = self.index_by_id("origins")
        producers = self.index_by_id("producers")
        varieties = self.index_by_id("varieties")
        processes = self.index_by_id("processes")

        # Map entity -> related beans
        beans_by_roaster = defaultdict(list)
        beans_by_origin = defaultdict(list)
        beans_by_producer = defaultdict(list)
        beans_by_variety = defaultdict(list)
        beans_by_process = defaultdict(list)

        for b in beans:
            beans_by_roaster[b["roaster_id"]].append(b)
            # Propagate origin up the hierarchy
            origin_ids = set()
            if b.get("origin_id"):
                origin_ids.add(b["origin_id"])
            for c in b.get("blend_components", []):
                if c.get("origin_id"):
                    origin_ids.add(c["origin_id"])
            for oid in origin_ids:
                for node in self.resolve_origin_chain(oid):
                    if b not in beans_by_origin[node["id"]]:
                        beans_by_origin[node["id"]].append(b)

            prod_ids = set()
            if b.get("producer_id"):
                prod_ids.add(b["producer_id"])
            for c in b.get("blend_components", []):
                if c.get("producer_id"):
                    prod_ids.add(c["producer_id"])
            for prid in prod_ids:
                beans_by_producer[prid].append(b)
            vids = set(b.get("variety_ids", []))
            for c in b.get("blend_components", []):
                vids.update(c.get("variety_ids", []))
            for vid in vids:
                beans_by_variety[vid].append(b)

            pids = set()
            if b.get("process_id"):
                pids.add(b["process_id"])
            for c in b.get("blend_components", []):
                if c.get("process_id"):
                    pids.add(c["process_id"])
            for pid in pids:
                beans_by_process[pid].append(b)

        def fmt_first_unlocked(blist: list[dict[str, Any]]) -> str:
            dates = sorted(
                (b.get("purchase_date") or "")[:7]
                for b in blist
                if b.get("purchase_date")
            )
            return dates[0] if dates else "未知"

        def fmt_bean_bullets(blist: list[dict[str, Any]]) -> str:
            if not blist:
                return "_暂无关联豆子_\n"
            lines = []
            for b in sorted(blist, key=lambda x: x.get("purchase_date") or "", reverse=True):
                rname = roasters.get(b["roaster_id"], {}).get("canonical_name", "")
                ppg = f"¥{b['price_per_g']:.2f}/g ({b['price_tier']})" if b.get("price_per_g") else "未记价"
                st = STATUS_META.get(b.get("status") or "drinking", {}).get("label", "")
                st_str = f" · {st}" if st else ""
                lines.append(f"- `{b['id']}` **[{rname}] {b['product_name']}**（{ppg}{st_str}）")
            return "\n".join(lines) + "\n"

        counts = {}
        for sub in ("roasters", "origins", "producers", "varieties", "processes"):
            d = self.knowledge_dir / sub
            d.mkdir(parents=True, exist_ok=True)
            for old in d.glob("*.md"):
                old.unlink()

        # Roasters
        for r in self.tables["roasters"]:
            rel = beans_by_roaster[r["id"]]
            priced = [b["price_per_g"] for b in rel if b.get("price_per_g")]
            avg_p = f"¥{sum(priced)/len(priced):.2f}/g" if priced else "暂无"
            md = [
                f"# {r['canonical_name']}",
                "",
                f"- **别名**：{', '.join(r.get('aliases', [])) or '无'}",
                f"- **所在城市**：{r.get('city') or '未知'}",
                f"- **常用渠道**：{', '.join(r.get('typical_channels', [])) or '未知'}",
                f"- **首次解锁**：{fmt_first_unlocked(rel)} · **累计喝过**：{len(rel)} 支 · **均价**：{avg_p}",
                "",
                "## 烘焙商印象与笔记",
                r.get("notes") or "_待补充_",
                "",
                "## 喝过的豆子",
                fmt_bean_bullets(rel),
            ]
            (self.knowledge_dir / "roasters" / f"{r['id']}.md").write_text("\n".join(md), encoding="utf-8")
        counts["roasters"] = len(self.tables["roasters"])

        # Origins
        level_zh = {"country": "国家", "region": "产区", "subregion": "次产区/区域", "village": "村/微产区"}
        for o in self.tables["origins"]:
            rel = beans_by_origin[o["id"]]
            path_str = self.format_origin_path(o["id"], sep=" → ")
            md = [
                f"# {o['name_zh']}" + (f" ({o['name_en']})" if o.get("name_en") else ""),
                "",
                f"- **地理路径**：{path_str}",
                f"- **层级**：{level_zh.get(o['level'], o['level'])}",
                f"- **首次解锁**：{fmt_first_unlocked(rel)}",
                f"- **常见海拔**：{o.get('altitude_range') or '待补充'}",
                f"- **典型风味**：{', '.join(o.get('typical_flavors', [])) or '待补充'}",
                "",
                "## 风土与产地知识",
                o.get("terroir_notes") or "_待补充_",
                "",
                f"## 喝过的豆子（{len(rel)} 支）",
                fmt_bean_bullets(rel),
            ]
            (self.knowledge_dir / "origins" / f"{o['id']}.md").write_text("\n".join(md), encoding="utf-8")
        counts["origins"] = len(self.tables["origins"])

        # Producers
        ptype_zh = {
            "washing_station": "水洗/日晒处理站",
            "estate": "庄园",
            "cooperative": "合作社",
            "exporter": "生豆出口商/选品方",
        }
        for pr in self.tables["producers"]:
            rel = beans_by_producer[pr["id"]]
            opath = self.format_origin_path(pr.get("origin_id"), sep=" → ") or "未知"
            md = [
                f"# {pr['name_zh']}" + (f" ({pr['name_en']})" if pr.get("name_en") else ""),
                "",
                f"- **类型**：{ptype_zh.get(pr['producer_type'], pr['producer_type'])}",
                f"- **所属产地**：{opath}",
                f"- **首次解锁**：{fmt_first_unlocked(rel)}",
                "",
                "## 背景与特点",
                pr.get("story_notes") or "_待补充_",
                "",
                f"## 喝过的豆子（{len(rel)} 支）",
                fmt_bean_bullets(rel),
            ]
            (self.knowledge_dir / "producers" / f"{pr['id']}.md").write_text("\n".join(md), encoding="utf-8")
        counts["producers"] = len(self.tables["producers"])

        # Varieties
        for v in self.tables["varieties"]:
            rel = beans_by_variety[v["id"]]
            md = [
                f"# {v['canonical_name']}" + (f" ({v['name_en']})" if v.get("name_en") else ""),
                "",
                f"- **常见别名**：{', '.join(v.get('aliases', [])) or '无'}",
                f"- **首次解锁**：{fmt_first_unlocked(rel)}",
                f"- **典型风味**：{', '.join(v.get('typical_flavors', [])) or '待补充'}",
                "",
                "## 血统与品种知识",
                v.get("lineage_notes") or "_待补充_",
                "",
                f"## 喝过的豆子（{len(rel)} 支）",
                fmt_bean_bullets(rel),
            ]
            (self.knowledge_dir / "varieties" / f"{v['id']}.md").write_text("\n".join(md), encoding="utf-8")
        counts["varieties"] = len(self.tables["varieties"])

        # Processes
        for proc in self.tables["processes"]:
            rel = beans_by_process[proc["id"]]
            md = [
                f"# {proc['name_zh']}" + (f" ({proc['name_en']})" if proc.get("name_en") else ""),
                "",
                f"- **大类**：{proc.get('category_zh') or proc['category']}",
                f"- **首次解锁**：{fmt_first_unlocked(rel)}",
                f"- **风味影响**：{proc.get('flavor_impact') or '待补充'}",
                "",
                "## 工艺原理与学习笔记",
                proc.get("method_notes") or "_待补充_",
                "",
                f"## 喝过的豆子（{len(rel)} 支）",
                fmt_bean_bullets(rel),
            ]
            (self.knowledge_dir / "processes" / f"{proc['id']}.md").write_text("\n".join(md), encoding="utf-8")
        counts["processes"] = len(self.tables["processes"])

        # Living Taste Profile notebook
        if self.taste_profile:
            tp = self.taste_profile
            tp_md = [
                "# 个人手冲口味共识与味觉演变档案",
                "",
                f"> 更新于 `{tp.get('updated_at', '')}`",
                "",
                f"**当下画像**：{tp.get('headline', '')}",
                "",
                "## 已确认偏好的特征",
                *[f"- {x}" for x in tp.get("preferred_traits", [])],
                "",
                "## 已确认避坑 / 谨慎对待的特征",
                *[f"- {x}" for x in tp.get("caution_traits", [])],
                "",
                "## 阶段演进章节",
            ]
            for ch in tp.get("chapters", []):
                tp_md.append(f"### {ch.get('period', '')} · {ch.get('title', '')}")
                tp_md.append(ch.get("summary", ""))
                tp_md.append("")
            (self.knowledge_dir / "taste-profile.md").write_text("\n".join(tp_md).strip() + "\n", encoding="utf-8")
            counts["taste_profile"] = 1

        # Curated Authoritative Specialty Coffee Reference List
        if self.references:
            ref_md = [
                "# 精品咖啡权威溯源与学习书单（Reference Directory）",
                "",
                "> 由 `data/references.json` 自动生成，收录国际公认的品种谱系数据库、COE/TOH/BOP 赛事档案、生豆贸易商田野资料与烘焙商指南，供查阅豆袋溯源与系统学习使用。",
                "",
            ]
            by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
            cat_order: list[str] = []
            for item in self.references:
                cat_zh = item.get("category_zh") or item.get("category") or "其他资料"
                if cat_zh not in by_cat:
                    cat_order.append(cat_zh)
                by_cat[cat_zh].append(item)

            for idx, cat_zh in enumerate(cat_order, 1):
                ref_md.append(f"## {idx}. {cat_zh}")
                ref_md.append("")
                for item in by_cat[cat_zh]:
                    lang = item.get("lang") or "EN"
                    ref_md.append(f"### [{item['name_zh']}]({item['url']})")
                    ref_md.append(f"- **英文原名**：{item.get('name', '')} · **语种**：`{lang}`")
                    ref_md.append(f"- **资料定位**：{item.get('focus', '')}")
                    best = item.get("best_for") or []
                    if best:
                        ref_md.append("- **适合用来查什么**：" + "；".join(best))
                    ref_md.append("")
            (self.knowledge_dir / "references.md").write_text("\n".join(ref_md).strip() + "\n", encoding="utf-8")
            counts["references"] = len(self.references)

        return counts

    def stats_report(self) -> dict[str, Any]:
        roasters = self.index_by_id("roasters")
        by_tier: dict[str, list[dict[str, Any]]] = defaultdict(list)
        by_roaster: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for b in self.tables["beans"]:
            tier = b.get("price_tier") or "UNPRICED"
            by_tier[tier].append(b)
            by_roaster[b["roaster_id"]].append(b)

        tier_summary = {}
        for t in ("T1", "T2", "T3", "T4", "UNPRICED"):
            items = by_tier.get(t, [])
            if not items:
                continue
            ranked = sorted(
                items,
                key=lambda x: (x.get("rating") or 0, -(x.get("price_per_g") or 999)),
                reverse=True,
            )
            tier_summary[t] = {
                "meta": PRICE_TIER_META.get(t, {"name": "未计价", "range": "-"}),
                "count": len(items),
                "top_beans": [
                    {
                        "id": x["id"],
                        "name": x["product_name"],
                        "roaster": roasters.get(x["roaster_id"], {}).get("canonical_name", ""),
                        "price_per_g": x.get("price_per_g"),
                        "cost_per_cup_15g": x.get("cost_per_cup_15g"),
                        "rating": x.get("rating"),
                    }
                    for x in ranked
                ],
            }

        roaster_summary = []
        for rid, items in by_roaster.items():
            rated = [x["rating"] for x in items if x.get("rating")]
            priced = [x["price_per_g"] for x in items if x.get("price_per_g")]
            roaster_summary.append(
                {
                    "id": rid,
                    "name": roasters[rid]["canonical_name"],
                    "count": len(items),
                    "avg_rating": round(sum(rated) / len(rated), 2) if rated else None,
                    "avg_price_per_g": round(sum(priced) / len(priced), 2) if priced else None,
                }
            )
        roaster_summary.sort(key=lambda x: (x["count"], x["avg_rating"] or 0), reverse=True)

        return {
            "total_beans": len(self.tables["beans"]),
            "total_roasters": len(self.tables["roasters"]),
            "total_origins": len(self.tables["origins"]),
            "total_producers": len(self.tables["producers"]),
            "total_varieties": len(self.tables["varieties"]),
            "total_processes": len(self.tables["processes"]),
            "by_price_tier": tier_summary,
            "by_roaster": roaster_summary,
        }


def main() -> None:
    parser = argparse.ArgumentParser(description="Coffee Journal DB CLI")
    parser.add_argument("--root", type=Path, default=DEFAULT_DATA_ROOT, help="Data root directory")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("validate", help="Validate all JSON tables against schema")
    sub.add_parser("sync-md", help="Regenerate Markdown knowledge notebooks")
    sub.add_parser("stats", help="Output JSON stats by price tier and roaster")

    p_add = sub.add_parser("add-bean", help="Add or update a bean from a JSON file")
    p_add.add_argument("json_file", type=Path)

    p_upd = sub.add_parser("update-bean", help="Patch fields on an existing bean")
    p_upd.add_argument("bean_id")
    p_upd.add_argument("--rating", type=float)
    p_upd.add_argument("--repurchase", choices=sorted(VALID_REPURCHASE))
    p_upd.add_argument("--status", choices=sorted(VALID_STATUSES))
    p_upd.add_argument("--finished-date", type=str)
    p_upd.add_argument("--personal-note", type=str)
    p_upd.add_argument("--story", type=str)

    args = parser.parse_args()
    db = CoffeeDB(args.root)

    if args.cmd == "validate":
        errs = db.validate_all()
        if errs:
            print(f"FAILED ({len(errs)} errors):", file=sys.stderr)
            for e in errs:
                print(f"  - {e}", file=sys.stderr)
            sys.exit(1)
        print(f"OK: {len(db.tables['beans'])} beans validated cleanly.")

    elif args.cmd == "sync-md":
        counts = db.sync_knowledge_markdown()
        print("Synced Markdown knowledge cards:", json.dumps(counts, ensure_ascii=False))

    elif args.cmd == "stats":
        print(json.dumps(db.stats_report(), ensure_ascii=False, indent=2))

    elif args.cmd == "add-bean":
        payload = json.loads(args.json_file.read_text(encoding="utf-8"))
        if not payload.get("id"):
            payload["id"] = db.next_bean_id(payload.get("purchase_date"))
        enriched = db.enrich_bean(payload)
        existing_idx = next(
            (i for i, b in enumerate(db.tables["beans"]) if b["id"] == enriched["id"]),
            None,
        )
        if existing_idx is not None:
            db.tables["beans"][existing_idx] = enriched
        else:
            db.tables["beans"].append(enriched)
        errs = db.validate_all()
        if errs:
            print("Validation failed:", errs, file=sys.stderr)
            sys.exit(1)
        db.save()
        db.sync_knowledge_markdown()
        print(f"Saved bean {enriched['id']}: {enriched['search_key']}")

    elif args.cmd == "update-bean":
        target = next((b for b in db.tables["beans"] if b["id"] == args.bean_id), None)
        if not target:
            print(f"Bean not found: {args.bean_id}", file=sys.stderr)
            sys.exit(1)
        if args.rating is not None:
            target["rating"] = args.rating
        if args.repurchase is not None:
            target["repurchase"] = args.repurchase
        if args.status is not None:
            target["status"] = args.status
        if args.finished_date is not None:
            target["finished_date"] = args.finished_date
        if args.personal_note is not None:
            target["personal_note"] = args.personal_note
        if args.story is not None:
            target["story"] = args.story
        idx = db.tables["beans"].index(target)
        db.tables["beans"][idx] = db.enrich_bean(target)
        errs = db.validate_all()
        if errs:
            print("Validation failed:", errs, file=sys.stderr)
            sys.exit(1)
        db.save()
        db.sync_knowledge_markdown()
        print(f"Updated bean {args.bean_id}")


if __name__ == "__main__":
    main()
