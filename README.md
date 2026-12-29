# SOMA-rketing Audit Kit (v2.1)

A **zero-dependency**, beginner-friendly Python 3 toolkit for finding niche website errors, funnel leaks, AI-search (GEO) blind spots, unit-economics pressure, and SWOT opportunities — outputting a **15-page Soma Monograph Edition editorial dossier** with 4 inline SVG charts, a Grading/Severity/Evidence Key, a sticky chapter navigation bar, and a plain-English closing sheet (**The Soma Digest**).

No `pip install`. No API keys. Clone, run, or fork and rebrand in 10 seconds.

---

## Try It Right Now (1 Command)

Run the bundled **Allbirds** example (combining **verified public SEC 10-K/S-1/8-K figures** with illustrative GA4, Search Console, and Email/SMS CSV templates):

```bash
python3 audit.py --demo
```

Open `audit-output/allbirds-audit.html` in your browser — use the sticky chapter bar to jump between all 15 pages, or click **Print / PDF** (`Cmd/Ctrl + P`) for a clean print-ready PDF.

---

## Beginner Guided Mode

Don't want to remember command-line flags? Just run:

```bash
python3 audit.py
```

It asks for the website URL, brand name, niche, and optional CSV/config paths step by step. New to marketing acronyms? Read [`GLOSSARY.md`](GLOSSARY.md).

---

## Run on Any Real Business + Client Exports

```bash
python3 audit.py https://yourbrand.com \
  --brand "Your Brand" \
  --niche "Atlanta streetwear" \
  --ga4 exports/ga4_landing_pages.csv \
  --gsc exports/gsc_queries.csv \
  --email exports/email_sms.csv \
  --commerce exports/commerce.json
```

---

## Fork & White-Label for Your Own Agency (`agency.json`)

Want to run audits under your own studio name, website, email, and pricing tiers? Edit [`agency.json`](agency.json) (or pass a custom file via `--agency path/to/your-agency.json`):

```bash
python3 audit.py --demo --agency path/to/my-studio.json
```

This automatically updates the Cover (Page 1), all running page headers, your Execution & Pricing Tiers (Page 14), your plain-English Digest footer (Page 15), and the Markdown export — without touching Python code.

---

### What It Automatically Checks & Builds
1. **Live Site & GEO (`checks/site_scanner.py`):** HTTPS, contradictory returns policies (e.g., *"Free returns"* badge vs. *"All sales final"* footer), title/meta/H1 hierarchy, JSON-LD schema, `robots.txt` AI crawler access (`GPTBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`), image alt coverage, email capture, and GA4/GTM tags.
2. **GA4 Funnel Leaks (`checks/data_analyzer.py`):** Flags high-traffic landing pages with high bounce rates (`>= 55%`) and weak conversion (`< 1.5%`) + renders an inline SVG leak chart.
3. **Google Search Console Wins:** Flags high-impression/low-CTR queries (title/meta rewrites) and positions 5–20 ("striking distance" page-1 wins) + renders an inline SVG demand/CTR chart.
4. **Email & SMS Retention:** Flags under-monetized lists and owned-channel revenue share below 20% + renders a 25–35% DTC benchmark gauge.
5. **Commerce & Unit Economics:** Flags gross margin compression, unsustainable marketing % of sales, and shipping-threshold vs. AOV gaps.
6. **15-Page Monograph Dossier (`checks/report_builder.py`):** Renders an Anti-AI-Slop borderless editorial HTML report (with sticky nav, Grading/Severity/Evidence Key on Page 3, 4 inline SVG charts, Evidence-Tagged SWOT, and **The Soma Digest** on Page 15), Markdown brief, and structured JSON.

---

## Folder Map

```text
SOMA-rketing-Audit-Kit/
├── audit.py                    # Main CLI (--demo, guided mode, full flags, --agency)
├── agency.json                 # Fork-friendly studio branding & pricing config
├── checks/
│   ├── site_scanner.py         # Live HTML, SEO, GEO, CRO & policy-conflict checks
│   ├── data_analyzer.py        # GA4, GSC, Email/SMS CSV + Commerce JSON + ICP score
│   └── report_builder.py       # 15-page Monograph HTML (sticky nav + 4 SVGs) + Markdown
├── examples/allbirds/          # Real SEC 10-K/S-1/8-K data + sample CSV templates
├── prompts/                    # Drop-in AI-agent synthesis prompts (SWOT, teardown, pitch)
├── tests/test_audit.py         # Automated unit tests
├── GLOSSARY.md                 # Plain-English guide for beginners
└── CONTRIBUTING.md             # How teammates can add niche checks
```

---

## Run Tests

```bash
python3 -m unittest discover -s tests -v
```

---

## License

MIT — © [Soma](https://www.soma.bz) (`hello@soma.bz`)
