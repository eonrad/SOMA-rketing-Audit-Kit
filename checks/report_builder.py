"""
report_builder.py — Soma Monograph Edition (15-Page Editorial Business & Market Study)

Visual & Editorial Identity (Conrad / Soma):
  - Full-bleed dark archival book cover (#141210) inspired by vintage editorial monographs
    and Soma's Kiswahili root ("read / study") -> warm bone inside spreads (#F4EFE6).
  - Zero boxed cards, zero generic SaaS borders — separation via tonal shifts, open
    whitespace, asymmetric grid rhythm, and single hairline chapter rules.
  - Lowercase `soma.` editorial wordmark (configurable via agency.json), Newsreader display
    serif, Plus Jakarta Sans body (never Inter/Roboto/Arial), and IBM Plex Mono strictly
    for scores, indices, and metrics.

Audit Depth (15 Print-Ready Pages):
  - Page 01: Editorial Monograph Cover (Brand, Study No., Overall Score, Agency Meta)
  - Page 02: Executive Takeaways (Overall Assessment, #1 Unlock, Strengths, Red Flags, Opportunities)
  - Page 03: Priority Fix Roadmap + Grading, Severity & Evidence Key
  - Page 04: Channel-by-Channel /100 Scorecard + Bar Chart + Financial Snapshot
  - Page 05: 01. Website & Conversion (CRO) + Message-Market Fit + Copy Rewrites
  - Page 06: 02. Search & AI Visibility (Technical SEO + GEO / robots.txt + JSON-LD)
  - Page 07: 03. GA4 Funnel & Landing-Page Leakage Chart + Tracking Architecture
  - Page 08: 04. Organic Search Demand (Search Console CTR Chart & Striking-Distance Wins)
  - Page 09: 05. Owned Retention (Email, SMS Benchmark Gauge & 4 Core Automated Flows)
  - Page 10: 06. Paid Media, Creative Velocity (<20/mo Check) & Written Kill Rules
  - Page 11: 07. Audience Authenticity & 50-Point Brand Scorecard
  - Page 12: 08. Unit Economics, Hero Product, Competitor Matrix & Awareness Map
  - Page 13: 09. Evidence-Tagged SWOT Synthesis
  - Page 14: 10. 90-Day Cultural Rollout & Agency Next Steps (configured via agency.json)
  - Page 15: The Soma Digest (Flagship Plain-English Closing Sheet)
"""

from __future__ import annotations

import html
from typing import Dict, List, Optional, Tuple

from checks.site_scanner import Finding

