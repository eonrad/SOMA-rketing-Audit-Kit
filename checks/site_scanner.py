"""
site_scanner.py — Live website checker for SEO, AI Discoverability (GEO),
CRO friction, trust signals, and policy contradictions.

Beginner tip:
- Everything here uses Python's built-in libraries (no `pip install` needed).
- Every finding is tagged with how we know it:
    Observed   = seen directly in the page's HTML or HTTP headers
    Inferred   = logical conclusion from observed signals
    Unverified = could not check automatically (needs live crawl or client access)
"""

from __future__ import annotations

import dataclasses
from html.parser import HTMLParser
import json
import re
import ssl
import time
from typing import Dict, List, Optional, Tuple
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_UA = "Mozilla/5.0 (compatible; SomaAuditKit/2.0; +https://www.soma.bz)"

# AI search & answer-engine crawlers checked inside /robots.txt
AI_BOTS = [
    "GPTBot",
    "ChatGPT-User",
    "ClaudeBot",
    "PerplexityBot",
    "Google-Extended",
    "Bingbot",
]

TRUST_KEYWORDS = (
    "review", "reviews", "testimonial", "press", "featured in", "as seen in",
    "rated", "stars", "verified buyer", "case study", "trusted by", "award",
)

OBJECTION_TERMS = {
    "faq": ("faq", "frequently asked", "help center"),
    "shipping": ("shipping", "delivery", "dispatch", "turnaround"),
    "returns": ("return", "returns", "refund", "exchange", "warranty"),
    "sizing_or_specs": ("size guide", "sizing", "measurements", "materials", "fabric", "specs"),
}

CTA_KEYWORDS = (
    "shop", "buy", "add to cart", "book", "schedule", "get started",
    "contact", "inquire", "join", "subscribe", "sign up", "waitlist", "order",
)

STACK_SIGNATURES = {
    "GA4 / gtag.js": ("googletagmanager.com/gtag/js", "gtag("),
    "Google Tag Manager": ("googletagmanager.com/gtm.js", "GTM-"),
    "Meta Pixel": ("connect.facebook.net", "fbq("),
    "TikTok Pixel": ("analytics.tiktok.com", "ttq."),
    "Klaviyo": ("static.klaviyo.com", "klaviyo"),
    "Shopify": ("cdn.shopify.com", "Shopify.theme"),
    "Webflow": ("assets.website-files.com", "webflow"),
}


@dataclasses.dataclass
class Finding:
    """One concrete error, leak, or strategic hole found during an audit."""
    severity: str   # Critical | High | Medium | Opportunity
    category: str   # SEO, GEO / AI Search, CRO, GA4, GSC, Email/SMS, Commerce
    title: str
    detail: str
    evidence: str   # Observed | Inferred | Unverified | Proposed
    fix: str


