# Reviewing a template before release

A product title changes in English. The Vietnamese page still renders, but a shared template now points both canonicals to English. A screenshot would look fine. The search tags tell a different story.

## Check a change yourself

1. Open the [browser checker](https://autominhlinh.github.io/web-growth-guard/check/). Try the example first. The comparison shows each changed value alongside the original.
2. Paste two sanitized HTML heads from the same page. Use absolute URLs. For a single export choose Canonical, Hreflang or Noindex. AI edit review uses the same local comparison and asks you to reconcile changes with your instructions. It never calls a model.
3. If a translation lost an alternate, check the other page too. For the complete language map use the [CLI with a trusted baseline](manifest-and-ci.md). The original HTML checker reviews one page at a time. The [pair checker](https://autominhlinh.github.io/web-growth-guard/pair/) checks reciprocal link tags for two declared translations. Neither checks HTTP headers, live rendering or indexing.

The browser tool processes inputs locally. Remove secrets first. Use Clear when finished. The [source is on the Pages branch](https://github.com/autominhlinh/web-growth-guard/blob/gh-pages/check/index.html).

## Example report

The following example uses fictional pages and assumes both translations should be indexable with self-referencing canonical URLs.

| Page | Finding | Suggested change | After recheck |
| --- | --- | --- | --- |
| /vi/item/ | Canonical now points to /en/item/ | Restore the Vietnamese target | Matches the page |
| /en/item/ | Title changed as requested | Keep the approved copy | Title retained |

## Check both translations for free

[Read the bilingual pilot](https://autominhlinh.github.io/web-growth-guard/review/) or [open the Vietnamese guide](https://autominhlinh.github.io/web-growth-guard/vi/review/). The two saved pages linked to themselves and each other. The other fourteen language destinations were outside the sample.

1. List the intended English and Vietnamese URLs. Check that the canonical on each page matches its intended URL.
2. Check each page's English and Vietnamese alternates against those two URLs. The pair should give four matches when both languages are required.
3. Try the [deliberately broken example](https://autominhlinh.github.io/web-growth-guard/pair/). Restore the missing return link in your local copy and recheck.
4. Use the [free report tool](https://autominhlinh.github.io/web-growth-guard/audit/) for individual page checks. Keep sensitive data out of exports and review PDFs before sharing.

[Technical feedback](https://github.com/autominhlinh/web-growth-guard/issues/1) is public, including usernames. Use a fictional example and describe the expected and actual results. Never post customer data, files, site URLs or secrets.
