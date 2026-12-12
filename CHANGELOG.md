# Changelog

## 1.0.3 (2026-12-13)

- Scanner: if the page fails the TLS check because Python's own root store is
  out of date (for example Let's Encrypt's newer roots, used by GitHub Pages),
  it retries with the optional `certifi` bundle when that is installed. The
  error hint now says `python -m pip install --upgrade certifi`.
- README: a demo image of a real scan.
- Website: shorter page title, `dateModified` in the structured data.

## 1.0.2 (2026-12-13)

- Scanner: no longer reports noindex for values such as `max-image-preview:none`;
  reads `googlebot: noindex` style headers; decodes compressed pages cut off at
  the size limit; adds Meta's search bot (`meta-webindexer`), now 16 bots.
- Scoring guide: corrected the worked example so points possible match the
  play weights.
- Playbooks: Bing `noarchive`/`nocache` cutoff date, `rel="nofollow"` also
  accepted for paid links, small wording fixes.
- README: new Responsible use section (own sites only, no affiliation, not legal
  advice). FAQ lists every request the scanner makes.

## 1.0.1 (2026-12-12)

- The scanner's markdown report now says when a page could not be fetched,
  with the reason and a plain hint (certificate, DNS, timeout, refused,
  redirect loop), instead of showing empty results.
- Two new tests (15 in total).

## 1.0.0 (2026-12-12)

First release.

- Four pillars (Findable, Understandable, Trustworthy, Quotable) and two growth
  playbooks, written from official documentation and checked on 2026-12-12.
- Every check is a play: Test, Pass if, Impact, Fix, Confirm, Source.
- Built-in scanner (`scripts/scan.py`), standard-library Python, with
  RFC 9309 robots.txt verdicts for 15 search and AI bots and unit tests.
- The Rank Everywhere Index with confidence levels, quick and full report
  templates, and fix-mode rules.