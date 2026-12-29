"""
data_analyzer.py — Turns exported business CSVs/JSON into clear diagnostic holes.

Supports the 5 data inputs real agencies use (and beginners can export in 2 minutes):
  1. GA4 landing-page CSV      -> sessions, bounce rate, conversion rate, revenue
  2. Google Search Console CSV -> queries, impressions, clicks, CTR, average position
  3. Email / SMS CSV           -> list size, open rate, click rate, attributed revenue share
  4. Commerce & Competitors    -> hero product, AOV, gross margin, marketing %, 3-5 peers
  5. ICP & Outbound Scoring    -> 0-10 Soma qualification score + sharpest outreach hook

All calculations are transparent, deterministic, and evidence-tagged.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from checks.site_scanner import Finding


def _to_float(val: object, default: float = 0.0) -> float:
    if val is None:
        return default
    cleaned = str(val).strip().replace("$", "").replace(",", "").replace("%", "")
    try:
        return float(cleaned)
    except ValueError:
        return default


def _read_csv_rows(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return [{k.strip().lower(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f)]


def analyze_ga4_csv(path: Path, source_tag: str = "Observed — GA4 Export") -> Tuple[Dict[str, object], List[Finding]]:
    """
    Expected columns (case-insensitive):
      landing_page, sessions, bounce_rate_pct, conversion_rate_pct, revenue_usd
    """
    rows = _read_csv_rows(path)
    parsed = []
    total_sessions = 0.0
    total_rev = 0.0
    weighted_bounce = 0.0
    weighted_cvr = 0.0

    for r in rows:
        sessions = _to_float(r.get("sessions"))
        bounce = _to_float(r.get("bounce_rate_pct"))
        cvr = _to_float(r.get("conversion_rate_pct"))
        rev = _to_float(r.get("revenue_usd"))
        page = r.get("landing_page") or "/"
        parsed.append({
            "landing_page": page,
            "sessions": int(sessions),
            "bounce_rate_pct": round(bounce, 1),
            "conversion_rate_pct": round(cvr, 2),
            "revenue_usd": round(rev, 2),
        })
        total_sessions += sessions
        total_rev += rev
        weighted_bounce += sessions * bounce
        weighted_cvr += sessions * cvr

    avg_bounce = round(weighted_bounce / total_sessions, 1) if total_sessions else 0.0
    avg_cvr = round(weighted_cvr / total_sessions, 2) if total_sessions else 0.0
    parsed.sort(key=lambda x: x["sessions"], reverse=True)

    findings: List[Finding] = []
    for p in parsed:
        # High-traffic page leaking visitors (bounce > 55% and conversion < 1.5%)
        if p["sessions"] >= 1000 and p["bounce_rate_pct"] >= 55.0 and p["conversion_rate_pct"] < 1.5:
            findings.append(Finding(
                "High", "GA4 / Landing Page Leak",
                f"{p['landing_page']} has {p['bounce_rate_pct']}% bounce and {p['conversion_rate_pct']}% conversion",
                f"{p['sessions']:,} sessions landed here but converted far below site average ({avg_cvr}%).",
                source_tag,
                "Match above-the-fold headline to ad/search intent, tighten mobile load speed, and surface social proof + primary CTA.",
            ))
    if avg_cvr > 0 and avg_cvr < 1.8:
        findings.append(Finding(
            "Medium", "GA4 / Funnel",
            f"Blended site conversion rate is {avg_cvr}%",
            f"Across {int(total_sessions):,} sessions, checkout/lead conversion is lagging healthy DTC range (2.0–3.5%).",
            source_tag,
            "Audit checkout friction, shipping-threshold clarity, and mobile add-to-cart drop-off in GA4 Funnel Exploration.",
        ))

    summary = {
        "source_tag": source_tag,
        "total_sessions": int(total_sessions),
        "blended_bounce_rate_pct": avg_bounce,
        "blended_conversion_rate_pct": avg_cvr,
        "total_revenue_usd": round(total_rev, 2),
        "top_landing_pages": parsed[:6],
    }
    return summary, findings


def analyze_gsc_csv(path: Path, source_tag: str = "Observed — GSC Export") -> Tuple[Dict[str, object], List[Finding]]:
    """
    Expected columns (case-insensitive):
      query, impressions, clicks, ctr_pct, avg_position
    Applies Soma's SEM/SEO diagnostic rules:
      - High-impression / low-CTR queries -> rewrite title & meta description
      - Positions 5 to 20 ("striking distance") -> add proof/specs & internal links
    """
    rows = _read_csv_rows(path)
    parsed = []
    total_imp = 0.0
    total_clicks = 0.0

    for r in rows:
        imp = _to_float(r.get("impressions"))
        clicks = _to_float(r.get("clicks"))
        ctr = _to_float(r.get("ctr_pct"))
        if ctr == 0 and imp > 0:
            ctr = (clicks / imp) * 100
        pos = _to_float(r.get("avg_position"))
        parsed.append({
            "query": r.get("query", ""),
            "impressions": int(imp),
            "clicks": int(clicks),
            "ctr_pct": round(ctr, 2),
            "avg_position": round(pos, 1),
        })
        total_imp += imp
        total_clicks += clicks

    blended_ctr = round((total_clicks / total_imp) * 100, 2) if total_imp else 0.0
    parsed.sort(key=lambda x: x["impressions"], reverse=True)

    low_ctr = [q for q in parsed if q["impressions"] >= 5000 and q["ctr_pct"] < 2.5 and q["avg_position"] <= 10]
    striking = [q for q in parsed if q["impressions"] >= 3000 and 5.0 <= q["avg_position"] <= 20.0]

    findings: List[Finding] = []
    if low_ctr:
        top = low_ctr[0]
        findings.append(Finding(
            "High", "GSC / Click Leak",
            f"High-impression query \"{top['query']}\" has only {top['ctr_pct']}% CTR at pos {top['avg_position']}",
            f"{top['impressions']:,} impressions yielded just {top['clicks']:,} clicks ({len(low_ctr)} similar queries flagged).",
            source_tag,
            "Rewrite the target page's <title> and meta description to include clear benefit, price/material proof, and specificity.",
        ))
    if striking:
        names = ", ".join(f"\"{q['query']}\" (#{q['avg_position']})" for q in striking[:3])
        findings.append(Finding(
            "Opportunity", "GSC / Page-1 Upside",
            f"{len(striking)} striking-distance queries sitting at positions 5–20",
            f"Fastest wins: {names}.",
            source_tag,
            "Add internal links from the homepage/blog, structured Product/FAQ schema, and clear material/sizing specs.",
        ))

    summary = {
        "source_tag": source_tag,
        "total_impressions": int(total_imp),
        "total_clicks": int(total_clicks),
        "blended_ctr_pct": blended_ctr,
        "top_queries": parsed[:8],
        "low_ctr_count": len(low_ctr),
        "striking_distance_count": len(striking),
    }
    return summary, findings


def analyze_email_csv(path: Path, source_tag: str = "Observed — Email/SMS Export") -> Tuple[Dict[str, object], List[Finding]]:
    """
    Expected columns (case-insensitive):
      channel, list_size, open_rate_pct, click_rate_pct, revenue_share_pct
    """
    rows = _read_csv_rows(path)
    channels = []
    total_rev_share = 0.0
    findings: List[Finding] = []

    for r in rows:
        ch = r.get("channel", "Email")
        size = int(_to_float(r.get("list_size")))
        open_r = round(_to_float(r.get("open_rate_pct")), 1)
        click_r = round(_to_float(r.get("click_rate_pct")), 2)
        rev_share = round(_to_float(r.get("revenue_share_pct")), 1)
        total_rev_share += rev_share
        channels.append({
            "channel": ch,
            "list_size": size,
            "open_rate_pct": open_r,
            "click_rate_pct": click_r,
            "revenue_share_pct": rev_share,
        })
        if "email" in ch.lower() and click_r < 2.0:
            findings.append(Finding(
                "Medium", "Email / Retention",
                f"{ch} click rate is {click_r}% (open rate {open_r}%)",
                "People open emails but aren't clicking through to product pages.",
                source_tag,
                "Switch from cluttered multi-promo blasts to 1 hero story/product per send with a single high-contrast CTA.",
            ))
        if "sms" in ch.lower() and size < 5000 and rev_share < 3.0:
            findings.append(Finding(
                "Opportunity", "SMS / Retention",
                f"{ch} list is under-monetized ({size:,} subscribers, {rev_share}% revenue share)",
                "SMS is often the highest-converting drop/restock channel when paired with early access.",
                source_tag,
                "Pair SMS opt-in with early drop access or restock alerts instead of generic 10%-off popups.",
            ))

    if total_rev_share < 20.0:
        findings.append(Finding(
            "High", "Retention / Owned Revenue",
            f"Owned Email + SMS drives only {round(total_rev_share, 1)}% of revenue",
            "Over-reliance on paid ads leaves margins exposed when CPMs rise (healthy DTC target: 25–35%).",
            source_tag,
            "Build automated Welcome, Browse Abandonment, Cart Recovery, and Post-Purchase Cross-Sell flows before increasing ad spend.",
        ))

    return {
        "source_tag": source_tag,
        "channels": channels,
        "combined_revenue_share_pct": round(total_rev_share, 1),
    }, findings


def analyze_commerce_json(path: Path) -> Tuple[Dict[str, object], List[Finding]]:
    """Reads brand unit economics, hero product, public filing facts, and founder-confirmed competitors."""
    data = json.loads(path.read_text(encoding="utf-8"))
    findings: List[Finding] = []
    source_tag = data.get("source_tag", "Observed — Client / Public Filing")

    gm = _to_float(data.get("gross_margin_pct"))
    prev_gm = _to_float(data.get("prior_gross_margin_pct"))
    mkt_pct = _to_float(data.get("marketing_pct_of_revenue"))
    aov = _to_float(data.get("aov_usd"))
    free_ship = _to_float(data.get("free_shipping_threshold_usd"))

    if prev_gm > 0 and gm > 0 and (prev_gm - gm) >= 4.0:
        findings.append(Finding(
            "Critical", "Unit Economics / Margin",
            f"Gross margin compressed from {prev_gm}% to {gm}% (-{round(prev_gm - gm, 1)} pts)",
            "Margin erosion signals heavy discounting, over-assortment, or rising fulfillment costs.",
            source_tag,
            "Cut perpetual promos, spotlight full-price hero SKUs with proof-first storytelling, and prune slow-moving inventory.",
        ))

    if mkt_pct >= 25.0:
        findings.append(Finding(
            "Critical", "Paid Acquisition / Efficiency",
            f"Marketing spend reached {mkt_pct}% of net revenue",
            "Spending nearly a third of revenue on marketing while organic/repeat velocity slows is unsustainable.",
            source_tag,
            "Shift budget from broad discounting toward retention flows, wholesale/community partnerships, and high-intent search.",
        ))

    if free_ship > 0 and aov > 0 and free_ship > aov * 1.4:
        findings.append(Finding(
            "Medium", "CRO / Basket Math",
            f"Free-shipping threshold (${int(free_ship)}) sits far above AOV (${int(aov)})",
            "Shoppers see an unreachable shipping bar and abandon cart instead of adding a second item.",
            source_tag,
            "Set free shipping ~15–20% above AOV and add a 1-click cart add-on priced to close the gap.",
        ))

    return data, findings


def compute_icp_score(
    findings: List[Finding],
    commerce: Optional[Dict[str, object]] = None,
) -> Dict[str, object]:
    """
    Implements Soma's 10-point Outbound ICP Qualification Rubric (soma-outbound-gtm):
      1. 90-day catalyst (0-2)
      2. Real conversion path (0-2)
      3. Budget fit (0-2)
      4. Visible friction (0-2)
      5. Direct access (0-2)
    """
    crit_or_high = sum(1 for f in findings if f.severity in ("Critical", "High"))
    visible_friction = 2 if crit_or_high >= 3 else (1 if crit_or_high >= 1 else 0)
    real_funnel = 2 if commerce and commerce.get("aov_usd") else 1
    budget_fit = 2 if commerce and _to_float(commerce.get("annual_revenue_usd")) >= 500_000 else 1
    catalyst = 2 if commerce and commerce.get("upcoming_catalyst") else 1
    direct_access = 1  # Default until founder/decision-maker contact is verified

    total = visible_friction + real_funnel + budget_fit + catalyst + direct_access
    tier = "Priority (8–10): Build 10-min teardown + Loom" if total >= 8 else (
        "Light Touch (5–7): Send 3-line observation note" if total >= 5 else "Skip (0–4)"
    )
    sharpest = next((f for f in findings if f.severity == "Critical"), None) or (findings[0] if findings else None)

    return {
        "total": total,
        "max": 10,
        "tier": tier,
        "breakdown": {
            "90-Day Catalyst": catalyst,
            "Real Conversion Path": real_funnel,
            "Budget Fit": budget_fit,
            "Visible Friction": visible_friction,
            "Direct Access": direct_access,
        },
        "sharpest_hook": sharpest.title if sharpest else "Manual review required",
    }