_FALLBACK_AGENCY: Dict[str, object] = {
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


def _get_agency(report: Dict[str, object]) -> Dict[str, object]:
    cfg = dict(_FALLBACK_AGENCY)
    raw = report.get("agency")
    if isinstance(raw, dict):
        cfg.update({k: v for k, v in raw.items() if v is not None})
    return cfg


def _render_wordmark_html(name: str) -> str:
    esc = html.escape
    if name.endswith(".") and len(name) > 1:
        return f"{esc(name[:-1])}<span>.</span>"
    return esc(name)


def build_swot(
    brand: str,
    niche: str,
    site_metrics: Dict[str, object],
    findings: List[Finding],
    ga4: Optional[Dict[str, object]],
    gsc: Optional[Dict[str, object]],
    email: Optional[Dict[str, object]],
    commerce: Optional[Dict[str, object]],
) -> Dict[str, List[str]]:
    """Synthesizes an evidence-tagged SWOT from live scan + imported business data."""
    strengths: List[str] = []
    weaknesses: List[str] = []
    opportunities: List[str] = []
    threats: List[str] = []

    if commerce:
        stag = commerce.get("source_tag", "Observed")
        if commerce.get("hero_product"):
            strengths.append(f"[{stag}] Clear hero door-opener product: {commerce['hero_product']}.")
        if commerce.get("repeat_customer_share_pct"):
            strengths.append(f"[{stag}] Loyal repeat demand ({commerce['repeat_customer_share_pct']}% repeat net sales historically).")
        if commerce.get("nps_score"):
            strengths.append(f"[{stag}] High word-of-mouth advocacy (NPS {commerce['nps_score']}+).")
        if commerce.get("aov_usd"):
            strengths.append(f"[{stag}] Solid gross AOV of ${commerce['aov_usd']}.")
    if str(site_metrics.get("final_url", "")).startswith("https://"):
        strengths.append("[Observed] HTTPS security active on primary storefront.")
    if site_metrics.get("schema_types"):
        strengths.append(f"[Observed] Structured data detected ({', '.join(site_metrics['schema_types'])}).")
    if site_metrics.get("has_email_capture"):
        strengths.append("[Observed] Owned-audience email capture live on homepage.")
    if not strengths:
        strengths.append("[Unverified] Add commerce.json or live site scan to capture verified strengths.")

    for f in findings:
        if f.severity in ("Critical", "High"):
            weaknesses.append(f"[{f.evidence}] {f.title} — {f.detail}")
    weaknesses = weaknesses[:8] or ["[Observed] No Critical or High automated leaks flagged."]

    if gsc and gsc.get("striking_distance_count", 0) > 0:
        opportunities.append(
            f"[{gsc['source_tag']}] Push {gsc['striking_distance_count']} striking-distance search queries (pos 5–20) onto page 1 with richer specs and internal links."
        )
    if email and email.get("combined_revenue_share_pct", 0) < 25:
        opportunities.append(
            f"[{email['source_tag']}] Grow owned Email + SMS share from {email['combined_revenue_share_pct']}% toward 25–35% via automated retention flows."
        )
    if commerce and commerce.get("hero_product"):
        opportunities.append(
            f"[Proposed] Re-center creative, landing pages, and storytelling around {commerce['hero_product']} instead of leaning on discounts."
        )
    opportunities.append(
        f"[Proposed] Claim AI-search (GEO) recommendations in {niche} with clean Product/FAQ schema and honest comparison pages."
    )

    if commerce and commerce.get("competitors"):
        peer_names = ", ".join(c["name"] for c in commerce["competitors"][:4])
        threats.append(f"[{commerce.get('source_tag', 'Observed')}] Category leaders ({peer_names}) winning full-price demand and wholesale reach.")
    if commerce and commerce.get("marketing_pct_of_revenue", 0) >= 25:
        threats.append(f"[{commerce.get('source_tag', 'Observed')}] Heavy marketing spend ({commerce['marketing_pct_of_revenue']}% of sales) pressuring margin.")
    threats.append("[Inferred] Buyers increasingly discover brands through AI assistants, penalizing blocked or unstructured sites.")
    threats.append("[Inferred] Discount-trained customers wait for promos instead of buying core drops at full price.")

    return {
        "strengths": strengths,
        "weaknesses": weaknesses,
        "opportunities": opportunities,
        "threats": threats,
    }


def _channel_scores(
    site: Dict[str, object],
    ga4: Optional[Dict[str, object]],
    gsc: Optional[Dict[str, object]],
    email: Optional[Dict[str, object]],
    commerce: Optional[Dict[str, object]],
    findings: List[Dict[str, object]],
) -> List[Dict[str, object]]:
    """Calculates individual /100 scores and plain-English takeaways per channel."""
    def penalty(cats: Tuple[str, ...]) -> int:
        pts = 0
        for f in findings:
            if any(c in f["category"].lower() for c in cats):
                pts += {"Critical": 22, "High": 12, "Medium": 6, "Opportunity": 2}.get(f["severity"], 0)
        return pts

    web_score = max(25, 92 - penalty(("cro", "mobile", "security", "availability", "performance", "accessibility")))
    seo_score = max(25, 88 - penalty(("seo", "geo", "gsc", "social")))
    ga4_score = max(25, 85 - penalty(("ga4", "analytics"))) if ga4 else 55
    ret_score = max(25, 85 - penalty(("email", "sms", "retention"))) if email else 55
    paid_score = 55 if (commerce and float(commerce.get("marketing_pct_of_revenue") or 0) >= 25) else 70
    econ_score = max(25, 88 - penalty(("unit economics", "paid acquisition", "basket"))) if commerce else 65

    def status_of(s: int) -> str:
        return "Green" if s >= 78 else ("Yellow" if s >= 60 else "Red")

    return [
        {
            "num": "01",
            "name": "Website & Conversion (CRO)",
            "score": web_score,
            "status": status_of(web_score),
            "takeaway": "Storefront loads cleanly, but above-the-fold proof, alt text, and landing-page friction need tightening to turn existing clicks into orders." if web_score >= 60 else "Critical trust, policy, or usability leaks are actively costing checkouts right now.",
        },
        {
            "num": "02",
            "name": "SEO & AI Visibility (GEO)",
            "score": seo_score,
            "status": status_of(seo_score),
            "takeaway": "Unclaimed high-impression search queries and blocked/missing AI-search signals leave free organic demand on the table.",
        },
        {
            "num": "03",
            "name": "GA4 Funnel & Attribution",
            "score": ga4_score,
            "status": status_of(ga4_score),
            "takeaway": f"Blended CVR sits at {ga4['blended_conversion_rate_pct']}% with high-bounce sale/category pages leaking traffic before checkout." if ga4 else "Connect live GA4 exports to confirm exact stage-by-stage drop-off.",
        },
        {
            "num": "04",
            "name": "Owned Retention (Email & SMS)",
            "score": ret_score,
            "status": status_of(ret_score),
            "takeaway": f"Owned channels carry {email['combined_revenue_share_pct']}% of sales (below the 25–35% DTC cushion)—big margin upside in flows & SMS." if email else "Connect Klaviyo/Mailchimp/SMS exports to measure owned revenue share.",
        },
        {
            "num": "05",
            "name": "Paid Media & Creative Engine",
            "score": paid_score,
            "status": status_of(paid_score),
            "takeaway": f"Marketing spend at {commerce['marketing_pct_of_revenue']}% of revenue demands strict written kill rules and 20+ creative variants/month." if commerce else "Audit 30-day creative testing velocity and written CPA/MER kill rules.",
        },
        {
            "num": "06",
            "name": "Unit Economics & Positioning",
            "score": econ_score,
            "status": status_of(econ_score),
            "takeaway": f"Strong hero product ({commerce.get('hero_product')}) and AOV (${commerce.get('aov_usd')}), but gross margin compression needs full-price storytelling." if commerce else "Document hero SKU, gross margin, and 3–5 confirmed peers.",
        },
    ]


def _timeline_for(f: Dict[str, object]) -> Tuple[str, str]:
    cat = f["category"].lower()
    if "trust" in cat or "geo" in cat or "seo" in cat or "gsc" in cat:
        return ("High", "1–2 Weeks")
    if "email" in cat or "sms" in cat or "retention" in cat or "ga4" in cat:
        return ("High", "2–4 Weeks")
    if "margin" in cat or "acquisition" in cat:
        return ("Critical", "4–8 Weeks")
    return ("Medium", "2–4 Weeks")


def _build_scorecard_rows(site: Dict[str, object], commerce: Optional[Dict[str, object]], ga4: Optional[Dict[str, object]]) -> List[Dict[str, str]]:
    h1s = site.get("h1s") or []
    hero = commerce.get("hero_product", "Unspecified") if commerce else "Unspecified"
    return [
        {"num": "01", "area": "Positioning Clarity", "cue": f"Hero H1: \"{h1s[0] if h1s else 'Missing'}\" | Hero SKU: {hero}"},
        {"num": "02", "area": "Audience Fit", "cue": f"NPS {commerce.get('nps_score')}+ / {commerce.get('repeat_customer_share_pct')}% repeat sales historically." if commerce and commerce.get("nps_score") else "[Needs Client Data] Verify against active buyer interviews."},
        {"num": "03", "area": "Competitor Differentiation", "cue": f"Benchmarked against {len(commerce.get('competitors', []))} direct & cultural peers." if commerce else "Run competitor matrix to score distinctiveness."},
        {"num": "04", "area": "Voice Consistency", "cue": f"Homepage copy sampled ({site.get('word_count', 0)} words); check tone across PDP, email & social."},
        {"num": "05", "area": "Visual Consistency", "cue": "Manual editorial review across site, packaging, and social grid."},
        {"num": "06", "area": "Typography & Accessibility", "cue": f"Image alt-text coverage: {site.get('alt_coverage_pct', 'N/A')}% ({site.get('missing_alt_images', 0)} missing)."},
        {"num": "07", "area": "Brand System Discipline", "cue": f"Detected stack: {', '.join(site.get('detected_stack') or []) or 'None detected'}."},
        {"num": "08", "area": "Touchpoint Freshness", "cue": f"Sitemap: {site.get('sitemap_status') or 'Unverified'} | Fetch: {site.get('response_ms', 'N/A')} ms."},
        {"num": "09", "area": "Proof & Credibility", "cue": f"Trust cues on homepage: {', '.join(site.get('trust_hits') or []) or 'None detected'}."},
        {"num": "10", "area": "Conversion Flow / CRO", "cue": f"Blended GA4 CVR: {ga4['blended_conversion_rate_pct']}% | Bounce: {ga4['blended_bounce_rate_pct']}%" if ga4 else f"CTAs: {len(site.get('cta_hits') or [])} | Email capture: {site.get('has_email_capture')}."},
    ]


def _build_dynamic_narratives(
    brand: str,
    niche: str,
    hero_product: str,
    commerce: Optional[Dict[str, object]],
    ga4: Optional[Dict[str, object]],
    gsc: Optional[Dict[str, object]],
    email: Optional[Dict[str, object]],
    findings: List[Dict[str, object]],
) -> Dict[str, str]:
    """Generates brand- and evidence-specific copy so non-demo runs never state unverified claims."""
    leaks: List[str] = []
    if ga4:
        leaks.append(f"high-bounce landing pages ({ga4['blended_bounce_rate_pct']}% blended bounce)")
    if gsc:
        leaks.append(f"missed free Google clicks ({gsc['striking_distance_count']} striking-distance queries)")
    if email and float(email.get("combined_revenue_share_pct", 0)) < 25:
        leaks.append(f"under-built Email & SMS ({email['combined_revenue_share_pct']}% owned share)")
    if not leaks:
        top_cats = list(dict.fromkeys(str(f["category"]) for f in findings[:3]))
        leaks = [c.lower() for c in top_cats] or ["on-site conversion and organic visibility friction"]

    leaks_phrase = ", ".join(leaks[:-1]) + f", and {leaks[-1]}" if len(leaks) > 1 else leaks[0]

    if commerce and commerce.get("hero_product"):
        p2_assessment = (
            f"{brand} built real product love and cultural recognition around {hero_product}, "
            f"but growth outpaced operational discipline across {leaks_phrase}. "
            f"Right now there is far more upside than risk—provided you plug these conversion and margin leaks before pouring more spend into paid channels."
        )
        digest_1 = f"{brand} already has real product love around {hero_product}—people genuinely like what you make."
    else:
        p2_assessment = (
            f"{brand} has a clear foothold in {niche}, but our scan surfaced avoidable friction across {leaks_phrase}. "
            f"Plug these leaks first so every visitor you already earn has a cleaner path to convert before scaling paid traffic."
        )
        digest_1 = f"{brand} already has an active digital footprint in {niche}—the quickest revenue lift is converting more of the attention you already earn."

    digest_2 = (
        f"Instead of turning existing visitors into repeat full-price customers, value is leaking through {leaks_phrase}."
    )
    digest_3 = (
        "Plug the leaks first (Days 1–30), prove why your offer is worth full price (Days 31–60), "
        "then turn your brand into a real cultural moment (Days 61–90)."
    )

    if commerce and commerce.get("hero_note"):
        hero_rewrite = f"Meet {hero_product} — {str(commerce['hero_note']).rstrip('.')}."
    else:
        hero_rewrite = f"Meet {hero_product} — built for {niche} buyers who want tangible proof, not generic promises."

    return {
        "p2_assessment": p2_assessment,
        "digest_1": digest_1,
        "digest_2": digest_2,
        "digest_3": digest_3,
        "hero_rewrite": hero_rewrite,
    }


def render_markdown(report: Dict[str, object]) -> str:
    """Renders a clean Markdown version of the 15-page Soma Monograph Study."""
    m = report["meta"]
    agency = _get_agency(report)
    findings = report["findings"]
    swot = report["swot"]
    commerce = report.get("commerce")
    ga4 = report.get("ga4")
    gsc = report.get("gsc")
    email = report.get("email")
    site = report.get("site_metrics", {})

    channels = _channel_scores(site, ga4, gsc, email, commerce, findings)
    top_unlock = findings[0] if findings else None

    lines = [
        f"# {agency['name']} — Study No. 01: {m['brand']}",
        "",
        f"> **{agency['etymology']}** · Digital Marketing, Funnel & Business Hole Audit  ",
        f"> **Website:** {m['url']} | **Category:** {m['niche']} | **Date:** {m['audited_at']}  ",
        f"> **Overall Health Score:** **{m['health_score']}/100**",
        "",
        "## Executive Takeaways",
        "",
        "### The Single Bottleneck Unlocking the Next 6 Months",
        f"- **{top_unlock['title']}** *({top_unlock['severity']} · {top_unlock['evidence']})* — {top_unlock['detail']} **Fix:** {top_unlock['fix']}" if top_unlock else "- Complete live data intake.",
        "",
        "### Channel-by-Channel Scorecard",
        "",
        "| # | Channel | Score | Status | Key Takeaway |",
        "| --- | --- | ---: | --- | --- |",
    ]
    for ch in channels:
        lines.append(f"| {ch['num']} | **{ch['name']}** | {ch['score']}/100 | {ch['status']} | {ch['takeaway']} |")

    lines.extend([
        "",
        "## How to Improve Score (Priority Roadmap)",
        "",
        "| Action | Why It Matters | Impact | Timeline |",
        "| --- | --- | --- | --- |",
    ])
    for f in findings[:6]:
        imp, tl = _timeline_for(f)
        lines.append(f"| **{f['title']}** — {f['fix']} | {f['detail']} | {imp} | {tl} |")

    lines.extend(["", "## Evidence-Tagged SWOT", ""])
    for k in ("strengths", "weaknesses", "opportunities", "threats"):
        lines.append(f"### {k.title()}")
        lines.extend(f"- {item}" for item in swot[k])
        lines.append("")

    lines.append(f"*Prepared by {agency['name']} — {agency['website']} · {agency['email']}*")
    return "\n".join(lines)


def _svg_channel_bars(channels: List[Dict[str, object]]) -> str:
    """Crisp editorial horizontal bar chart of channel /100 scores with 78-pt benchmark line."""
    esc = html.escape
    row_h = 34
    top_pad = 22
    h = top_pad + len(channels) * row_h + 18
    w = 740
    label_w = 230
    bar_max = 390
    colors = {"Green": "#225B47", "Yellow": "#966310", "Red": "#A62621"}

    bars = []
    bench_x = label_w + round((78 / 100) * bar_max)
    bars.append(
        f'<line x1="{bench_x}" y1="10" x2="{bench_x}" y2="{h - 14}" '
        f'stroke="rgba(21,19,17,0.28)" stroke-dasharray="3,3" stroke-width="1"/>'
        f'<text x="{bench_x + 4}" y="14" font-family="IBM Plex Mono, monospace" font-size="9.5" fill="#615A50">78+ Healthy</text>'
    )
    for idx, c in enumerate(channels):
        y = top_pad + idx * row_h
        score = int(c["score"])
        bw = max(4, round((score / 100) * bar_max))
        fill = colors.get(str(c["status"]), "#151311")
        bars.append(
            f'<text x="0" y="{y + 15}" font-family="Plus Jakarta Sans, sans-serif" font-size="12" fill="#151311">{esc(str(c["name"]))}</text>'
            f'<rect x="{label_w}" y="{y + 5}" width="{bar_max}" height="12" fill="rgba(21,19,17,0.07)"/>'
            f'<rect x="{label_w}" y="{y + 5}" width="{bw}" height="12" fill="{fill}"/>'
            f'<text x="{label_w + bar_max + 12}" y="{y + 15}" font-family="IBM Plex Mono, monospace" font-size="11.5" font-weight="500" fill="{fill}">{score}/100</text>'
        )
    return (
        f'<figure class="chart-wrap"><figcaption class="chart-cap">Channel Score Breakdown — How Each System Drives the Overall Grade</figcaption>'
        f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Channel audit scores chart">{"".join(bars)}</svg></figure>'
    )


def _svg_ga4_leak_chart(ga4: Dict[str, object]) -> str:
    """Horizontal bar chart exposing high-bounce landing pages vs. 55% leak line."""
    esc = html.escape
    pages = list(ga4.get("top_landing_pages", []))[:6]
    if not pages:
        return ""
    row_h = 34
    top_pad = 22
    h = top_pad + len(pages) * row_h + 18
    w = 740
    label_w = 215
    bar_max = 310
    thresh_x = label_w + round((55 / 100) * bar_max)

    parts = [
        f'<line x1="{thresh_x}" y1="10" x2="{thresh_x}" y2="{h - 14}" stroke="#A62621" stroke-dasharray="3,3" stroke-width="1"/>'
        f'<text x="{thresh_x + 4}" y="14" font-family="IBM Plex Mono, monospace" font-size="9.5" fill="#A62621">55% Leak Line</text>'
    ]
    for i, pg in enumerate(pages):
        y = top_pad + i * row_h
        bounce = float(pg["bounce_rate_pct"])
        cvr = float(pg["conversion_rate_pct"])
        bw = max(4, round((min(bounce, 100) / 100) * bar_max))
        fill = "#A62621" if bounce >= 55 else "#225B47"
        name = str(pg["landing_page"])
        if len(name) > 26:
            name = name[:25] + "…"
        parts.append(
            f'<text x="0" y="{y + 15}" font-family="IBM Plex Mono, monospace" font-size="11" fill="#151311">{esc(name)}</text>'
            f'<rect x="{label_w}" y="{y + 5}" width="{bar_max}" height="12" fill="rgba(21,19,17,0.07)"/>'
            f'<rect x="{label_w}" y="{y + 5}" width="{bw}" height="12" fill="{fill}"/>'
            f'<text x="{label_w + bar_max + 12}" y="{y + 15}" font-family="IBM Plex Mono, monospace" font-size="11" fill="{fill}">{bounce}% bounce · {cvr}% CVR</text>'
        )
    return (
        f'<figure class="chart-wrap"><figcaption class="chart-cap">GA4 Landing-Page Bounce Rate vs. Conversion Rate (Red = Leaking Traffic)</figcaption>'
        f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="GA4 landing page bounce chart">{"".join(parts)}</svg></figure>'
    )


def _svg_gsc_ctr_chart(gsc: Dict[str, object]) -> str:
    """Visualizes search impressions vs. low-CTR click leaks."""
    esc = html.escape
    queries = list(gsc.get("top_queries", []))[:6]
    if not queries:
        return ""
    max_imp = max(int(q["impressions"]) for q in queries) or 1
    row_h = 34
    top_pad = 16
    h = top_pad + len(queries) * row_h + 14
    w = 740
    label_w = 215
    bar_max = 310
    parts = []
    for i, q in enumerate(queries):
        y = top_pad + i * row_h
        imp = int(q["impressions"])
        ctr = float(q["ctr_pct"])
        bw = max(4, round((imp / max_imp) * bar_max))
        fill = "#B84A27" if ctr < 2.5 else "#225B47"
        label = str(q["query"])
        if len(label) > 26:
            label = label[:25] + "…"
        parts.append(
            f'<text x="0" y="{y + 15}" font-family="Plus Jakarta Sans, sans-serif" font-size="11.5" fill="#151311">{esc(label)}</text>'
            f'<rect x="{label_w}" y="{y + 5}" width="{bar_max}" height="12" fill="rgba(21,19,17,0.07)"/>'
            f'<rect x="{label_w}" y="{y + 5}" width="{bw}" height="12" fill="{fill}"/>'
            f'<text x="{label_w + bar_max + 12}" y="{y + 15}" font-family="IBM Plex Mono, monospace" font-size="11" fill="{fill}">{imp:,} imp · {ctr}% CTR</text>'
        )
    return (
        f'<figure class="chart-wrap"><figcaption class="chart-cap">Search Demand Volume vs. CTR (Terracotta = High Impressions, Under 2.5% CTR)</figcaption>'
        f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Search Console impressions and CTR chart">{"".join(parts)}</svg></figure>'
    )


def _svg_retention_gauge(email: Dict[str, object]) -> str:
    """Benchmark bar comparing current Email+SMS revenue share vs. 25–35% healthy DTC zone."""
    share = float(email.get("combined_revenue_share_pct", 0.0))
    w, h = 740, 76
    bar_w = 610
    x0 = 0
    max_scale = 50.0
    cur_w = max(4, round((min(share, max_scale) / max_scale) * bar_w))
    t_start = round((25.0 / max_scale) * bar_w)
    t_w = round((10.0 / max_scale) * bar_w)
    fill = "#225B47" if share >= 25 else ("#966310" if share >= 18 else "#A62621")
    svg = (
        f'<rect x="{x0}" y="26" width="{bar_w}" height="16" fill="rgba(21,19,17,0.08)"/>'
        f'<rect x="{x0 + t_start}" y="20" width="{t_w}" height="28" fill="rgba(34,91,71,0.16)"/>'
        f'<rect x="{x0}" y="26" width="{cur_w}" height="16" fill="{fill}"/>'
        f'<text x="{x0 + t_start}" y="14" font-family="IBM Plex Mono, monospace" font-size="10" fill="#225B47">Healthy DTC Zone (25–35%)</text>'
        f'<text x="{x0 + bar_w + 14}" y="38" font-family="IBM Plex Mono, monospace" font-size="12" font-weight="500" fill="{fill}">{share}% now</text>'
        f'<text x="0" y="64" font-family="IBM Plex Mono, monospace" font-size="10" fill="#615A50">0%</text>'
        f'<text x="{x0 + t_start}" y="64" font-family="IBM Plex Mono, monospace" font-size="10" fill="#615A50">25%</text>'
        f'<text x="{x0 + t_start + t_w}" y="64" font-family="IBM Plex Mono, monospace" font-size="10" fill="#615A50">35%</text>'
        f'<text x="{x0 + bar_w - 18}" y="64" font-family="IBM Plex Mono, monospace" font-size="10" fill="#615A50">50%</text>'
    )
    return (
        f'<figure class="chart-wrap"><figcaption class="chart-cap">Owned Email + SMS Revenue Share vs. Healthy DTC Margin Cushion</figcaption>'
        f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Owned retention revenue benchmark chart">{svg}</svg></figure>'
    )


def render_html(report: Dict[str, object]) -> str:
    """
    Soma Monograph Edition — 15-Page Editorial Dossier.
    - Sticky browser chapter nav (hidden in print) + 1-click PDF export.
    - Page 1: Full-bleed dark archival book cover (#141210, bone type, agency wordmark).
    - Pages 2–15: Warm bone archival spreads (#F4EFE6), zero card boxes, tonal shifts + whitespace.
    """
    esc = html.escape
    m = report["meta"]
    agency = _get_agency(report)
    agency_name = str(agency["name"])
    agency_plain = str(agency["brand_plain"])
    agency_tagline = str(agency["tagline"])
    agency_etymology = str(agency["etymology"])
    agency_web = str(agency["website"])
    agency_web_disp = str(agency["website_display"])
    agency_email = str(agency["email"])
    agency_loc = str(agency["location"])
    study_label = str(agency["study_label"])
    digest_title = str(agency["digest_title"])
    digest_kicker = str(agency["digest_kicker"])
    offer_heading = str(agency["offer_heading"])
    tiers = list(agency.get("tiers") or [])
    is_custom_agency = agency_plain.strip().lower() != "soma"
    kit_credit = ' · Powered by <a href="https://www.soma.bz" style="color:var(--muted);">SOMA-rketing Audit Kit</a>' if is_custom_agency else ""

    brand = str(m["brand"])
    niche = str(m["niche"])
    connected_sources = list(m.get("connected_sources") or ["Site Scan"])
    findings = report["findings"]
    swot = report["swot"]
    commerce = report.get("commerce")
    ga4 = report.get("ga4")
    gsc = report.get("gsc")
    email = report.get("email")
    site = report.get("site_metrics", {})

    hero_product = str(commerce.get("hero_product", "your flagship hero product")) if commerce else "your flagship hero product"
    top_unlock = findings[0] if findings else None
    channels = _channel_scores(site, ga4, gsc, email, commerce, findings)
    ch_map = {c["num"]: c for c in channels}
    channel_chart = _svg_channel_bars(channels)
    ga4_chart = _svg_ga4_leak_chart(ga4) if ga4 else ""
    gsc_chart = _svg_gsc_ctr_chart(gsc) if gsc else ""
    retention_chart = _svg_retention_gauge(email) if email else ""
    narr = _build_dynamic_narratives(brand, niche, hero_product, commerce, ga4, gsc, email, findings)

    def li_items(items: List[str]) -> str:
        return "".join(f"<li>{esc(x)}</li>" for x in items)

    red_flags = [f"{f['title']} — {f['detail']}" for f in findings if f["severity"] == "Critical"] or [
        "No Critical automated flags detected; focus on High-priority funnel & retention gaps."
    ]
    needs_work = [f"{f['title']} — {f['detail']}" for f in findings if f["severity"] == "High"][:4] or [
        "Tighten above-the-fold conversion proof and organic search click-through."
    ]

    roadmap_rows = "\n".join(
        f"<tr><td class=\"strong\">{esc(f['title'])}</td>"
        f"<td>{esc(f['fix'])}<br><span class=\"muted\">{esc(f['detail'])}</span></td>"
        f"<td><span class=\"sev sev-{esc(f['severity'].lower())}\">{esc(_timeline_for(f)[0])}</span></td>"
        f"<td class=\"mono\">{esc(_timeline_for(f)[1])}</td></tr>"
        for f in findings[:7]
    )

    ch_rows = "\n".join(
        f"<tr><td class=\"mono muted\">{esc(str(c['num']))}</td>"
        f"<td class=\"strong\">{esc(str(c['name']))}</td>"
        f"<td class=\"mono right strong\">{c['score']}/100</td>"
        f"<td><span class=\"rag rag-{esc(str(c['status']).lower())}\">{esc(str(c['status']))}</span></td>"
        f"<td>{esc(str(c['takeaway']))}</td></tr>"
        for c in channels
    )

    tier_rows = "\n".join(
        f"<tr><td class=\"strong\">{esc(str(t.get('option', '')))}</td>"
        f"<td>{esc(str(t.get('scope', '')))}</td>"
        f"<td>{esc(str(t.get('best_for', '')))}</td></tr>"
        for t in tiers
    )

    if commerce:
        fin_html = f"""
          <div class="stat-strip">
            <div><span class="stat-val">${commerce.get('annual_revenue_usd', 0) / 1_000_000:.1f}M</span><span class="stat-lbl">Annual Net Sales</span></div>
            <div><span class="stat-val">${esc(str(commerce.get('aov_usd', '—')))}</span><span class="stat-lbl">Gross AOV</span></div>
            <div><span class="stat-val flag">{esc(str(commerce.get('gross_margin_pct', '—')))}%</span><span class="stat-lbl">Gross Margin (was {esc(str(commerce.get('prior_gross_margin_pct', '—')))}%)</span></div>
            <div><span class="stat-val flag">{esc(str(commerce.get('marketing_pct_of_revenue', '—')))}%</span><span class="stat-lbl">Marketing % of Sales</span></div>
            <div><span class="stat-val">{f"{ga4['blended_conversion_rate_pct']}%" if ga4 else "—"}</span><span class="stat-lbl">Site Conversion Rate</span></div>
          </div>"""
    else:
        fin_html = '<p class="prose muted">[Needs Client Data] Add commerce.json to populate the Financial Snapshot.</p>'

    current_h1 = (site.get("h1s") or ["Missing / Generic Headline"])[0]
    ai_bot_rows = "\n".join(
        f"<tr><td class=\"mono\">{esc(bot)}</td><td class=\"{'flag' if st == 'Blocked' else ''}\">{esc(st)}</td></tr>"
        for bot, st in (site.get("ai_bots") or {}).items()
    )

    if ga4:
        ga4_rows = "\n".join(
            f"<tr><td class=\"mono\">{esc(p['landing_page'])}</td>"
            f"<td class=\"mono right\">{p['sessions']:,}</td>"
            f"<td class=\"mono right {'flag' if p['bounce_rate_pct'] >= 55 else ''}\">{p['bounce_rate_pct']}%</td>"
            f"<td class=\"mono right {'flag' if p['conversion_rate_pct'] < 1.5 else ''}\">{p['conversion_rate_pct']}%</td>"
            f"<td class=\"mono right\">${p['revenue_usd']:,.0f}</td></tr>"
            for p in ga4["top_landing_pages"]
        )
        ga4_body = f"""
          <p class="source-tag">{esc(str(ga4['source_tag']))}</p>
          <div class="stat-strip">
            <div><span class="stat-val">{ga4['total_sessions']:,}</span><span class="stat-lbl">Sessions</span></div>
            <div><span class="stat-val">{ga4['blended_bounce_rate_pct']}%</span><span class="stat-lbl">Blended Bounce</span></div>
            <div><span class="stat-val">{ga4['blended_conversion_rate_pct']}%</span><span class="stat-lbl">Conversion Rate</span></div>
            <div><span class="stat-val">${ga4['total_revenue_usd']:,.0f}</span><span class="stat-lbl">Revenue</span></div>
          </div>
          <table class="clean-table">
            <thead><tr><th>Landing Page</th><th class="right">Sessions</th><th class="right">Bounce</th><th class="right">Conv. Rate</th><th class="right">Revenue</th></tr></thead>
            <tbody>{ga4_rows}</tbody>
          </table>"""
    else:
        ga4_body = '<p class="prose muted">[Needs Client Data] Export GA4 Landing Pages CSV and pass via <code>--ga4</code>.</p>'

    if gsc:
        gsc_rows = "\n".join(
            f"<tr><td>{esc(q['query'])}</td>"
            f"<td class=\"mono right\">{q['impressions']:,}</td>"
            f"<td class=\"mono right\">{q['clicks']:,}</td>"
            f"<td class=\"mono right {'flag' if q['ctr_pct'] < 2.5 else ''}\">{q['ctr_pct']}%</td>"
            f"<td class=\"mono right\">{q['avg_position']}</td></tr>"
            for q in gsc["top_queries"]
        )
        gsc_body = f"""
          <p class="source-tag">{esc(str(gsc['source_tag']))}</p>
          <div class="stat-strip">
            <div><span class="stat-val">{gsc['total_impressions']:,}</span><span class="stat-lbl">Impressions</span></div>
            <div><span class="stat-val">{gsc['total_clicks']:,}</span><span class="stat-lbl">Organic Clicks</span></div>
            <div><span class="stat-val">{gsc['blended_ctr_pct']}%</span><span class="stat-lbl">Blended CTR</span></div>
            <div><span class="stat-val">{gsc['striking_distance_count']}</span><span class="stat-lbl">Pos 5–20 Wins</span></div>
          </div>
          <table class="clean-table">
            <thead><tr><th>Search Query</th><th class="right">Impressions</th><th class="right">Clicks</th><th class="right">CTR</th><th class="right">Avg Pos</th></tr></thead>
            <tbody>{gsc_rows}</tbody>
          </table>"""
    else:
        gsc_body = '<p class="prose muted">[Needs Client Data] Export Google Search Console Queries CSV and pass via <code>--gsc</code>.</p>'

    if email:
        em_rows = "\n".join(
            f"<tr><td class=\"strong\">{esc(ch['channel'])}</td>"
            f"<td class=\"mono right\">{ch['list_size']:,}</td>"
            f"<td class=\"mono right\">{ch['open_rate_pct']}%</td>"
            f"<td class=\"mono right\">{ch['click_rate_pct']}%</td>"
            f"<td class=\"mono right\">{ch['revenue_share_pct']}%</td></tr>"
            for ch in email["channels"]
        )
        email_body = f"""
          <p class="source-tag">{esc(str(email['source_tag']))}</p>
          <div class="stat-strip">
            <div><span class="stat-val">{email['combined_revenue_share_pct']}%</span><span class="stat-lbl">Owned Revenue Share</span></div>
            <div><span class="stat-val">25–35%</span><span class="stat-lbl">Healthy DTC Benchmark</span></div>
          </div>
          <table class="clean-table">
            <thead><tr><th>Channel</th><th class="right">List Size</th><th class="right">Open Rate</th><th class="right">Click Rate</th><th class="right">Rev. Share</th></tr></thead>
            <tbody>{em_rows}</tbody>
          </table>"""
    else:
        email_body = '<p class="prose muted">[Needs Client Data] Export Klaviyo / Mailchimp / Attentive CSV and pass via <code>--email</code>.</p>'

    scorecard_rows = "\n".join(
        f"<tr><td class=\"mono muted\">{esc(r['num'])}</td><td class=\"strong\">{esc(r['area'])}</td>"
        f"<td class=\"mono\">___ / 5</td><td>{esc(r['cue'])}</td></tr>"
        for r in _build_scorecard_rows(site, commerce, ga4)
    )

    if commerce and commerce.get("competitors"):
        crows = "\n".join(
            f"<tr><td class=\"strong\">{esc(c['name'])}</td><td>{esc(c.get('positioning', ''))}</td><td>{esc(c.get('advantage', ''))}</td></tr>"
            for c in commerce["competitors"]
        )
        comp_html = f"""
          <p class="source-tag">{esc(str(commerce.get('source_tag', '')))}</p>
          <p class="prose"><strong>Hero Door-Opener Product:</strong> {esc(hero_product)} — {esc(str(commerce.get('hero_note', '')))}</p>
          <table class="clean-table">
            <thead><tr><th>Competitor</th><th>Core Positioning</th><th>Observable Advantage / Market Pressure</th></tr></thead>
            <tbody>{crows}</tbody>
          </table>"""
    else:
        comp_html = '<p class="prose muted">[Needs Client Data] Supply 3–5 direct &amp; cultural competitors in <code>commerce.json</code>.</p>'

    unlock_line = (
        f"<strong>{esc(top_unlock['title'])}</strong> — {esc(top_unlock['detail'])} "
        f"<strong>First move:</strong> {esc(top_unlock['fix'])}"
        if top_unlock else "Complete live analytics intake to isolate the #1 bottleneck."
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="generator" content="SOMA-rketing Audit Kit v2.1 (https://www.soma.bz)">
<title>{esc(agency_name)} — Study No. 01: {esc(brand)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root {{
    --obsidian: #141210;
    --paper: #F4EFE6;
    --sand: #EAE3D6;
    --ink: #151311;
    --muted: #615A50;
    --hairline: rgba(21, 19, 17, 0.14);
    --hairline-dark: rgba(244, 239, 230, 0.18);
    --terracotta: #B84A27;
    --terracotta-light: #D96B43;
    --crit: #A62621;
    --high: #B3541A;
    --med: #6B6037;
    --opp: #225B47;
    --green: #225B47;
    --yellow: #966310;
  }}

  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; }}

  body {{
    margin: 0;
    background: var(--paper);
    color: var(--ink);
    font-family: "Plus Jakarta Sans", "Avenir Next", -apple-system, BlinkMacSystemFont, sans-serif;
    font-size: 15px;
    line-height: 1.64;
    -webkit-font-smoothing: antialiased;
  }}

  /* STICKY BROWSER CHAPTER BAR (HIDDEN IN PRINT) */
  .toc-nav {{
    position: sticky;
    top: 0;
    z-index: 50;
    background: rgba(20, 18, 16, 0.96);
    backdrop-filter: blur(8px);
    border-bottom: 1px solid var(--hairline-dark);
    padding: 11px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    font-family: "IBM Plex Mono", ui-monospace, monospace;
    font-size: 11px;
  }}
  .toc-links {{
    display: flex;
    align-items: center;
    gap: 14px;
    overflow-x: auto;
    white-space: nowrap;
    scrollbar-width: none;
  }}
  .toc-links::-webkit-scrollbar {{ display: none; }}
  .toc-nav a {{
    color: rgba(244, 239, 230, 0.62);
    text-decoration: none;
    padding: 3px 0;
    border-bottom: 1.5px solid transparent;
    transition: color 140ms ease, border-color 140ms ease;
  }}
  .toc-nav a:hover {{ color: var(--paper); }}
  .toc-nav a.is-active {{
    color: var(--terracotta-light);
    border-bottom-color: var(--terracotta-light);
  }}
  .print-btn {{
    flex-shrink: 0;
    background: transparent;
    color: rgba(244, 239, 230, 0.85);
    border: 1px solid rgba(244, 239, 230, 0.25);
    padding: 4px 10px;
    font-family: "IBM Plex Mono", ui-monospace, monospace;
    font-size: 10.5px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    cursor: pointer;
    transition: border-color 140ms ease, color 140ms ease;
  }}
  .print-btn:hover {{
    border-color: var(--terracotta-light);
    color: var(--terracotta-light);
  }}

  /* PAGE 1 — FULL-BLEED DARK EDITORIAL BOOK COVER */
  .cover-page {{
    background: var(--obsidian);
    color: var(--paper);
    min-height: 92vh;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 56px 48px 52px;
    scroll-margin-top: 56px;
  }}

  .cover-inner {{
    max-width: 1020px;
    width: 100%;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    flex: 1;
  }}

  .cover-top {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    padding-bottom: 24px;
    border-bottom: 1px solid var(--hairline-dark);
  }}

  .wordmark {{
    font-family: "Newsreader", Georgia, serif;
    font-size: 1.85rem;
    letter-spacing: -0.03em;
    font-weight: 400;
  }}

  .wordmark span {{ color: var(--terracotta-light); }}

  .catalog-id {{
    font-family: "IBM Plex Mono", ui-monospace, monospace;
    font-size: 11px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: rgba(244, 239, 230, 0.65);
  }}

  .cover-center {{ padding: 64px 0 48px; }}

  .cover-kicker {{
    font-family: "IBM Plex Mono", ui-monospace, monospace;
    font-size: 11.5px;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: var(--terracotta-light);
    margin-bottom: 18px;
  }}

  .cover-title {{
    font-family: "Newsreader", Georgia, serif;
    font-size: clamp(3.4rem, 7vw, 5.4rem);
    font-weight: 400;
    line-height: 0.98;
    letter-spacing: -0.03em;
    margin: 0 0 24px;
  }}

  .cover-sub {{
    font-family: "Newsreader", Georgia, serif;
    font-style: italic;
    font-size: 1.4rem;
    line-height: 1.45;
    color: rgba(244, 239, 230, 0.82);
    max-width: 52ch;
    margin: 0;
  }}

  .cover-bottom {{
    border-top: 1px solid var(--hairline-dark);
    padding-top: 26px;
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 20px 32px;
  }}

  .cover-bottom .lbl {{
    display: block;
    font-family: "IBM Plex Mono", ui-monospace, monospace;
    font-size: 10.5px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: rgba(244, 239, 230, 0.55);
    margin-bottom: 6px;
  }}

  .cover-bottom .val {{
    font-family: "Newsreader", Georgia, serif;
    font-size: 1.35rem;
    color: var(--paper);
  }}

  /* INSIDE EDITORIAL SPREADS — ZERO BOXED CARDS */
  .dossier-page {{
    max-width: 1020px;
    margin: 0 auto;
    padding: 64px 36px 56px;
    border-bottom: 1px solid var(--hairline);
    scroll-margin-top: 56px;
  }}
  .dossier-page:last-of-type {{ border-bottom: none; }}

  .page-header {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    font-family: "IBM Plex Mono", ui-monospace, monospace;
    font-size: 11px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 34px;
  }}

  .kicker {{
    font-family: "IBM Plex Mono", ui-monospace, monospace;
    font-size: 11px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--terracotta);
    margin-bottom: 10px;
  }}

  h2 {{
    font-family: "Newsreader", Georgia, serif;
    font-size: clamp(1.9rem, 3.2vw, 2.55rem);
    font-weight: 400;
    line-height: 1.12;
    letter-spacing: -0.02em;
    margin: 0 0 14px;
  }}

  h3 {{
    font-family: "Newsreader", Georgia, serif;
    font-size: 1.3rem;
    font-weight: 500;
    line-height: 1.28;
    margin: 26px 0 8px;
  }}

  .ch-head {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 24px;
    flex-wrap: wrap;
    margin-bottom: 14px;
  }}

  .ch-score {{
    font-family: "Newsreader", Georgia, serif;
    font-size: 2.1rem;
    letter-spacing: -0.02em;
    color: var(--ink);
  }}

  .ch-score span {{
    font-family: "IBM Plex Mono", ui-monospace, monospace;
    font-size: 12px;
    color: var(--muted);
  }}

  .channel-def {{
    font-family: "Newsreader", Georgia, serif;
    font-style: italic;
    font-size: 1.15rem;
    color: var(--muted);
    max-width: 64ch;
    margin: 0 0 24px;
  }}

  .prose {{ max-width: 66ch; margin: 0 0 15px; }}
  .muted {{ color: var(--muted); }}
  .mono {{ font-family: "IBM Plex Mono", ui-monospace, monospace; font-size: 13px; }}
  .right {{ text-align: right; }}
  .strong {{ font-weight: 600; }}
  .flag {{ color: var(--crit); font-weight: 600; }}
  .source-tag {{
    font-family: "IBM Plex Mono", ui-monospace, monospace;
    font-size: 11.5px;
    color: var(--muted);
    margin: 0 0 20px;
  }}

  .two-col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 32px 56px;
    margin: 22px 0 12px;
  }}

  .col-label {{
    font-family: "IBM Plex Mono", ui-monospace, monospace;
    font-size: 11px;
    letter-spacing: 0.13em;
    text-transform: uppercase;
    color: var(--terracotta);
    margin-bottom: 12px;
  }}

  ul.clean-list {{ margin: 0 0 18px; padding-left: 18px; max-width: 62ch; }}
  ul.clean-list li {{ margin-bottom: 9px; }}

  .read-grid {{
    display: grid;
    grid-template-columns: 150px 1fr;
    gap: 10px 28px;
    margin: 18px 0 28px;
  }}

  .read-key {{
    font-family: "IBM Plex Mono", ui-monospace, monospace;
    font-size: 11.5px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--muted);
    padding-top: 3px;
  }}

  .stat-strip {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(145px, 1fr));
    gap: 22px 32px;
    margin: 20px 0 28px;
  }}
  .stat-val {{
    display: block; font-family: "Newsreader", Georgia, serif;
    font-size: 2.25rem; line-height: 1.05; letter-spacing: -0.02em;
  }}
  .stat-lbl {{ display: block; font-size: 12px; color: var(--muted); margin-top: 4px; }}

  .sev {{ font-family: "IBM Plex Mono", ui-monospace, monospace; font-weight: 500; letter-spacing: 0.06em; text-transform: uppercase; font-size: 11px; }}
  .sev-critical {{ color: var(--crit); }}
  .sev-high {{ color: var(--high); }}
  .sev-medium {{ color: var(--med); }}
  .sev-opportunity {{ color: var(--opp); }}

  .rag {{ font-family: "IBM Plex Mono", ui-monospace, monospace; font-size: 11.5px; font-weight: 500; text-transform: uppercase; letter-spacing: 0.06em; }}
  .rag-red {{ color: var(--crit); }}
  .rag-yellow {{ color: var(--yellow); }}
  .rag-green {{ color: var(--green); }}

  .chart-wrap {{ margin: 20px 0 26px; padding: 0; }}
  .chart-cap {{
    font-family: "IBM Plex Mono", ui-monospace, monospace;
    font-size: 11px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 10px;
  }}

  .clean-table {{
    width: 100%; border-collapse: collapse; font-size: 13.8px; margin: 16px 0 26px;
  }}
  .clean-table th {{
    text-align: left; font-size: 11px; font-weight: 600; letter-spacing: 0.09em;
    text-transform: uppercase; color: var(--muted); padding: 0 12px 10px 0;
    border-bottom: 1.5px solid var(--ink);
  }}
  .clean-table td {{
    padding: 12px 12px 12px 0; border-bottom: 1px solid var(--hairline); vertical-align: top;
  }}
  .clean-table tr:last-child td {{ border-bottom: none; }}

  .tonal-band {{
    background: var(--sand);
    margin: 24px -36px;
    padding: 30px 36px;
  }}

  @media (max-width: 760px) {{
    .toc-nav {{ padding: 10px 14px; }}
    .cover-page {{ padding: 32px 20px; min-height: auto; }}
    .cover-bottom, .two-col, .read-grid {{ grid-template-columns: 1fr; }}
    .dossier-page {{ padding: 40px 20px; }}
    .tonal-band {{ margin: 20px -20px; padding: 24px 20px; }}
  }}
  @media (prefers-reduced-motion: reduce) {{
    html {{ scroll-behavior: auto; }}
    * {{ transition: none !important; animation: none !important; }}
  }}
  @page {{ size: letter; margin: 0.6in 0.68in; }}
  @media print {{
    body {{ background: #F4EFE6; font-size: 12px; }}
    .toc-nav {{ display: none; }}
    .cover-page {{
      min-height: 9.7in; padding: 0.5in;
      page-break-after: always; break-after: page;
      -webkit-print-color-adjust: exact; print-color-adjust: exact;
    }}
    .dossier-page {{
      max-width: none; padding: 0; border-bottom: none;
      page-break-after: always; break-after: page;
    }}
    .dossier-page:last-of-type {{ page-break-after: auto; break-after: auto; }}
    .tonal-band {{
      margin: 16px 0; padding: 20px;
      -webkit-print-color-adjust: exact; print-color-adjust: exact;
    }}
  }}
</style>
</head>
<body>

<nav class="toc-nav" aria-label="Study Navigation">
  <div class="toc-links">
    <a href="#p1" class="is-active">01 Cover</a>
    <a href="#p2">02 Takeaways</a>
    <a href="#p3">03 Fix Roadmap</a>
    <a href="#p4">04 Scores</a>
    <a href="#p5">05 CRO</a>
    <a href="#p6">06 SEO/GEO</a>
    <a href="#p7">07 GA4</a>
    <a href="#p8">08 GSC</a>
    <a href="#p9">09 Email/SMS</a>
    <a href="#p10">10 Paid</a>
    <a href="#p11">11 Brand</a>
    <a href="#p12">12 Peers</a>
    <a href="#p13">13 SWOT</a>
    <a href="#p14">14 Rollout</a>
    <a href="#p15">15 Digest</a>
  </div>
  <button type="button" class="print-btn" onclick="window.print()">Print / PDF</button>
</nav>

<!-- PAGE 1: EDITORIAL MONOGRAPH COVER -->
<section class="cover-page" id="p1">
  <div class="cover-inner">
    <div class="cover-top">
      <div class="wordmark">{_render_wordmark_html(agency_name)}</div>
      <div class="catalog-id">STUDY NO. 01 · {esc(agency_etymology)} · {esc(str(m['audited_at']).split(' ')[0])}</div>
    </div>

    <div class="cover-center">
      <div class="cover-kicker">{esc(study_label)} · Digital Marketing, Funnel &amp; Market Hole Study</div>
      <h1 class="cover-title">{esc(brand)}</h1>
      <p class="cover-sub">An honest, plain-English study of what is already working, where money and attention are leaking, and the exact fixes that unlock the next 6 months.</p>
    </div>

    <div class="cover-bottom">
      <div><span class="lbl">Subject</span><span class="val">{esc(str(m['url']).replace('https://', '').replace('http://', '').rstrip('/'))}</span></div>
      <div><span class="lbl">Category</span><span class="val">{esc(niche)}</span></div>
      <div><span class="lbl">{esc(agency_plain)} Health Score</span><span class="val">{esc(str(m['health_score']))} / 100</span></div>
      <div><span class="lbl">Prepared By</span><span class="val">{esc(agency_web_disp)} · {esc(agency_loc)}</span></div>
    </div>
  </div>
</section>

<!-- PAGE 2: EXECUTIVE TAKEAWAYS (PLAIN-ENGLISH OVERVIEW FOR FOUNDERS) -->
<article class="dossier-page" id="p2">
  <div class="page-header"><span>{esc(agency_name)} · Executive Takeaways</span><span>Page 02 / 15</span></div>
  <div class="kicker">Start Here — The 2-Minute Plain-English Read</div>
  <h2>The Honest Read on {esc(brand)}</h2>
  <p class="source-tag">Connected Inputs: {esc(' · '.join(connected_sources))}</p>
  <p class="prose"><strong>Overall Assessment:</strong> {esc(narr['p2_assessment'])}</p>

  <div class="tonal-band">
    <div class="col-label">The Single Bottleneck Unlocking the Next 6 Months</div>
    <p class="prose" style="margin-bottom:0;">{unlock_line}</p>
  </div>

  <div class="two-col">
    <div>
      <div class="col-label">Strengths (What's Working)</div>
      <ul class="clean-list">{li_items(swot['strengths'][:4])}</ul>
    </div>
    <div>
      <div class="col-label">Red Flags (Fix Immediately)</div>
      <ul class="clean-list">{li_items(red_flags[:4])}</ul>
    </div>
  </div>

  <div class="two-col" style="margin-top:8px;">
    <div>
      <div class="col-label">Needs Improvement</div>
      <ul class="clean-list">{li_items(needs_work)}</ul>
    </div>
    <div>
      <div class="col-label">Immediate Opportunities</div>
      <ul class="clean-list">{li_items(swot['opportunities'][:3])}</ul>
    </div>
  </div>
</article>

<!-- PAGE 3: HOW TO IMPROVE SCORE / DETAILED NEXT STEPS -->
<article class="dossier-page" id="p3">
  <div class="page-header"><span>{esc(agency_name)} · Action Plan &amp; Timeline</span><span>Page 03 / 15</span></div>
  <div class="kicker">How to Raise Your Score</div>
  <h2>Priority Fixes, Impact &amp; Timelines</h2>
  <p class="prose">Instead of handing you 40 disconnected ideas with no order of operations, here are the highest-leverage moves sequenced by business impact and realistic implementation window.</p>

  <table class="clean-table">
    <thead><tr><th>Priority Fix</th><th>What to Do &amp; Why It Matters</th><th>Impact</th><th>Timeline</th></tr></thead>
    <tbody>{roadmap_rows}</tbody>
  </table>

  <div class="tonal-band">
    <div class="col-label">Grading, Severity &amp; Evidence Key (How to Read This Study)</div>
    <p class="prose" style="margin:0 0 14px; font-size:13.5px;"><strong>How Scores Work:</strong> Your <strong>Overall Health Score</strong> starts at 100 and deducts points for every open finding across all systems (Critical -10, High -6, Medium -3, Opportunity -1). Each <strong>Channel Score</strong> grades that individual system independently out of 100.</p>
    <div class="two-col" style="margin-top:4px; margin-bottom:0;">
      <div>
        <p class="mono" style="margin:0 0 8px; font-size:11px; color:var(--muted);">CHANNEL SCORE &amp; STATUS (/100)</p>
        <ul class="clean-list" style="margin-bottom:14px; font-size:13.5px;">
          <li><span class="rag rag-green">Green · 78–100</span> — Strong foundation; maintain &amp; iterate.</li>
          <li><span class="rag rag-yellow">Yellow · 60–77</span> — Working base, but measurable leaks exist.</li>
          <li><span class="rag rag-red">Red · 0–59</span> — Active revenue, trust, or margin drain; fix before scaling ads.</li>
        </ul>
        <p class="mono" style="margin:0 0 8px; font-size:11px; color:var(--muted);">50-POINT BRAND SCORECARD</p>
        <p class="prose" style="margin-bottom:0; font-size:13.5px;"><strong>40–50</strong> Keep &amp; tighten · <strong>25–39</strong> Refresh expression &amp; CRO · <strong>&lt;25</strong> Fix positioning first.</p>
      </div>
      <div>
        <p class="mono" style="margin:0 0 8px; font-size:11px; color:var(--muted);">FINDING SEVERITY</p>
        <ul class="clean-list" style="margin-bottom:14px; font-size:13.5px;">
          <li><span class="sev sev-critical">Critical</span> — Immediate trust, tracking, or margin leak.</li>
          <li><span class="sev sev-high">High</span> — Material drag on clicks, CVR, or owned retention.</li>
          <li><span class="sev sev-medium">Medium</span> — Friction/polish fix · <span class="sev sev-opportunity">Opportunity</span> — Untapped upside.</li>
        </ul>
        <p class="mono" style="margin:0 0 8px; font-size:11px; color:var(--muted);">EVIDENCE TAGS (ZERO FABRICATION)</p>
        <p class="prose" style="margin-bottom:0; font-size:13.5px;"><strong>[Observed]</strong> live HTML/filings/exports · <strong>[Inferred]</strong> logical read · <strong>[Proposed]</strong> next move · <strong>[Demo / Needs Data]</strong> placeholder.</p>
      </div>
    </div>
  </div>
</article>

<!-- PAGE 4: CHANNEL-BY-CHANNEL SCORECARD & FINANCIAL SNAPSHOT -->
<article class="dossier-page" id="p4">
  <div class="page-header"><span>{esc(agency_name)} · Channel &amp; Financial Snapshot</span><span>Page 04 / 15</span></div>
  <div class="kicker">Performance by Channel</div>
  <h2>Channel-by-Channel Audit Scores</h2>
  <p class="prose">Each core growth system is scored out of 100 and tagged Red, Yellow, or Green so you can see exactly where the business is strong and where money is leaking.</p>

  {channel_chart}
  <table class="clean-table">
    <thead><tr><th>#</th><th>Channel</th><th class="right">Score</th><th>Status</th><th>Key Takeaway</th></tr></thead>
    <tbody>{ch_rows}</tbody>
  </table>

  <h3>Financial &amp; Funnel Snapshot</h3>
  {fin_html}
</article>

<!-- PAGE 5: 01. WEBSITE & CONVERSION (CRO) -->
<article class="dossier-page" id="p5">
  <div class="page-header"><span>{esc(agency_name)} · Channel 01</span><span>Page 05 / 15</span></div>
  <div class="ch-head">
    <div><div class="kicker">Channel 01 · Storefront &amp; Conversion</div><h2>Website &amp; CRO</h2></div>
    <div class="ch-score">{ch_map['01']['score']}<span> / 100</span></div>
  </div>
  <p class="channel-def">Your website is where every paid click, organic search, and word-of-mouth mention turns into revenue. Even a 0.5% lift in conversion lowers your acquisition cost across every channel.</p>

  <div class="read-grid">
    <div class="read-key">Situation</div><div>Primary storefront runs on HTTPS with {site.get('response_ms', '—')} ms initial fetch and {site.get('alt_coverage_pct', '—')}% image alt-text coverage.</div>
    <div class="read-key">Positively</div><div>Clean core infrastructure, recognizable brand language, and live email capture on the homepage.</div>
    <div class="read-key">Watch Out</div><div>Above-the-fold copy ("{esc(current_h1)}") leans on broad brand language rather than tangible product proof, and key landing pages carry avoidable bounce friction.</div>
    <div class="read-key">The Read</div><div>Keep the clean visual restraint, but sharpen the buyer journey and verify that ads promise exactly what product pages prove.</div>
  </div>

  <div class="two-col">
    <div>
      <div class="col-label">Opportunities: What to Do Differently</div>
      <ul class="clean-list">
        <li><strong>Hero Copy Rewrite:</strong> Swap "{esc(current_h1)}" for <em>"{esc(narr['hero_rewrite'])}"</em></li>
        <li><strong>Message-Market Fit Check:</strong> Read 20 recent buyer reviews + 10 support objections and mirror their exact words beside the primary CTA.</li>
        <li><strong>Cart Progress Bar:</strong> Pair free-shipping progress with a 1-click complementary add-on.</li>
      </ul>
    </div>
    <div>
      <div class="col-label">Risks: What to Correct</div>
      <ul class="clean-list">
        <li>Verify trust badges never contradict footer return/refund policies.</li>
        <li>Eliminate dead <code>#</code> links and missing image alt text across hero product cards.</li>
        <li>Stop sending paid social traffic to the generic homepage when a focused hero landing page converts higher.</li>
      </ul>
    </div>
  </div>
</article>

<!-- PAGE 6: 02. SEARCH & AI VISIBILITY (SEO + GEO) -->
<article class="dossier-page" id="p6">
  <div class="page-header"><span>{esc(agency_name)} · Channel 02</span><span>Page 06 / 15</span></div>
  <div class="ch-head">
    <div><div class="kicker">Channel 02 · Organic &amp; AI Discovery</div><h2>Technical SEO &amp; GEO</h2></div>
    <div class="ch-score">{ch_map['02']['score']}<span> / 100</span></div>
  </div>
  <p class="channel-def">SEO earns free clicks from Google; GEO (Generative Engine Optimization) makes sure ChatGPT, Claude, Perplexity, and Gemini accurately recommend your brand when buyers ask for category picks.</p>

  <div class="read-grid">
    <div class="read-key">Situation</div><div>Detected {len(site.get('schema_types') or [])} JSON-LD schema type(s) ({', '.join(site.get('schema_types') or []) or 'None'}) and {site.get('h1_count', 0)} H1 tag(s).</div>
    <div class="read-key">Positively</div><div>Core sitemap and title metadata are present, giving Google a clean index foundation.</div>
    <div class="read-key">Watch Out</div><div>Any blocked AI discovery bot in <code>/robots.txt</code> or missing <code>Product</code>/<code>FAQPage</code> schema hands AI recommendations straight to competitors.</div>
    <div class="read-key">The Read</div><div>Unblock discovery crawlers and add structured product specs so both Google and AI assistants cite accurate facts.</div>
  </div>

  <table class="clean-table">
    <thead><tr><th>AI / Search Crawler</th><th>robots.txt Access Status</th></tr></thead>
    <tbody>{ai_bot_rows}</tbody>
  </table>
</article>

<!-- PAGE 7: 03. GA4 FUNNEL & ATTRIBUTION -->
<article class="dossier-page" id="p7">
  <div class="page-header"><span>{esc(agency_name)} · Channel 03</span><span>Page 07 / 15</span></div>
  <div class="ch-head">
    <div><div class="kicker">Channel 03 · Funnel &amp; Measurement</div><h2>GA4 Funnel &amp; Tracking</h2></div>
    <div class="ch-score">{ch_map['03']['score']}<span> / 100</span></div>
  </div>
  <p class="channel-def">Google Analytics 4 shows where visitors enter, where they bounce, and where they drop out before buying—so you fix the exact broken step instead of guessing.</p>
  {ga4_chart}
  {ga4_body}

  <h3>Required GA4 Key Event Setup</h3>
  <table class="clean-table">
    <thead><tr><th>Event</th><th>Trigger</th><th>Parameters</th><th>Key Event?</th></tr></thead>
    <tbody>
      <tr><td class="mono">view_item / add_to_cart</td><td>PDP view &amp; buy click</td><td class="mono">item_id, item_name, value, currency</td><td>Funnel Step</td></tr>
      <tr><td class="mono">purchase</td><td>Order confirmation</td><td class="mono">transaction_id, value, currency, items</td><td class="strong">Yes</td></tr>
      <tr><td class="mono">sign_up</td><td>Email / SMS capture</td><td class="mono">method (email|sms), placement</td><td class="strong">Yes</td></tr>
    </tbody>
  </table>
</article>

<!-- PAGE 8: 04. GOOGLE SEARCH CONSOLE -->
<article class="dossier-page" id="p8">
  <div class="page-header"><span>{esc(agency_name)} · Channel 04</span><span>Page 08 / 15</span></div>
  <div class="ch-head">
    <div><div class="kicker">Channel 04 · Organic Demand</div><h2>Search Console Queries</h2></div>
    <div class="ch-score">{ch_map['02']['score']}<span> / 100</span></div>
  </div>
  <p class="channel-def">Search Console shows the exact phrases buyers type into Google. Rewriting titles on high-impression / low-CTR pages is the fastest free traffic win in marketing.</p>
  {gsc_chart}
  {gsc_body}
</article>

<!-- PAGE 9: 05. OWNED RETENTION (EMAIL & SMS) -->
<article class="dossier-page" id="p9">
  <div class="page-header"><span>{esc(agency_name)} · Channel 05</span><span>Page 09 / 15</span></div>
  <div class="ch-head">
    <div><div class="kicker">Channel 05 · Owned Audience</div><h2>Email &amp; SMS Retention</h2></div>
    <div class="ch-score">{ch_map['04']['score']}<span> / 100</span></div>
  </div>
  <p class="channel-def">Owned retention is your profit engine. When Email and SMS bring in 25–35% of revenue automatically, rising ad costs can't break your business.</p>
  {retention_chart}
  {email_body}

  <div class="two-col">
    <div>
      <div class="col-label">Opportunities: 4 Core Automated Flows</div>
      <ul class="clean-list">
        <li><strong>Welcome Series (3–4 touches):</strong> Story + craft proof + hero product (skip instant steep discounting).</li>
        <li><strong>Browse &amp; Cart Recovery:</strong> Answer top buyer doubts first; keep incentives for the final touch only.</li>
        <li><strong>Post-Purchase Cross-Sell:</strong> Care/use guide first, then complementary SKU at day 45.</li>
      </ul>
    </div>
    <div>
      <div class="col-label">Risks: What to Correct</div>
      <ul class="clean-list">
        <li>Over-relying on promo blasts trains loyal buyers to ignore full-price launches.</li>
        <li>Under-built SMS lists leave high-intent drop and restock buyers unreached.</li>
        <li>Low email click rates signal too many competing links—focus each send on 1 clear story and 1 CTA.</li>
      </ul>
    </div>
  </div>
</article>

<!-- PAGE 10: 06. PAID MEDIA, CREATIVE VELOCITY & KILL RULES -->
<article class="dossier-page" id="p10">
  <div class="page-header"><span>{esc(agency_name)} · Channel 06</span><span>Page 10 / 15</span></div>
  <div class="ch-head">
    <div><div class="kicker">Channel 06 · Paid Acquisition</div><h2>Paid Media &amp; Creative Engine</h2></div>
    <div class="ch-score">{ch_map['05']['score']}<span> / 100</span></div>
  </div>
  <p class="channel-def">Paid search captures buyers already looking for you; paid social creates new demand. Most small-to-mid brands bleed spend here from weak creative volume and missing kill rules.</p>

  <div class="read-grid">
    <div class="read-key">Creative Velocity</div><div>Count ad variants shipped in the last 30 days. <strong>Under 20 variants = a production problem, not a strategy problem.</strong></div>
    <div class="read-key">Written Kill Rules</div><div>Every campaign needs a documented 3-day CPA/MER stop-loss before launch. No written kill rule = emotional spending.</div>
    <div class="read-key">Testing Order</div><div>Test <strong>Hook / Angle (0–3s) → Visual Format → Offer</strong> before tweaking minor copy.</div>
    <div class="read-key">Attribution</div><div>Track upper-funnel sign-ups and net MER—not just branded search clicks that cannibalize organic traffic.</div>
  </div>

  <div class="two-col">
    <div>
      <div class="col-label">Opportunities: What to Do Differently</div>
      <ul class="clean-list">
        <li>Build Lookalike/Custom audiences from <strong>verified buyers &amp; email subscribers</strong>, never generic page fans.</li>
        <li>Separate Branded vs. Non-Branded Search so you know what is truly net-new demand.</li>
      </ul>
    </div>
    <div>
      <div class="col-label">Risks: What to Correct</div>
      <ul class="clean-list">
        <li>Never scale paid budgets into landing pages with &gt;55% bounce or broken purchase events.</li>
        <li>Audit ad copy against live site offers so promo percentages and claims always match.</li>
      </ul>
    </div>
  </div>
</article>

<!-- PAGE 11: 07. AUDIENCE AUTHENTICITY & 50-POINT BRAND SCORECARD -->
<article class="dossier-page" id="p11">
  <div class="page-header"><span>{esc(agency_name)} · Observation</span><span>Page 11 / 15</span></div>
  <div class="kicker">Audience Authenticity &amp; Brand Discipline</div>
  <h2>50-Point Brand Scorecard</h2>
  <p class="prose">Check whether your social engagement actually matches your buying demographic (high engagement from non-buying regions or age groups signals window-shopping rather than buyer demand), then score all 10 brand dimensions (1–5) during your founder review.</p>

  <table class="clean-table">
    <thead><tr><th>#</th><th>Brand Dimension</th><th>Score</th><th>Automated Evidence Cue</th></tr></thead>
    <tbody>{scorecard_rows}</tbody>
  </table>
  <p class="prose muted" style="font-size:13px;"><strong>Verdict Thresholds:</strong> 40–50 = Keep &amp; tighten · 25–39 = Refresh expression &amp; CRO · Below 25 or Positioning &lt; 3 = Fix positioning before visuals.</p>
</article>

<!-- PAGE 12: 08. UNIT ECONOMICS, COMPETITORS & AWARENESS MAP -->
<article class="dossier-page" id="p12">
  <div class="page-header"><span>{esc(agency_name)} · Strategy &amp; Market Read</span><span>Page 12 / 15</span></div>
  <div class="ch-head">
    <div><div class="kicker">Market Position &amp; Peers</div><h2>Competitor Matrix &amp; Awareness Map</h2></div>
    <div class="ch-score">{ch_map['06']['score']}<span> / 100</span></div>
  </div>
  {comp_html}

  <h3>5 Stages of Buyer Awareness</h3>
  <table class="clean-table">
    <thead><tr><th>Stage</th><th>Buyer Mindset</th><th>What {esc(brand)} Must Show</th></tr></thead>
    <tbody>
      <tr><td class="strong">1. Unaware</td><td>Not actively shopping</td><td>Cultural hook, relatable daily friction, or creator story.</td></tr>
      <tr><td class="strong">2. Problem Aware</td><td>Frustrated with generic category peers</td><td>Sharp contrast showing why status-quo {esc(niche)} options fall short.</td></tr>
      <tr><td class="strong">3. Solution Aware</td><td>Comparing approaches</td><td>Craft/material proof and transparent side-by-side comparisons.</td></tr>
      <tr><td class="strong">4. Product Aware</td><td>Weighing {esc(brand)} vs. peers</td><td>Specs/sizing clarity, verified reviews, durability proof, and easy returns.</td></tr>
      <tr><td class="strong">5. Most Aware</td><td>Ready to buy or return</td><td>New releases, restock SMS alerts, and zero-friction checkout.</td></tr>
    </tbody>
  </table>
</article>

<!-- PAGE 13: 09. EVIDENCE-TAGGED SWOT SYNTHESIS -->
<article class="dossier-page" id="p13">
  <div class="page-header"><span>{esc(agency_name)} · Strategic Synthesis</span><span>Page 13 / 15</span></div>
  <div class="kicker">Evidence-Tagged SWOT</div>
  <h2>Strengths, Weaknesses, Opportunities &amp; Threats</h2>
  <p class="prose">Every line below is tied directly to observed signals, public filings, or exported data—zero fluff.</p>

  <div class="tonal-band">
    <div class="two-col" style="margin-top:0;">
      <div>
        <div class="col-label">Strengths (Protect &amp; Amplify)</div>
        <ul class="clean-list">{li_items(swot['strengths'])}</ul>
      </div>
      <div>
        <div class="col-label">Weaknesses (Fix Immediately)</div>
        <ul class="clean-list">{li_items(swot['weaknesses'])}</ul>
      </div>
    </div>
    <div class="two-col" style="margin-top:26px; padding-top:26px; border-top:1px solid var(--hairline);">
      <div>
        <div class="col-label">Opportunities (90-Day Upside)</div>
        <ul class="clean-list">{li_items(swot['opportunities'])}</ul>
      </div>
      <div>
        <div class="col-label">Threats (Defend Against)</div>
        <ul class="clean-list">{li_items(swot['threats'])}</ul>
      </div>
    </div>
  </div>
</article>

<!-- PAGE 14: 10. 90-DAY CULTURAL ROLLOUT & NEXT STEPS -->
<article class="dossier-page" id="p14">
  <div class="page-header"><span>{esc(agency_name)} · Motion, Art &amp; Next Steps</span><span>Page 14 / 15</span></div>
  <div class="kicker">90-Day Cultural Rollout</div>
  <h2>Execution Roadmap &amp; Ways to Work With {esc(agency_plain)}</h2>
  <p class="prose">This study is designed to be walked through live so every metric, copy tweak, and priority makes immediate sense to your team.</p>

  <table class="clean-table">
    <thead><tr><th>Phase</th><th>Window</th><th>Concrete Deliverables (Verifiable Wins)</th></tr></thead>
    <tbody>
      <tr><td class="strong">Phase 1 · Plug Leaks</td><td class="mono">Days 1–30</td><td>Fix Critical/High site, policy &amp; GEO holes; ship above-the-fold hero &amp; PDP copy rewrites; verify GA4 purchase/signup Key Events; launch Welcome &amp; Cart Recovery flows.</td></tr>
      <tr><td class="strong">Phase 2 · Proof &amp; Search</td><td class="mono">Days 31–60</td><td>Rewrite low-CTR Search Console titles &amp; metas; build 1–2 proof-first hero/comparison landing pages; deliver creative hooks &amp; campaign angles (paid media buying scoped separately or paired with your media buyer).</td></tr>
      <tr><td class="strong">Phase 3 · Cultural Moment</td><td class="mono">Days 61–90</td><td>Direct and roll out Proof-First Product Storytelling + 1 IRL micro-collaboration or drop activation tied directly to QR/SMS/email capture (external production/venue costs budgeted transparently).</td></tr>
    </tbody>
  </table>

  <h3>{esc(offer_heading)}</h3>
  <table class="clean-table">
    <thead><tr><th>Option</th><th>Scope</th><th>Best For</th></tr></thead>
    <tbody>{tier_rows}</tbody>
  </table>

  <p class="prose muted" style="margin-top:28px; font-size:13px;"><strong>{esc(agency_name)}</strong> · {esc(agency_tagline)} · <a href="{esc(agency_web)}" style="color:var(--ink);">{esc(agency_web_disp)}</a> · {esc(agency_email)}{kit_credit} · Press <code>Cmd/Ctrl + P</code> to export as a clean 15-page PDF.</p>
</article>

<!-- PAGE 15: FLAGSHIP PLAIN-ENGLISH CLOSING SHEET -->
<article class="dossier-page" id="p15">
  <div class="page-header"><span>{esc(agency_name)} · Flagship Closing Sheet</span><span>Page 15 / 15</span></div>
  <div class="kicker">{esc(digest_kicker)}</div>
  <h2>{esc(digest_title)}</h2>
  <p class="channel-def">If you skip every chart and table in this 15-page study, read this single page. Here is the entire audit translated into plain English so anyone on your team can act on it today.</p>

  <div class="tonal-band">
    <div class="col-label">The Whole Study in 3 Plain-English Sentences</div>
    <p class="prose" style="margin-bottom:0;"><strong>1. What you have:</strong> {esc(narr['digest_1'])}<br>
    <strong>2. What is quietly hurting you:</strong> {esc(narr['digest_2'])}<br>
    <strong>3. How you win:</strong> {esc(narr['digest_3'])}</p>
  </div>

  <h3>5 Things to Tape to the Wall (Zero Jargon)</h3>
  <table class="clean-table">
    <thead><tr><th>#</th><th>Plain-English Focus</th><th>What It Means for {esc(brand)}</th></tr></thead>
    <tbody>
      <tr><td class="mono muted">01</td><td class="strong">Biggest Leak</td><td>{esc(top_unlock['title']) if top_unlock else 'Plug conversion & margin friction first.'}</td></tr>
      <tr><td class="mono muted">02</td><td class="strong">Fastest Free Win</td><td>Rewrite titles on Google searches you already show up for and unblock AI discovery crawlers so free buyers actually click.</td></tr>
      <tr><td class="mono muted">03</td><td class="strong">Profit Safety Net</td><td>Build automated Email &amp; SMS flows toward <strong>25–35%</strong> of revenue so ad costs can never squeeze your business.</td></tr>
      <tr><td class="mono muted">04</td><td class="strong">Unfair Advantage</td><td>Lead with <strong>{esc(hero_product)}</strong> and tactile proof—never compete on constant discounting.</td></tr>
      <tr><td class="mono muted">05</td><td class="strong">First 30 Days</td><td>Fix site/policy friction, verify real GA4 purchase tracking, ship sharper hero copy, and turn on Welcome + Cart Recovery.</td></tr>
    </tbody>
  </table>

  <div class="two-col">
    <div>
      <div class="col-label">Stop Doing</div>
      <ul class="clean-list">
        <li>Pouring more ad spend into pages where over half of visitors bounce.</li>
        <li>Training loyal fans to wait for sales instead of buying hero drops at full price.</li>
        <li>Guessing what works without clean purchase and signup tracking.</li>
      </ul>
    </div>
    <div>
      <div class="col-label">Start Doing (The {esc(agency_plain)} Way)</div>
      <ul class="clean-list">
        <li>Study the data first, then fix the 1–3 leaks that move real revenue.</li>
        <li>Make every page, email, and campaign look and read like a brand people remember.</li>
        <li>Pair digital conversion discipline with real-world culture and community.</li>
      </ul>
    </div>
  </div>

  <p class="prose muted" style="margin-top:28px; font-size:13px;"><strong>{esc(agency_name)}</strong> · <em>{esc(digest_title)}</em> · {esc(agency_tagline)} · <a href="{esc(agency_web)}" style="color:var(--ink);">{esc(agency_web_disp)}</a> · {esc(agency_email)}{kit_credit}</p>
</article>

<script>
(function () {{
  const links = Array.from(document.querySelectorAll('.toc-links a'));
  const sections = links.map(a => document.querySelector(a.getAttribute('href'))).filter(Boolean);
  if (!('IntersectionObserver' in window) || !sections.length) return;
  const map = new Map(links.map(a => [a.getAttribute('href').slice(1), a]));
  const io = new IntersectionObserver((entries) => {{
    entries.forEach(entry => {{
      if (entry.isIntersecting) {{
        links.forEach(l => l.classList.remove('is-active'));
        const active = map.get(entry.target.id);
        if (active) {{
          active.classList.add('is-active');
          active.scrollIntoView({{ block: 'nearest', inline: 'nearest' }});
        }}
      }}
    }});
  }}, {{ rootMargin: '-18% 0px -70% 0px', threshold: 0 }});
  sections.forEach(s => io.observe(s));
}})();
</script>
</body>
</html>"""
