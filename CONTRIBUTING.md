# Contributing to Soma Audit Kit

Contributions from strategists, marketers, designers, and developers are welcome!

## Principles

1. **Zero required dependencies:** Keep `audit.py` on the Python 3 standard library so anyone can clone and run instantly.
2. **Evidence first:** Every new check must explicitly tag its finding as `Observed`, `Inferred`, or `Unverified`. Never fabricate traffic, conversion rates, or subjective scores.
3. **Actionable fixes:** Every finding needs a concrete, plain-English `fix` string—not vague advice.

## Adding a New Check

1. Open `audit.py` and locate `analyze_html(...)`.
2. Add your signal extraction using the parsed `PageInspector` attributes (`anchors`, `metas`, `headings`, `images`, `inputs`, `json_ld_blocks`, etc.).
3. Append a `Finding(severity, category, title, detail, evidence, fix)`.
4. Add a unit test in `tests/test_audit.py` covering both the passing and failing cases.
5. Run `python3 -m unittest discover -s tests -v` and open a pull request.
