# Example: first look at a franchise-cost research site

A real run of `scripts/scan.py` on 12 December 2026 against
https://truefranchisecost.com/ (home page) and one money page,
https://truefranchisecost.com/franchise/7-brew. The site is run by this project's author.

This is **evidence only**. A scan covers too few plays to score (under 25% of
each pillar), so no Rank Everywhere Index is given. That is the skill working
as designed: it never turns a quick scan into a confident number.

## What the scanner found

| Check | Home page | Money page |
|---|---|---|
| Status, redirects | 200, none | 200, none |
| Server response (TTFB) | 329 ms | 401 ms |
| noindex | no | no |
| Canonical | self | self |
| HSTS | yes | yes |
| Title length | 57 characters | 53 characters |
| Meta description | 142 characters | 149 characters |
| H1 | 1 | 1 |
| Words readable without JavaScript | 2,205 | 3,845 |
| Opening answer paragraph | 48 words | 63 words, states the cost range and its source |
| Question-style subheadings | 2 of 20 | 12 of 27 |
| JSON-LD types | Organization, WebSite | Article, BreadcrumbList, FAQPage, Organization, WebPage |
| sameAs links | 0 | 0 |
| 404 handling | real 404 | real 404 |

Site-wide: robots.txt allows all 15 search and AI bots checked, the sitemap
lists 587 URLs, llms.txt is present, and the page returned the same status to
Googlebot, Bingbot, OAI-SearchBot, GPTBot, ClaudeBot and PerplexityBot
user-agents as to a browser.

## How the skill would explain it to the owner

**Already working well.** Search engines and AI assistants can reach and read
every page checked, there are no blocking rules, and the money page opens with
a direct, sourced answer, which is exactly what answer boxes and AI assistants
quote.

**Worth doing next** (each links to its play):

1. **Connect the brand to its official profiles.** The Organization markup has
   no `sameAs` links, so engines must guess which social and directory
   profiles belong to the site. Add them (`05-structured-data.md`, the
   @id and sameAs play; `06-ai-search.md`, entity clarity).
2. **Do not count on FAQ rich results.** The money page has FAQPage markup.
   Google stopped showing FAQ rich results on 7 May 2026, so keep the questions
   for readers but expect no special search display
   (`05-structured-data.md`, supported and retired types).
3. **Add a visible "last updated" date and dateModified on the home page.**
   The money page has one; the home page does not (`03-page-content.md`,
   freshness and dates).
4. **Turn more home-page subheadings into the questions people ask.** Two of 20
   are questions today (`07-answers.md`, question-led headings).

**Not checked yet:** Core Web Vitals, rendered JavaScript, authors and
reviewers, off-site reputation and AI answer citations. A full audit runs those
plays and would produce a scored index.