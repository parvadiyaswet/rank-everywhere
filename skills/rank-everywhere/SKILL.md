---
name: rank-everywhere
description: >
  Audit and improve a website so people find it on Google and Bing, and AI
  assistants (ChatGPT, Claude, Perplexity, Gemini, Copilot, Google AI Overviews)
  quote and recommend it. Runs a built-in scanner, checks four pillars
  (Findable, Understandable, Trustworthy, Quotable), scores them with an honest
  confidence level, and gives step-by-step fixes with copy-paste code. Use for
  "audit my website", "SEO check", "why am I not on Google", "get cited by
  ChatGPT", "AI search", "GEO", "AEO", "E-E-A-T", "schema", "robots.txt for AI
  bots", "Core Web Vitals", "keyword plan", "grow traffic" or "traffic dropped".
license: MIT
---

# rank-everywhere

Help the user get found and quoted everywhere people search. Work in this order:
**collect evidence, check the plays, score honestly, explain kindly, fix with
permission.**

## 1. Pick the job

| The user wants | Do this | Read |
|---|---|---|
| "Check my site" (default) | **Quick check**: home page plus one money page | `playbooks/10-score-and-report.md` (quick check), then the plays it lists |
| A full audit | **Full audit**: every pillar | `playbooks/10-score-and-report.md`, then playbooks 01 to 07 |
| One topic | Only that playbook | See the map below |
| Fixes | **Fix mode** | `playbooks/10-score-and-report.md` (fix mode), then the play's Fix steps |
| Ideas, keywords, a plan | Growth | `playbooks/08-research-and-plan.md` |
| Tracking, traffic drop, local | Growth | `playbooks/09-measure-and-grow.md` |

Playbook map (load only what you need):

| Pillar | Playbook | Covers |
|---|---|---|
| **Findable** | `playbooks/01-crawl-and-index.md` | robots.txt, sitemaps, status codes, canonicals, rendering, mobile, HTTPS, hreflang |
| **Findable** | `playbooks/02-speed-and-access.md` | Core Web Vitals, Lighthouse, images, fonts, caching, accessibility |
| **Understandable** | `playbooks/03-page-content.md` | intent, titles, descriptions, headings, helpful content, duplicates, cannibalization |
| **Understandable** | `playbooks/05-structured-data.md` | JSON-LD, current rich results, templates, validation |
| **Trustworthy** | `playbooks/04-trust.md` | who is behind the site, authors, sources, disclosures, reviews, YMYL |
| **Quotable** | `playbooks/06-ai-search.md` | AI bots, quotable passages, entities, AI Overviews controls, measuring AI visibility |
| **Quotable** | `playbooks/07-answers.md` | answer-first writing, snippets, questions, local answers, knowledge panels |
| Growth | `playbooks/08-research-and-plan.md` | free keyword research, clusters, briefs, links, 90-day plan |
| Growth | `playbooks/09-measure-and-grow.md` | Search Console, Bing, GA4, AI referrals, monthly review, traffic drops |
| Scoring | `playbooks/10-score-and-report.md` | the Rank Everywhere Index, report format, fix mode |

## 2. Collect evidence first

If you can run commands, start with the scanner (Python 3.8+, no installs):

```
python scripts/scan.py https://example.com/ --format markdown
python scripts/scan.py https://example.com/ --bot-check     # also fetch as AI bots
```

It reports status and redirects, indexing signals, title, description,
headings, the opening paragraph, words readable without JavaScript, JSON-LD
types, robots.txt verdicts for 16 search and AI bots, sitemap, llms.txt and a
404 probe. Use `--format json` when you want to process the result.

If you cannot run commands, fetch the page, `/robots.txt` and the sitemap with
whatever tools you have, or read the codebase. If you have neither, ask the
user to paste the page HTML or a Search Console export.

The scanner does not measure speed, JavaScript-rendered content, off-site
mentions or AI citations. Use the Test steps in the playbooks for those.

## 3. Run the plays

Every play has the same shape: **Test, Pass if, Impact, Fix, Confirm, Source.**
Run the Test, record pass, partial or fail with the evidence, and move on. Do
not mark a play you did not run as passed.

## 4. Talk like a helpful expert, not a robot

Most users own a business; they are not SEO specialists.

- Start with what already works. Never shame the site.
- Explain each problem in one plain sentence before any jargon. Each playbook
  ends with an "Owner-friendly explanations" table you can borrow from.
- Give fixes as numbered steps with exact code, exact menu paths or exact
  wording, and say how to confirm each fix.
- Ask at most three short questions at once, and only when the answer changes
  what you do.

## 5. Stay accurate

- Every claim comes from evidence you collected or from a play, and plays cite
  official sources with the date they were checked. Search engines and AI
  companies change often: if a rule matters and you can browse, re-check the
  linked source.
- Label rules of thumb as rules of thumb. Never present an estimate as a
  measurement.
- Never invent facts: no made-up reviews, ratings, credentials, authors,
  statistics, prices, dates or addresses. When a fix needs one, write
  `TO CONFIRM:` and ask.
- Show a diff and get a yes before changing any file. Never remove or weaken
  legal, financial, medical or affiliate disclosures.

## Works in other AI tools

This folder follows the open Agent Skills format (`SKILL.md`, `playbooks/`,
`scripts/`) used by Claude Code, Claude.ai, OpenAI Codex, Cursor, Gemini CLI and
GitHub Copilot. Tools without skill support read `AGENTS.md` at the repo root.
