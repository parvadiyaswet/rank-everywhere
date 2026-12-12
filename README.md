# rank-everywhere: SEO and AI search audits for your AI agent

[![Release](https://img.shields.io/github/v/release/parvadiyaswet/rank-everywhere)](https://github.com/parvadiyaswet/rank-everywhere/releases/latest)
[![Tests](https://github.com/parvadiyaswet/rank-everywhere/actions/workflows/tests.yml/badge.svg)](https://github.com/parvadiyaswet/rank-everywhere/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Stars](https://img.shields.io/github/stars/parvadiyaswet/rank-everywhere?style=social)](https://github.com/parvadiyaswet/rank-everywhere/stargazers)

**Get found on Google and Bing. Get quoted by ChatGPT, Claude, Perplexity, Gemini and AI Overviews.**

**Quick start (30 seconds, Claude Code):**

```
/plugin marketplace add parvadiyaswet/rank-everywhere
/plugin install rank-everywhere@rank-everywhere
```

Then ask: `Check https://your-site.com`. Other agents: see [Install](#install).

An agent skill that audits your website (or its code), tells you in plain
English what is holding it back, and walks you through every fix step by step.
It works in Claude Code, Claude.ai, OpenAI Codex, Cursor, Gemini CLI and GitHub
Copilot, and ships with its own zero-install site scanner.

```
You:    Check https://your-site.com
Agent:  Runs the scanner, checks 4 pillars, and replies:
        "Rank Everywhere Index 77 (Low confidence: first look).
         Working well: indexable, fast server, AI search bots allowed...
         Fix first: 1) name a qualified reviewer on your guides  2) ..."
```

![The rank-everywhere scanner checking a real website: indexing, page, structured data and 16 search and AI bots](docs/scan-demo.png)

## The four pillars

| Pillar | The question it answers | Playbooks |
|---|---|---|
| **Findable** | Can search engines and AI bots reach, read and index your pages quickly? | crawl and index, speed and accessibility |
| **Understandable** | Do your pages clearly answer what people search for, and describe themselves in structured data? | page content, structured data |
| **Trustworthy** | Is it clear who stands behind the site, and why they should be believed? | trust (E-E-A-T, sources, disclosures, reviews) |
| **Quotable** | Can AI assistants and answer boxes lift a clear, correct answer from your page and credit you? | AI search, answers |

Plus two growth playbooks (research and planning; measuring and growing) and a
scoring guide.

## What makes it different

- **Built-in scanner.** `scripts/scan.py` collects the evidence in seconds:
  redirects, indexing signals, title and description, headings, the opening
  answer, words readable without JavaScript, structured data, a robots.txt
  verdict for 16 search and AI bots (following RFC 9309 rules), sitemap,
  llms.txt and a 404 probe. Python standard library only, nothing to install (if the optional
certifi package is present, it is used as a fallback for TLS certificates).
- **Plays, not essays.** Every check is a play with the same six parts:
  **Test** (copy-paste command for macOS, Linux and Windows), **Pass if**,
  **Impact**, **Fix** (numbered steps with code), **Confirm**, **Source**.
- **Honest scores.** The Rank Everywhere Index shows a confidence level based
  on how many checks actually ran. A quick look never pretends to be a full
  audit, and a check that was not run never counts as a pass.
- **Official sources only.** Every playbook cites Google Search Central,
  web.dev, Chrome, Bing, OpenAI, Anthropic, Perplexity, Apple, Meta, schema.org,
  W3C or the FTC, with the date it was checked. Rules of thumb are labelled.
- **Kind to beginners.** Findings start with what already works, explain each
  problem in one plain sentence, and every playbook ends with an
  owner-friendly glossary.
- **Safe fixes.** It shows a diff before changing anything, never invents
  reviews, credentials or statistics, and never removes legal disclosures.

## Install

**Claude Code**

```
/plugin marketplace add parvadiyaswet/rank-everywhere
/plugin install rank-everywhere@rank-everywhere
```

**Codex, Cursor, Gemini CLI, Copilot and other agents**

```
git clone https://github.com/parvadiyaswet/rank-everywhere
cp -r rank-everywhere/skills/rank-everywhere .agents/skills/
```

**Claude.ai:** zip the `skills/rank-everywhere` folder and upload it in
Settings under Capabilities > Skills.

Full instructions, including Windows: [docs/GETTING-STARTED.md](docs/GETTING-STARTED.md)

## Use it

```
Check https://your-site.com
Full audit of https://your-site.com, it's a {{local dentist / finance blog / online store}}
Why doesn't ChatGPT recommend us? Our site is https://your-site.com
Fix the top 3 issues in this codebase, one diff at a time
Plan 90 days of content to grow organic traffic
```

More: [docs/PROMPTS.md](docs/PROMPTS.md). A real run: [examples/](examples/).

## Use the scanner on its own

```
python skills/rank-everywhere/scripts/scan.py https://your-site.com --format markdown
python skills/rank-everywhere/scripts/scan.py https://your-site.com --bot-check
```

## Repository layout

```
skills/rank-everywhere/
  SKILL.md                    how the agent works: evidence, plays, scoring, tone
  scripts/scan.py             zero-install scanner
  playbooks/
    01-crawl-and-index.md     Findable
    02-speed-and-access.md    Findable
    03-page-content.md        Understandable
    04-trust.md               Trustworthy
    05-structured-data.md     Understandable
    06-ai-search.md           Quotable
    07-answers.md             Quotable
    08-research-and-plan.md   Growth
    09-measure-and-grow.md    Growth
    10-score-and-report.md    Rank Everywhere Index, report templates, fix mode
docs/                         getting started, prompts, FAQ
examples/                     real reports
tests/                        scanner tests (python -m unittest discover -s tests -t .)
AGENTS.md                     pointer for agents without skill support
```

## Responsible use

- **Only audit sites you own or are allowed to test.** The scanner sends a handful of ordinary requests (the page, robots.txt, the sitemap, llms.txt and one 404 check), and `--bot-check` repeats the page request with search and AI bot user-agent strings. Use `--bot-check` on your own sites only.
- **No data leaves your machine** except those requests to the site you name. No tracking, no accounts, no API keys required.
- **Not legal, financial or medical advice.** Notes on FTC rules, disclosures and YMYL topics explain what official sources say; ask a qualified professional about your own situation.
- **No guarantees.** Search engines and AI assistants decide rankings and citations themselves. This project improves the odds; it cannot promise results.
- **Trademarks.** Google, Bing, ChatGPT, OpenAI, Claude, Anthropic, Perplexity, Gemini, Copilot and other names belong to their owners and are used only to describe compatibility. This project is independent and not affiliated with or endorsed by any of them.
## Related project

[seo-aeo-geo](https://github.com/parvadiyaswet/seo-aeo-geo): the same goal as
a single skill that merges the best checks from 15 open-source SEO skill packs.
Use rank-everywhere for its scanner and step-by-step plays, seo-aeo-geo if you
want the merged community checklists.

## Support the project

If rank-everywhere helped your site, a star helps other people find it, and
issues with ideas or corrections make it better for everyone.

## Contributing

Search engines and AI assistants change their rules often. If a play is out of
date, open an issue with the official source link. See
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