class SimplePageParser(HTMLParser):
    """Reads raw HTML and pulls out titles, headings, links, forms, images, and JSON-LD."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.in_ld_json = False
        self.in_script = False
        self.in_style = False
        self.current_heading: Optional[str] = None
        self.current_href: Optional[str] = None
        self.current_anchor_text: List[str] = []
        self.current_button: Optional[List[str]] = None
        self._ld_buf: List[str] = []

        self.lang = ""
        self.title_parts: List[str] = []
        self.metas: List[Dict[str, str]] = []
        self.links_rel: List[Dict[str, str]] = []
        self.headings: Dict[str, List[str]] = {"h1": [], "h2": [], "h3": []}
        self.images: List[Dict[str, str]] = []
        self.anchors: List[Dict[str, str]] = []
        self.buttons: List[str] = []
        self.inputs: List[Dict[str, str]] = []
        self.json_ld_blocks: List[str] = []
        self.text_chunks: List[str] = []

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        t = tag.lower()
        ad = {k.lower(): (v or "") for k, v in attrs}
        if t == "html" and ad.get("lang"):
            self.lang = ad["lang"]
        elif t == "title":
            self.in_title = True
        elif t == "meta":
            self.metas.append(ad)
        elif t == "link":
            self.links_rel.append(ad)
        elif t in ("h1", "h2", "h3"):
            self.current_heading = t
            self.headings[t].append("")
        elif t == "img":
            self.images.append({"src": ad.get("src", ""), "alt": ad.get("alt", "__MISSING__")})
        elif t == "a":
            self.current_href = ad.get("href", "")
            self.current_anchor_text = []
        elif t == "button":
            self.current_button = []
        elif t == "input":
            self.inputs.append({
                "type": ad.get("type", "text").lower(),
                "name": ad.get("name", "").lower(),
                "placeholder": ad.get("placeholder", "").lower(),
            })
        elif t == "script":
            if "ld+json" in ad.get("type", "").lower():
                self.in_ld_json = True
                self._ld_buf = []
            else:
                self.in_script = True
        elif t == "style":
            self.in_style = True

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "title":
            self.in_title = False
        elif t in ("h1", "h2", "h3") and self.current_heading == t:
            self.current_heading = None
        elif t == "a" and self.current_href is not None:
            self.anchors.append({
                "href": self.current_href.strip(),
                "text": " ".join("".join(self.current_anchor_text).split()),
            })
            self.current_href = None
            self.current_anchor_text = []
        elif t == "button" and self.current_button is not None:
            label = " ".join("".join(self.current_button).split())
            if label:
                self.buttons.append(label)
            self.current_button = None
        elif t == "script":
            if self.in_ld_json:
                self.json_ld_blocks.append("".join(self._ld_buf).strip())
                self._ld_buf = []
                self.in_ld_json = False
            self.in_script = False
        elif t == "style":
            self.in_style = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        if self.in_ld_json:
            self._ld_buf.append(data)
            return
        if self.in_script or self.in_style:
            return
        if self.current_heading:
            self.headings[self.current_heading][-1] += data
        if self.current_href is not None:
            self.current_anchor_text.append(data)
        if self.current_button is not None:
            self.current_button.append(data)
        s = data.strip()
        if s:
            self.text_chunks.append(s)


def normalize_url(raw: str) -> str:
    url = raw.strip()
    return url if url.startswith(("http://", "https://")) else f"https://{url}"


def fetch_url(url: str, timeout: int = 12) -> Dict[str, object]:
    """Downloads a webpage safely with a timeout and size cap."""
    start = time.monotonic()
    req = urllib.request.Request(url, headers={"User-Agent": DEFAULT_UA, "Accept": "text/html,*/*"})
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            raw = resp.read(2_500_000)
            charset = resp.headers.get_content_charset() or "utf-8"
            return {
                "ok": True,
                "final_url": resp.geturl(),
                "status": resp.status,
                "elapsed_ms": round((time.monotonic() - start) * 1000),
                "body": raw.decode(charset, errors="replace"),
                "error": None,
            }
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read(400_000).decode("utf-8", errors="replace")
        except Exception:
            pass
        return {
            "ok": False,
            "final_url": getattr(e, "url", url),
            "status": e.code,
            "elapsed_ms": round((time.monotonic() - start) * 1000),
            "body": body,
            "error": f"HTTP {e.code}: {e.reason}",
        }
    except Exception as e:
        return {
            "ok": False,
            "final_url": url,
            "status": None,
            "elapsed_ms": round((time.monotonic() - start) * 1000),
            "body": "",
            "error": str(e),
        }


def parse_robots_txt(robots_body: str) -> Dict[str, str]:
    """Checks whether AI search bots are allowed or blocked in /robots.txt."""
    groups: Dict[str, List[Tuple[str, str]]] = {}
    current_agents: List[str] = []
    for line in robots_body.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, val = [p.strip() for p in line.split(":", 1)]
        kl = key.lower()
        if kl == "user-agent":
            if current_agents and groups.get(current_agents[-1]):
                current_agents = [val.lower()]
            else:
                current_agents.append(val.lower())
            groups.setdefault(val.lower(), [])
        elif kl in ("allow", "disallow") and current_agents:
            for agent in current_agents:
                groups.setdefault(agent, []).append((kl, val))

    result: Dict[str, str] = {}
    for bot in AI_BOTS:
        rules = groups.get(bot.lower()) or groups.get("*") or []
        status = "Allowed (default)"
        for rule_type, path in rules:
            if path == "/" and rule_type == "disallow":
                status = "Blocked"
                break
            if path == "/" and rule_type == "allow":
                status = "Allowed (explicit)"
                break
            if path == "" and rule_type == "disallow":
                status = "Allowed (empty disallow)"
        result[bot] = status
    return result


def extract_schema_types(json_ld_blocks: List[str]) -> List[str]:
    """Pulls @type names (like Organization, Product, FAQPage) from JSON-LD scripts."""
    found: List[str] = []

    def walk(node: object) -> None:
        if isinstance(node, dict):
            t = node.get("@type")
            if isinstance(t, str) and t not in found:
                found.append(t)
            elif isinstance(t, list):
                for item in t:
                    if isinstance(item, str) and item not in found:
                        found.append(item)
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    for block in json_ld_blocks:
        try:
            walk(json.loads(block))
        except Exception:
            continue
    return found


def _get_meta(metas: List[Dict[str, str]], attr: str, key: str) -> str:
    kl = key.lower()
    for m in metas:
        if m.get(attr, "").lower() == kl:
            return m.get("content", "").strip()
    return ""


def scan_html(
    page_url: str,
    html_body: str,
    final_url: str,
    status: Optional[int],
    elapsed_ms: int,
    robots_body: Optional[str] = None,
    sitemap_status: Optional[int] = None,
) -> Dict[str, object]:
    """Analyzes a webpage's HTML and returns metrics + evidence-tagged findings."""
    p = SimplePageParser()
    p.feed(html_body)

    title = " ".join("".join(p.title_parts).split())
    meta_desc = _get_meta(p.metas, "name", "description")
    viewport = _get_meta(p.metas, "name", "viewport")
    og_title = _get_meta(p.metas, "property", "og:title")
    og_image = _get_meta(p.metas, "property", "og:image")
    h1s = [" ".join(x.split()) for x in p.headings["h1"] if x.strip()]

    total_imgs = len(p.images)
    missing_alt = sum(1 for i in p.images if i["alt"] == "__MISSING__" or not i["alt"].strip())
    alt_pct = round(((total_imgs - missing_alt) / total_imgs) * 100) if total_imgs else 100

    all_text = " ".join(p.text_chunks)
    text_low = all_text.lower()
    anchor_blob = " ".join(f"{a['text']} {a['href']}".lower() for a in p.anchors)
    button_blob = " ".join(b.lower() for b in p.buttons)
    html_low = html_body.lower()

    schema_types = extract_schema_types(p.json_ld_blocks)
    dead_links = sum(1 for a in p.anchors if a["href"] in ("", "#", "javascript:void(0)", "javascript:;"))
    has_email = any(
        i["type"] == "email" or "email" in i["name"] or "email" in i["placeholder"]
        for i in p.inputs
    )
    cta_hits = sorted({k for k in CTA_KEYWORDS if k in button_blob or k in anchor_blob})
    trust_hits = sorted({k for k in TRUST_KEYWORDS if k in text_low})
    objection_hits = {
        k: any(term in anchor_blob or term in text_low for term in terms)
        for k, terms in OBJECTION_TERMS.items()
    }
    stack = [name for name, sigs in STACK_SIGNATURES.items() if any(s.lower() in html_low for s in sigs)]
    ai_bots = parse_robots_txt(robots_body) if robots_body is not None else {b: "Unverified" for b in AI_BOTS}
    blocked_bots = [b for b, st in ai_bots.items() if st == "Blocked"]

    findings: List[Finding] = []

    # 1. Security & Availability
    if not final_url.startswith("https://"):
        findings.append(Finding(
            "Critical", "Security", "Site is not using HTTPS",
            f"Loaded over insecure URL: {final_url}.",
            "Observed", "Turn on HTTPS with a permanent 301 redirect before sending paid traffic.",
        ))

    # 2. Policy Contradiction (e.g., Shop Promise "Free returns" vs. "All sales final")
    if ("free returns" in text_low or "easy returns" in text_low) and (
        "all sales final" in text_low or "no refunds" in text_low
    ):
        findings.append(Finding(
            "Critical", "CRO / Trust", "Contradictory returns policy on page",
            "Page shows both 'free/easy returns' and 'all sales final / no refunds'.",
            "Observed", "Align badges and footer policy copy immediately to prevent checkout distrust and chargebacks.",
        ))

    # 3. SEO & Hierarchy
    if not title:
        findings.append(Finding(
            "Critical", "SEO", "Missing <title> tag",
            "Search engines and AI assistants have no primary page title to cite.",
            "Observed", "Add a 40–60 character title naming the brand, category, and core benefit.",
        ))
    elif len(title) < 25 or len(title) > 65:
        findings.append(Finding(
            "Medium", "SEO", f"Page title length is {len(title)} characters",
            f"Current title: \"{title}\". Sweet spot is 30–60 characters.",
            "Observed", "Tighten title copy so key search terms do not get cut off in Google.",
        ))

    if not meta_desc:
        findings.append(Finding(
            "High", "SEO", "Missing meta description",
            "Google will pull random page text instead of your chosen pitch.",
            "Observed", "Write a clear 120–155 character summary with one reason to click.",
        ))

    if len(h1s) == 0:
        findings.append(Finding(
            "High", "SEO / Hierarchy", "No H1 main headline found",
            "Visitors and crawlers lack a clear single headline above the fold.",
            "Observed", "Add one clear H1 stating what you sell, who it's for, and why it's different.",
        ))
    elif len(h1s) > 1:
        findings.append(Finding(
            "Medium", "SEO / Hierarchy", f"Multiple H1 tags ({len(h1s)}) on one page",
            f"Detected H1s: {', '.join(h1s[:3])}",
            "Observed", "Keep a single H1 for the hero headline and change secondary headings to H2.",
        ))

    # 4. AI Discoverability (GEO)
    if not schema_types:
        findings.append(Finding(
            "High", "GEO / AI Search", "No JSON-LD structured data found",
            "AI assistants cannot cleanly read your product specs, prices, or brand identity.",
            "Observed", "Add Organization and Product (or FAQPage) JSON-LD schema to your template.",
        ))

    if blocked_bots:
        findings.append(Finding(
            "High", "GEO / AI Search", f"robots.txt blocks AI crawlers ({', '.join(blocked_bots)})",
            "Blocking AI discovery bots can keep your brand out of ChatGPT, Claude, and Perplexity answers.",
            "Observed", "Permit discovery bots in /robots.txt unless opting out of AI search is intentional.",
        ))

    if sitemap_status is None or sitemap_status >= 400:
        findings.append(Finding(
            "Medium", "SEO", "No accessible /sitemap.xml detected",
            f"Sitemap HTTP status: {sitemap_status if sitemap_status else 'unverified'}.",
            "Observed", "Publish /sitemap.xml and submit it in Google Search Console.",
        ))

    # 5. CRO, Trust, Accessibility & Analytics
    if not viewport:
        findings.append(Finding(
            "High", "Mobile / CRO", "Missing mobile viewport tag",
            "Mobile shoppers coming from social links may see broken or zoomed-out layouts.",
            "Observed", 'Add `<meta name="viewport" content="width=device-width, initial-scale=1">`.',
        ))

    if total_imgs > 0 and missing_alt > 0:
        findings.append(Finding(
            "High" if (missing_alt / total_imgs) > 0.4 else "Medium",
            "Accessibility & SEO", f"{missing_alt} of {total_imgs} images missing alt text",
            f"Alt-text coverage is {alt_pct}%.",
            "Observed", "Describe product type, material, and colorway in every product image alt tag.",
        ))

    if not (og_title and og_image):
        findings.append(Finding(
            "Medium", "Social Sharing", "Incomplete Open Graph link preview tags",
            "Links shared in DMs, iMessage, or Slack may look blank.",
            "Observed", "Add `og:title`, `og:description`, and a 1200x630 `og:image`.",
        ))

    if dead_links >= 2:
        findings.append(Finding(
            "Medium", "CRO / Friction", f"{dead_links} placeholder or empty links (`#`)",
            "Dead links cause hesitation and broken taps on mobile.",
            "Observed", "Wire every navigation link and button to a real page or remove it.",
        ))

    if not has_email:
        findings.append(Finding(
            "High", "Retention", "No email or SMS signup detected on homepage",
            "First-time visitors who don't buy today leave with no way to bring them back.",
            "Observed", "Add a simple email/SMS capture tied to drops, restocks, or first-order perks.",
        ))

    if not trust_hits:
        findings.append(Finding(
            "High", "CRO / Proof", "Few visible social-proof cues",
            "No reviews, testimonials, press mentions, or ratings detected in homepage text.",
            "Inferred", "Bring verified reviews, press quotes, or material/craft proof closer to the top.",
        ))

    missing_obj = [k for k, ok in objection_hits.items() if not ok]
    if missing_obj:
        findings.append(Finding(
            "Medium", "CRO / Objections", f"Missing buyer reassurance cues: {', '.join(missing_obj)}",
            "Unanswered questions on sizing, shipping, or returns stall checkout.",
            "Inferred", "Link clear shipping, returns, FAQ, and sizing/spec details near every buy button.",
        ))

    if not any("GA4" in s or "Google Tag Manager" in s for s in stack):
        findings.append(Finding(
            "High", "Analytics", "No GA4 or GTM script detected in initial HTML",
            "Without clean event tracking, paid spend and landing-page fixes are guesswork.",
            "Unverified", "Check live tags with Google Tag Assistant and confirm purchase/lead Key Events.",
        ))

    if elapsed_ms > 2000:
        findings.append(Finding(
            "High", "Performance", f"Slow initial server response ({elapsed_ms} ms)",
            "Slow mobile loads quietly burn paid social and organic clicks.",
            "Observed", "Enable edge caching/CDN, compress hero media, and trim third-party scripts.",
        ))

    if not cta_hits:
        findings.append(Finding(
            "High", "CRO / Hierarchy", "No unmistakable primary call-to-action detected",
            "Shoppers should know the next click within 3 seconds.",
            "Inferred", "Place one clear, high-contrast action button above the fold.",
        ))

    return {
        "metrics": {
            "http_status": status,
            "response_ms": elapsed_ms,
            "word_count": len(re.findall(r"\b\w+\b", all_text)),
            "title": title,
            "title_len": len(title),
            "h1_count": len(h1s),
            "h1s": h1s[:3],
            "alt_coverage_pct": alt_pct,
            "missing_alt_images": missing_alt,
            "total_images": total_imgs,
            "schema_types": schema_types,
            "has_email_capture": has_email,
            "cta_hits": cta_hits,
            "trust_hits": trust_hits,
            "detected_stack": stack,
            "ai_bots": ai_bots,
            "sitemap_status": sitemap_status,
            "final_url": final_url,
        },
        "findings": findings,
    }


