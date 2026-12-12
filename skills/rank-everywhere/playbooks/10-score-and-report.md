# 10. Score and report

**Purpose:** turn the plays you ran into an honest score, a short list of fixes
the owner can act on, and a report they can understand.

The scoring method here is this skill's own convention, not a formula used by
Google, Bing or any AI company. Its job is to rank fixes and track progress
over time, nothing more.

---

## 1. Quick check (default)

Use when the user gives a URL and asks for a check, or when the request is vague.

1. **Pick two pages.** The URL the user gave (often the home page) and one
   **money page**: the kind of page that brings customers or readers (a product,
   service, pricing, profile or main article page). Take it from the main
   navigation or the sitemap. Trust and answer quality are judged mostly on the
   money page.
2. **Ask at most three questions** if you do not know them already:
   - What does the site do, and for whom? (one sentence)
   - Does it give advice about money, health, safety, legal or civic matters?
     If unsure, treat it as yes (this is called YMYL, "your money or your life").
   - Is it a local business that serves customers at a place or in an area?
3. **Run the scanner** on both pages (`scripts/scan.py`, add `--bot-check` once).
4. **Run these plays** using the scanner output plus a quick look at each page:

   | Pillar | Plays to run in a quick check |
   |---|---|
   | Findable | the first 6 plays of `01-crawl-and-index.md`; the Core Web Vitals field-data play of `02-speed-and-access.md` if the CrUX API or PageSpeed Insights returns field data |
   | Understandable | the first 6 plays of `03-page-content.md`; the first 4 plays of `05-structured-data.md` |
   | Trustworthy | the first 6 plays of `04-trust.md` |
   | Quotable | the first 5 plays of `06-ai-search.md`; the first 4 plays of `07-answers.md` |

5. **Score** with section 3, write the **quick report** (section 5), and say
   whether a full audit is worth it.

If PageSpeed Insights returns HTTP 429 (too many requests), ask the user for a
free API key, or run Lighthouse locally if Node.js and Chrome are available,
otherwise mark that play "not run". Never guess speed numbers.

## 2. Full audit

1. Quick-check intake (questions above).
2. Run the scanner on the home page, every main template (product, category,
   article, location, profile...) and the 5 to 10 pages with the most traffic if
   Search Console data is available.
3. Run every play in playbooks 01 to 07. Where the agent supports parallel
   helpers, give each pillar to one helper and merge the results.
4. Check off-site signals: search the brand name, look for official profiles,
   reviews and mentions, and run the AI-visibility prompt set from
   `06-ai-search.md` (record the date; AI answers vary between runs).
5. Score (section 3), prioritize (section 4), write the full report (section 6).
6. Offer fix mode (section 7) and a date to re-check.

---

## 3. The Rank Everywhere Index

### 3.1 Score each play you ran

| Result | Meaning | Points earned |
|---|---|---|
| Pass | Meets the "Pass if" line | 100% of the play's weight |
| Partial | Mostly meets it, or meets it on some pages only | 50% |
| Fail | Does not meet it | 0% |
| Not run | Could not test (no access, tool unavailable, out of scope) | excluded |
| Not applicable | Does not apply to this site (e.g. hreflang on a one-language site) | excluded |

Play weight comes from its Impact label: **Critical 10, High 6, Medium 3, Low 1.**

### 3.2 Pillar score and confidence

For each pillar:

- **Pillar score** = points earned / points possible for the plays you ran, x 100.
- **Critical cap:** any failed Critical play caps the pillar at 40, because one
  critical failure (for example, the whole site set to noindex) can undo
  everything else.
- **Coverage** = plays run / applicable plays in that pillar's playbooks.
- **Confidence** from coverage: **High** at 70% or more, **Medium** at 40-69%,
  **Low** at 25-39%. Below 25%, write "not scored" instead of a number.

Always print the score with its confidence: `Findable 88 (Medium, 9 of 20 plays)`.

### 3.3 The overall index

Weighted average of the scored pillars. If a pillar is "not scored", leave it
out and share its weight among the others in proportion.

| Pillar | Default | YMYL | Local business |
|---|---|---|---|
| Findable | 30 | 25 | 25 |
| Understandable | 20 | 15 | 20 |
| Trustworthy | 25 | 35 | 30 |
| Quotable | 25 | 25 | 25 |

A local YMYL business (clinic, law firm, financial adviser) uses the YMYL column.

The overall confidence is the lowest confidence among the scored pillars. A
quick check usually has Low or Medium confidence; say so plainly: "This is a
first look, not a full measurement."

### 3.4 Worked example (illustrative numbers)

A quick check of a YMYL site ran these plays:

| Pillar | Plays run / applicable | Points earned / possible | Score | Confidence |
|---|---|---|---|---|
| Findable | 7 / 33 | 47 / 50 | 94 | Not scored (21%) |
| Understandable | 10 / 33 | 64 / 72 | 89 | Low (30%) |
| Trustworthy | 6 / 18 | 41 / 56 | 73 | Low (33%) |
| Quotable | 9 / 29 | 50 / 66 | 76 | Low (31%) |

