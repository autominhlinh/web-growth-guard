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

## Optional maintainer services

The software is free under the MIT license. These are indicative prices in USD for teams that want hands-on help.

| Scope | Deliverable | Pilot estimate |
| --- | --- | --- |
| One page before and after a change | Findings, fixes to consider and one recheck | $29 |
| One template, up to ten exported pages across two languages | A page-by-page report, language link review and one recheck | $79 |
| GitHub Actions setup | Proposed workflow, baseline handling and handoff for your team to install | From $149 |

Run the checks on your machine. You retain control of deployment. No production access, hosting, subscriptions, ranking promises or automatic payments. Agree on scope, timing, a private communication channel, retention and fees before sharing data or starting work.

[Ask about availability](https://github.com/autominhlinh/web-growth-guard#optional-maintainer-review) with just a page count, language count, change type and approximate timing. GitHub issues are public. Omit names, contact details, addresses, URLs, files and logs. For a technical question use [free support](https://github.com/autominhlinh/web-growth-guard/issues/1).