def scan_live_site(url: str, timeout: int = 12) -> Dict[str, object]:
    """Fetches a live URL, /robots.txt, and /sitemap.xml, then runs scan_html."""
    norm = normalize_url(url)
    home = fetch_url(norm, timeout=timeout)
    parsed = urllib.parse.urlparse(str(home["final_url"] or norm))
    origin = f"{parsed.scheme}://{parsed.netloc}"

    robots = fetch_url(f"{origin}/robots.txt", timeout=8)
    sitemap = fetch_url(f"{origin}/sitemap.xml", timeout=8)

    if not home["ok"] and not home["body"]:
        return {
            "metrics": {
                "http_status": home["status"],
                "response_ms": home["elapsed_ms"],
                "final_url": home["final_url"],
                "ai_bots": {b: "Unverified" for b in AI_BOTS},
                "schema_types": [],
                "detected_stack": [],
                "alt_coverage_pct": None,
            },
            "findings": [Finding(
                "Critical", "Availability", "Live site could not be fetched",
                str(home["error"]),
                "Observed", "Verify the URL or run from a machine without firewall/bot blocking.",
            )],
        }

    return scan_html(
        page_url=norm,
        html_body=str(home["body"]),
        final_url=str(home["final_url"]),
        status=home["status"] if isinstance(home["status"], int) else None,
        elapsed_ms=int(home["elapsed_ms"]),
        robots_body=str(robots["body"]) if robots["ok"] else None,
        sitemap_status=sitemap["status"] if isinstance(sitemap["status"], int) else None,
    )
