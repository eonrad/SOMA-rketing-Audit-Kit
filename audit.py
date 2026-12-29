#!/usr/bin/env python3
"""
SOMA-rketing Audit Kit (v2.1) — Beginner-Friendly Business, Market & SWOT Audit Tool
Built by Soma (https://www.soma.bz)

Quickest way to try it (zero setup, runs the Allbirds public-data + sample CSV demo):
    python3 audit.py --demo

Interactive beginner mode (just asks you questions):
    python3 audit.py

Full CLI mode with your own client exports & custom agency branding:
    python3 audit.py https://yourbrand.com \
      --brand "Your Brand" \
      --niche "sustainable footwear" \
      --ga4 path/to/ga4.csv \
      --gsc path/to/gsc.csv \
      --email path/to/email.csv \
      --commerce path/to/commerce.json \
      --agency agency.json
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import json
from pathlib import Path
import re
from typing import Dict, List, Optional

from checks.data_analyzer import (
    analyze_commerce_json,
    analyze_email_csv,
    analyze_ga4_csv,
    analyze_gsc_csv,
    compute_icp_score,
)
from checks.report_builder import build_swot, render_html, render_markdown
from checks.site_scanner import Finding, scan_html, scan_live_site

SEVERITY_ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Opportunity": 3}
DEDUCTIONS = {"Critical": 10, "High": 6, "Medium": 3, "Opportunity": 1}

DEFAULT_AGENCY: Dict[str, object] = {
    "name": "soma.",
    "brand_plain": "Soma",
    "tagline": "Strategy, Observation, Motion, Art",
    "etymology": "READ / STUDY",
    "website": "https://www.soma.bz",
    "website_display": "soma.bz",
    "email": "hello@soma.bz",
    "location": "Atlanta",
    "study_label": "The Concept",
    "digest_title": "The Soma Digest",
    "digest_kicker": "Read · Study · Simplified — Doing It the Soma Way",
    "offer_heading": "The Soma Treatment — Next Steps",
    "tiers": [
        {
            "option": "Option A · Execute Internally",
            "scope": "Use this 15-page study + JSON exports with your own team",
            "best_for": "Brands with in-house dev, content, and email hands ready to ship.",
        },
        {
            "option": "Option B · The Rollout ($5,000)",
            "scope": "3–4 week conversion, site/SEO/GEO fix, email flow & hero launch sprint (50% of The Concept credited within 30 days)",
            "best_for": "Founders who want Soma to ship Phase 1–2 fixes and launch a sharper hero campaign fast.",
        },
        {
            "option": "Option C · The Moment ($10,000)",
            "scope": "Full campaign creative direction, rollout strategy & IRL activation (with specialist production partners scoped in)",
            "best_for": "Major seasonal drops, collabs, or brand resets needing unmistakable cultural cut-through.",
        },
        {
            "option": "The Partnership ($4,000/mo)",
            "scope": "Ongoing monthly strategy, creative direction, CRO/SEO iteration & retention reporting",
            "best_for": "Brands that want a dedicated creative & marketing strategist compounding results every month.",
        },
    ],
}


def load_agency_config(agency_path: Optional[Path] = None) -> Dict[str, object]:
    """Loads agency branding & offer tiers from agency.json, falling back to Soma defaults."""
    candidate = agency_path or (Path(__file__).resolve().parent / "agency.json")
    merged = dict(DEFAULT_AGENCY)
    if candidate.exists():
        raw = json.loads(candidate.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            merged.update({k: v for k, v in raw.items() if v is not None})
    return merged


def assemble_report(
    url: str,
    brand: str,
    niche: str,
    site_result: Dict[str, object],
    ga4_path: Optional[Path] = None,
    gsc_path: Optional[Path] = None,
    email_path: Optional[Path] = None,
    commerce_path: Optional[Path] = None,
    demo_mode: bool = False,
    agency: Optional[Dict[str, object]] = None,
) -> Dict[str, object]:
    """Combines live site scan + GA4 + GSC + Email/SMS + Commerce data into one report."""
    findings: List[Finding] = list(site_result.get("findings", []))
    site_metrics = dict(site_result.get("metrics", {}))
    agency_cfg = agency or load_agency_config()

    ga4_summary = gsc_summary = email_summary = commerce_summary = None
    connected_sources: List[str] = ["Site Scan"]

    if commerce_path and commerce_path.exists():
        commerce_summary, f_com = analyze_commerce_json(commerce_path)
        findings.extend(f_com)
        connected_sources.append("Commerce")

    if ga4_path and ga4_path.exists():
        tag = "Illustrative Demo CSV (Replace with Client GA4 Export)" if demo_mode else "Observed — GA4 Export"
        ga4_summary, f_ga4 = analyze_ga4_csv(ga4_path, source_tag=tag)
        findings.extend(f_ga4)
        connected_sources.append("GA4")

    if gsc_path and gsc_path.exists():
        tag = "Illustrative Demo CSV (Replace with Client GSC Export)" if demo_mode else "Observed — GSC Export"
        gsc_summary, f_gsc = analyze_gsc_csv(gsc_path, source_tag=tag)
        findings.extend(f_gsc)
        connected_sources.append("Search Console")

    if email_path and email_path.exists():
        tag = "Illustrative Demo CSV (Replace with Client Email/SMS Export)" if demo_mode else "Observed — Email/SMS Export"
        email_summary, f_em = analyze_email_csv(email_path, source_tag=tag)
        findings.extend(f_em)
        connected_sources.append("Email/SMS")

    findings.sort(key=lambda f: SEVERITY_ORDER.get(f.severity, 9))
    health_score = max(0, 100 - sum(DEDUCTIONS.get(f.severity, 0) for f in findings))
    icp = compute_icp_score(findings, commerce=commerce_summary)
    swot = build_swot(brand, niche, site_metrics, findings, ga4_summary, gsc_summary, email_summary, commerce_summary)

    return {
        "meta": {
            "brand": brand,
            "url": url,
            "niche": niche,
            "audited_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "health_score": health_score,
            "demo_mode": demo_mode,
            "connected_sources": connected_sources,
            "tool": "SOMA-rketing Audit Kit v2.1 (https://www.soma.bz)",
        },
        "agency": agency_cfg,
        "site_metrics": site_metrics,
        "commerce": commerce_summary,
        "ga4": ga4_summary,
        "gsc": gsc_summary,
        "email": email_summary,
        "icp": icp,
        "findings": [dataclasses.asdict(f) for f in findings],
        "swot": swot,
    }


def write_outputs(report: Dict[str, object], out_dir: Path, fmt: str = "all") -> List[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", str(report["meta"]["brand"]).lower()).strip("-") or "audit"
    written: List[Path] = []
    if fmt in ("all", "json"):
        p = out_dir / f"{slug}-audit.json"
        p.write_text(json.dumps(report, indent=2), encoding="utf-8")
        written.append(p)
    if fmt in ("all", "md"):
        p = out_dir / f"{slug}-audit.md"
        p.write_text(render_markdown(report), encoding="utf-8")
        written.append(p)
    if fmt in ("all", "html"):
        p = out_dir / f"{slug}-audit.html"
        p.write_text(render_html(report), encoding="utf-8")
        written.append(p)
    return written


def run_demo(out_dir: Path, fmt: str = "all", agency_path: Optional[Path] = None) -> int:
    """Runs the bundled Allbirds public-filing + sample CSV demo offline-safely."""
    base = Path(__file__).resolve().parent / "examples" / "allbirds"
    sample_html = (base / "homepage-snapshot.html").read_text(encoding="utf-8")
    robots_txt = (base / "robots.snapshot.txt").read_text(encoding="utf-8")

    site_res = scan_html(
        page_url="https://www.allbirds.com/",
        html_body=sample_html,
        final_url="https://www.allbirds.com/",
        status=200,
        elapsed_ms=640,
        robots_body=robots_txt,
        sitemap_status=200,
    )
    report = assemble_report(
        url="https://www.allbirds.com/",
        brand="Allbirds",
        niche="Sustainable DTC Footwear",
        site_result=site_res,
        ga4_path=base / "ga4_landing_pages.csv",
        gsc_path=base / "gsc_queries.csv",
        email_path=base / "email_sms.csv",
        commerce_path=base / "commerce.json",
        demo_mode=True,
        agency=load_agency_config(agency_path),
    )
    files = write_outputs(report, out_dir, fmt=fmt)
    print(f"[soma-audit] Demo complete for Allbirds! Health Score: {report['meta']['health_score']}/100")
    for f in files:
        print(f"  -> {f.resolve()}")
    return 0


def interactive_wizard() -> argparse.Namespace:
    """Friendly prompt flow for beginners who run `python3 audit.py` with no flags."""
    print("\n=== SOMA-rketing Audit Kit — Guided Mode ===")
    print("Press Enter to skip optional CSV files, or type 'demo' to run the Allbirds example.\n")
    url = input("Website URL (or 'demo'): ").strip()
    if url.lower() in ("", "demo"):
        return argparse.Namespace(demo=True, out="./audit-output", format="all", agency=None)
    brand = input("Brand name: ").strip() or url
    niche = input("Market / niche (e.g. 'Atlanta streetwear'): ").strip() or "Consumer Brand"
    ga4 = input("Path to GA4 CSV (optional): ").strip() or None
    gsc = input("Path to Google Search Console CSV (optional): ").strip() or None
    email = input("Path to Email/SMS CSV (optional): ").strip() or None
    commerce = input("Path to Commerce JSON (optional): ").strip() or None
    agency = input("Path to agency.json (optional, defaults to Soma): ").strip() or None
    return argparse.Namespace(
        demo=False, url=url, brand=brand, niche=niche,
        ga4=ga4, gsc=gsc, email=email, commerce=commerce,
        agency=agency, out="./audit-output", format="all", timeout=12,
    )


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="soma-audit",
        description="Find niche website, funnel, SEO/GEO, and unit-economics holes + generate a clean editorial SWOT.",
    )
    parser.add_argument("url", nargs="?", help="Target business URL (omit for guided beginner mode)")
    parser.add_argument("--demo", action="store_true", help="Run the bundled Allbirds public-filing + sample CSV demo")
    parser.add_argument("--brand", help="Brand display name")
    parser.add_argument("--niche", default="Consumer Brand", help="Market or niche label")
    parser.add_argument("--ga4", help="Path to GA4 landing-page CSV export")
    parser.add_argument("--gsc", help="Path to Google Search Console queries CSV export")
    parser.add_argument("--email", help="Path to Email/SMS performance CSV export")
    parser.add_argument("--commerce", help="Path to Commerce & Competitors JSON file")
    parser.add_argument("--agency", help="Path to custom agency.json branding & pricing config")
    parser.add_argument("--out", default="./audit-output", help="Output folder (default: ./audit-output)")
    parser.add_argument("--format", choices=["all", "html", "md", "json"], default="all")
    parser.add_argument("--timeout", type=int, default=12)

    args = parser.parse_args(argv)
    agency_path = Path(args.agency) if args.agency else None

    if args.demo:
        return run_demo(Path(args.out), fmt=args.format, agency_path=agency_path)
    if not args.url:
        args = interactive_wizard()
        agency_path = Path(args.agency) if getattr(args, "agency", None) else None
        if args.demo:
            return run_demo(Path(args.out), fmt=args.format, agency_path=agency_path)

    brand = args.brand or re.sub(r"^https?://(www\.)?", "", args.url).split("/")[0]
    print(f"[soma-audit] Scanning {args.url} ...")
    site_res = scan_live_site(args.url, timeout=args.timeout)
    report = assemble_report(
        url=args.url,
        brand=brand,
        niche=args.niche,
        site_result=site_res,
        ga4_path=Path(args.ga4) if args.ga4 else None,
        gsc_path=Path(args.gsc) if args.gsc else None,
        email_path=Path(args.email) if args.email else None,
        commerce_path=Path(args.commerce) if args.commerce else None,
        demo_mode=False,
        agency=load_agency_config(agency_path),
    )
    files = write_outputs(report, Path(args.out), fmt=args.format)
    print(f"[soma-audit] Done! Health Score: {report['meta']['health_score']}/100 | ICP: {report['icp']['total']}/10")
    for f in files:
        print(f"  -> {f.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
