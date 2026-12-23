#!/usr/bin/env python3
"""Audit Castward built HTML pages for missing or reused/generic images.

Owner 2026-12-12 directive: ensure unique images across Castward pages, species,
trips, North America waters, guides, tides, and licenses instead of recycling
generic `/media/scenes/*` stock images.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def audit(dist_dir: Path = DIST) -> dict:
    htmls = sorted(dist_dir.rglob("*.html"))
    by_section = defaultdict(lambda: {"total": 0, "with_img": 0, "no_img": 0, "generic_scene": 0, "unique_imgs": set()})
    all_imgs: Counter[str] = Counter()
    generic_pages: list[str] = []
    missing_pages_sample: dict[str, list[str]] = defaultdict(list)

    for h in htmls:
        rel = h.relative_to(dist_dir)
        sec = rel.parts[0] if len(rel.parts) > 1 else "root"
        txt = h.read_text(encoding="utf-8", errors="ignore")
        srcs = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', txt, re.I)
        by_section[sec]["total"] += 1
        if srcs:
            by_section[sec]["with_img"] += 1
            if any("/media/scenes/" in s for s in srcs):
                by_section[sec]["generic_scene"] += 1
                if len(generic_pages) < 50:
                    generic_pages.append("/" + str(rel).replace("/index.html", "").replace("index.html", ""))
            for s in srcs:
                by_section[sec]["unique_imgs"].add(s)
                all_imgs[s] += 1
        else:
            by_section[sec]["no_img"] += 1
            if len(missing_pages_sample[sec]) < 10:
                missing_pages_sample[sec].append("/" + str(rel).replace("/index.html", "").replace("index.html", ""))

    summary = {
        "total_pages": len(htmls),
        "pages_with_img": sum(d["with_img"] for d in by_section.values()),
        "pages_without_img": sum(d["no_img"] for d in by_section.values()),
        "pages_using_generic_scene": sum(d["generic_scene"] for d in by_section.values()),
        "unique_image_urls": len(all_imgs),
        "top_reused_images": all_imgs.most_common(15),
        "sections": {
            sec: {
                "total": d["total"],
                "with_img": d["with_img"],
                "no_img": d["no_img"],
                "generic_scene": d["generic_scene"],
                "unique_imgs": len(d["unique_imgs"]),
            }
            for sec, d in sorted(by_section.items(), key=lambda kv: kv[1]["total"], reverse=True)
        },
        "missing_samples": dict(missing_pages_sample),
    }
    return summary


def main() -> int:
    res = audit()
    if "--json" in sys.argv:
        print(json.dumps(res, indent=2))
        return 0
    print(f"Castward Image Audit: {res['total_pages']} pages | with_img={res['pages_with_img']} | no_img={res['pages_without_img']} | generic_scene={res['pages_using_generic_scene']} | unique_urls={res['unique_image_urls']}")
    print(f"{'SECTION':18s} | {'TOTAL':5s} | {'IMG':5s} | {'NO_IMG':6s} | {'GENERIC':7s} | {'UNIQ':5s}")
    for sec, d in list(res["sections"].items())[:14]:
        print(f"{sec:18s} | {d['total']:5d} | {d['with_img']:5d} | {d['no_img']:6d} | {d['generic_scene']:7d} | {d['unique_imgs']:5d}")
    print("\nTop reused images:")
    for src, cnt in res["top_reused_images"][:10]:
        print(f"  {cnt:5d}x  {src}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
