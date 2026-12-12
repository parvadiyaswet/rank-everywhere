# Changelog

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