Points possible come from the Impact weights of the quick-check plays (for
example Trustworthy: five Critical plays x 10 + one High x 6 = 56). No
Critical play failed, so no pillar is capped at 40.

Findable is not scored, so its weight (25) is shared among the others
(15 + 35 + 25 = 75): Understandable 20, Trustworthy 46.7, Quotable 33.3.

Index = (89 x 20 + 73 x 46.7 + 76 x 33.3) / 100 = 17.8 + 34.1 + 25.3 = **77.2,
reported as 77 (Low confidence)**. Findable still appears in the report with
its findings; it just does not count toward the number yet.

### 3.5 Bands

| Index | Label | What to tell the owner |
|---|---|---|
| 85-100 | Strong | "The foundations are solid. The gains now come from content and reputation." |
| 70-84 | Good | "A few clear fixes will make a real difference." |
| 50-69 | Needs work | "Some important things are holding the site back. Here is the order to fix them." |
| 0-49 | At risk | "Something important is blocking you. Let's fix the top item first." |

---

## 4. Choose what to fix first

Rank every failed or partial play by **impact first, then effort**:

| | Low effort (under 1 hour) | Medium (a day) | High (a project) |
|---|---|---|---|
| **Critical** | Do today | Do this week | Start this week |
| **High** | Do this week | Do this month | Plan it |
| **Medium** | Do this month | Plan it | Later |
| **Low** | Batch together | Later | Skip unless cheap |

Merge findings with the same root cause (for example, one template missing a
canonical on 500 pages is one fix, not 500). Put it under the pillar where the
fix lives.

---

## 5. Quick report template

```markdown
# Rank Everywhere quick check: {{site}}

{{date}} | Pages checked: {{home URL}}, {{money page URL}} | YMYL: {{yes/no}} | Local: {{yes/no}}

## In one minute
- **Rank Everywhere Index: {{NN}} ({{confidence}} confidence).** {{one plain sentence on what that means}}
- **Already working well:** {{2-4 short bullets}}
- **Fix first:** {{the top 3 fixes in plain words}}

## Pillars
| Pillar | Score | Confidence | Biggest issue |
|---|---|---|---|
| Findable | | | |
| Understandable | | | |
| Trustworthy | | | |
| Quotable | | | |

## Top 5 fixes
For each fix:
### {{n}}. {{fix in plain words}}  ({{Impact}}, about {{effort}})
- **What we found:** {{evidence: URL, file and line, or measured value}}
- **Why it matters:** {{one plain sentence}}
- **How to fix:** {{numbered steps or code}}
- **How to check it worked:** {{test}}

## Not checked yet
{{what a full audit would add}}
```

## 6. Full report template

```markdown
# Rank Everywhere audit: {{site}}

{{date}} | Scope: {{pages and templates}} | Data: {{scanner, codebase, Search Console, PageSpeed...}}
Not available: {{list and how it affects confidence}}

## Summary for the owner
- Rank Everywhere Index: {{NN}} ({{confidence}})
- What is working: {{bullets}}
- The 3 changes that matter most: {{bullets}}
- This week: {{one concrete list}}

## Pillar scores
| Pillar | Score | Confidence | Plays run | Weight used |
|---|---|---|---|---|

## Action plan
| # | Fix | Impact | Effort | Pillar | Play | Where |
|---|---|---|---|---|---|---|

## Findings by pillar
(per pillar: what works, then each finding with play ID, evidence, why it
matters, fix, confirm)

## AI visibility snapshot
{{prompt set results with date; see 06-ai-search.md}}

## 90-day plan
{{weeks 1-4 fix foundations; 5-8 build content and trust; 9-12 grow; see 08-research-and-plan.md}}

## To confirm with you
{{facts or decisions needed from the owner, marked TO CONFIRM}}

## Next check
{{date and the numbers to compare}}
```

---

## 7. Fix mode

Only when the user asks for changes.

1. One logical change per diff. Show it, say which play it fixes and why, and
   apply it only after the user says yes (or has approved a batch).
2. Never invent facts. Use `TO CONFIRM:` placeholders and list them.
3. Structured data must describe what is visible on the page. No review stars
   without real reviews shown on the page.
4. Never remove or weaken legal, financial, medical or affiliate disclosures.
5. Before changing robots.txt, canonicals, redirects or noindex rules, list
   exactly which URLs are affected.
6. If a URL must change, add a 301 redirect in the same change.
7. Keep the brand's voice. Write for people first.
8. Run the project's build, lint or tests if they exist, and report the result.
9. Re-run the play's **Confirm** step and update the score.

---

## 8. Before you send the report

- Every finding has evidence and a play ID.
- No number you did not measure; estimates are labelled.
- Scores show confidence, and the math adds up.
- The top fixes match the owner's goal.
- Nothing invented; disclosures untouched.
- The report says what was not checked.
- The tone is kind, clear and specific.
