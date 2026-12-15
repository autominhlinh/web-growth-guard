# When two pages are part of a larger language cluster

I maintain Web Growth Guard and help operate the directory in this pilot. This is a first-party field test. The examples below use fictional URLs.

## What we observed

We read robots.txt and the same two public category pages twice, about five minutes apart. All six requests returned HTTP 200. Both pages declared 16 language versions plus x-default. Each retained its self-canonical, its return link to the other language and its local topic link. The HTML hashes changed. Only one inline script line per page differed.

## Why one check blocked

We mistakenly described two sampled languages as the complete cluster. The strict growth check returned `BLOCK` on both observations with `CLUSTER_MEMBERSHIP_DRIFT`. The pages advertised 14 more languages than our policy allowed. We found no new regression between observations.

We kept the strict result and ran a separate check on the same HTML. We required the 17 alternate declarations recorded on each page in the first observation, without asserting that the sample covered the full cluster. The comparison returned `CLEAR`. This checks that required links remain present. A new extra language can go undetected. Use a complete cluster policy when the entire locale set is in scope.

The live collector and original offline runner used the pinned 0.6.0rc1 snapshot. We reproduced the strict result and tested the scoped policy offline with 0.6.0rc2. We did not fetch the other 14 destinations or a sitemap, submit forms or measure user behavior, indexing, ranking or traffic. `CLEAR` can include unchanged warnings.

## Reproduce the distinction offline

The following miniature example advertises three languages and saves two pages. It also tests three isolated edits on temporary files. Each edit should block. Restoring the original should clear the comparison. These edits were simulations and never reached the website.

On Linux with Python 3.11 or newer, run in a fresh directory. Installation uses PyPI. The example makes no network requests.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --pre web-growth-guard==0.6.0rc2
.venv/bin/python - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory

from web_growth_guard import marketing as wgg

origin = "https://example.invalid"
pair = {lang: f"{origin}/{lang}/" for lang in ("en", "vi")}
advertised = {**pair, "fr": origin + "/fr/"}


def policy(complete):
    required = pair if complete else advertised
    pages = [
        dict(url=url, language=lang, file=lang + ".html", canonical=url,
             indexable=True, alternates=required)
        for lang, url in pair.items()
    ]
    site = dict(origin=origin, pages=pages, sitemap=None)
    landings = [dict(url=u, cta_targets=[u + "topic/"], require_social=False)
                for u in pair.values()]
    cluster = dict(id="sample", members=pair, x_default=None)
    return dict(site=site, landings=landings, clusters=[cluster] if complete else [])


def alternate(lang):
    return f'<link rel="alternate" hreflang="{lang}" href="{advertised[lang]}">'


def page(lang):
    url = pair[lang]
    return (
        f'<!doctype html><html lang="{lang}"><head><title>Topics {lang}</title>'
        '<meta name="robots" content="index, follow">'
        f'<link rel="canonical" href="{url}">'
        + "".join(map(alternate, advertised))
        + f'</head><body><h1>Topics</h1><a href="{url}topic/">Topic</a></body></html>'
    )


with TemporaryDirectory() as folder:
    root = Path(folder)
    for lang in pair:
        (root / (lang + ".html")).write_text(page(lang), encoding="utf-8")
    strict = wgg.growth_audit(root, policy(True))
    sample = wgg.growth_audit(root, policy(False))
    vi = root / "vi.html"
    original = page("vi")
    cases = [
        ("exhaustive pair", strict, strict, "BLOCK"),
        ("required links", sample, sample, "CLEAR"),
    ]
    for label, before, after, expected in [
        ("missing topic", "topic/", "other/", "BLOCK"),
        ("missing return", alternate("en"), "", "BLOCK"),
        ("noindex", "index, follow", "noindex, follow", "BLOCK"),
        ("restored", "", "", "CLEAR"),
    ]:
        vi.write_text(original.replace(before, after), encoding="utf-8")
        cases.append((label, sample, wgg.growth_audit(root, policy(False)), expected))
    for label, baseline, current, expected in cases:
        result = wgg.growth_compare(baseline, current)
        errors = sorted({f["code"] for f in result["current_errors"]})
        print(label, result["decision"], errors)
        assert result["decision"] == expected
PY
```

If you maintain a multilingual site, [share a minimal synthetic example in the feedback thread](https://github.com/autominhlinh/web-growth-guard/issues/1). Include your package version, the intended language set and the result you expected. Please leave out real HTML, private URLs and credentials.
