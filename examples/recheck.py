"""Offline regression and repair trial. No input URLs, site files or network."""
import json
import sys
from web_growth_guard.core import validate_manifest, audit_snapshot, compare
from web_growth_guard.discovery import MemorySnapshot
from web_growth_guard.summary import render_summary

origin = "https://example.invalid"
urls = {lang: f"{origin}/{lang}/" for lang in ("en", "vi")}
policy = validate_manifest({
    "origin": origin, "sitemap": "sitemap.xml",
    "pages": [dict(url=url, file=f"{lang}.html", language=lang, canonical=url,
                   alternates=urls.copy(), indexable=True) for lang, url in urls.items()]
})


def snapshot(variant):
    snap = MemorySnapshot()
    entries = "".join(f"<url><loc>{url}</loc></url>" for url in urls.values())
    snap.cache["sitemap.xml"] = (
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{entries}</urlset>'
    ).encode()
    for lang, url in urls.items():
        links = [f'<link rel="canonical" href="{url}">']
        for tag, target in urls.items():
            if variant == "missing-return" and lang == "vi" and tag == "en":
                continue
            links.append(f'<link rel="alternate" hreflang="{tag}" href="{target}">')
        if lang == "vi" and variant in ("duplicate", "conflict"):
            target = url if variant == "duplicate" else urls["en"]
            links.append(f'<link rel="canonical" href="{target}">')
        if variant == "noindex" and lang == "vi":
            links.append('<meta name="robots" content="noindex">')
        title = f'Example {lang} {2 if variant == "repaired" else 1}'
        html = f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
        <title>{title}</title><meta name="description" content="An offline example">
        <meta property="og:title" content="{title}"><meta property="og:description" content="Demo">
        <meta property="og:image" content="{origin}/banner.png">
        {''.join(links)}</head><body>{title}</body></html>"""
        snap.cache[f"{lang}.html"] = html.encode()
    return audit_snapshot(snap, policy)


def run():
    baseline = snapshot("clean")
    if baseline["findings"] or baseline["pages_verified"] != 2:
        raise RuntimeError("Expected two clean pages")
    results = []
    for variant, expected in (("clean", None), ("duplicate", "CANONICAL_MISMATCH"),
                              ("conflict", "CANONICAL_MISMATCH"),
                              ("missing-return", "HREFLANG_RECIPROCITY"),
                              ("noindex", "NOINDEX"), ("repaired", None)):
        audit = snapshot(variant)
        outcome = compare(baseline, audit)
        report = render_summary("gate", audit, outcome)
        codes = sorted({row["code"] for row in outcome["added"]})
        decision = "BLOCK" if expected else "CLEAR"
        if audit["pages_verified"] != 2 or outcome["decision"] != decision:
            raise RuntimeError((variant, outcome["decision"], codes))
        if (expected and (expected not in codes or expected not in report)) or (not expected and codes):
            raise RuntimeError((variant, expected, codes))
        results.append(dict(case=variant, decision=decision, codes=codes))
    print(json.dumps({"python":sys.version.split()[0], "platform":sys.platform,"cases": results},indent=2))


if __name__ == "__main__":
    run()
