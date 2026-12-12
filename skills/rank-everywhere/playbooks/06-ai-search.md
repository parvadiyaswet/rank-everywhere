# Playbook 06: AI Search

**Pillar:** Quotable

**Why this matters:** AI assistants such as ChatGPT search, Claude, Perplexity, Copilot and Google's AI Overviews and AI Mode can only quote and link a page that their crawlers were allowed to fetch and could actually read. Once they can read it, clear facts, a well-defined business identity and an honest measurement routine decide whether the site gets cited, and whether what the AI says about it is right.

How to use this playbook:

- Replace `{{SITE}}` with the site origin (for example `https://example.com`), `{{URL}}` with one full page address and `{{BRAND}}` with the business name exactly as the owner writes it.
- Playbook 01 (F1.10, F1.11) checks the crawl side in general. This playbook goes deeper on AI: which bot does what, the owner's training choice, AI-specific controls, quotable writing and measurement.
- In PowerShell always type `curl.exe`, not `curl`, because `curl` there is an alias for a different command.
- Evidence labels: (documented) means an official vendor or standards page says it, (research) means a published study found it, (rule of thumb) means common practice that no vendor guarantees.

## The AI bot table (checked 2026-12-12)

Three jobs, three kinds of bot. A **search** bot builds an index that an AI search product cites and links. A **training** token or bot collects or controls content for training models. A **user-fetch** agent visits one page because a person asked a question right now. Blocking training does not have to mean blocking search or user fetches.

| Operator | robots.txt token | Purpose | Obeys robots.txt? | Official doc |
|---|---|---|---|---|
| Google | `Googlebot` | Search: Google Search, including AI Overviews and AI Mode | Yes (documented) | https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers |
| Google | `Google-Extended` | Training and grounding for Google gen-AI products outside Search (for example Gemini Apps, Vertex AI grounding). A control token only, no separate crawler | Yes (documented) | https://developers.google.com/crawling/docs/google-extended |
| Google | `GoogleOther` | Generic fetches for non-Search uses such as research crawls | Yes (documented) | https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers |
| Microsoft | `bingbot` | Search: Bing and grounding for Copilot answers | Yes (documented) | https://www.bing.com/webmasters/help/which-crawlers-does-bing-use-8c184ec0 |
| OpenAI | `OAI-SearchBot` | Search: shows sites in ChatGPT search answers | Yes; changes take about 24 hours (documented) | https://developers.openai.com/api/docs/bots |
| OpenAI | `GPTBot` | Training: content that may be used to train foundation models | Yes (documented) | https://developers.openai.com/api/docs/bots |
| OpenAI | `ChatGPT-User` | User-fetch: a ChatGPT user or Custom GPT action asks for a page | "robots.txt rules may not apply" (documented) | https://developers.openai.com/api/docs/bots |
| Anthropic | `Claude-SearchBot` | Search: indexing to improve Claude's search results | Yes (documented) | https://support.claude.com/en/articles/8896518 |
| Anthropic | `ClaudeBot` | Training: collects content for model training | Yes, also `Crawl-delay` (documented) | https://support.claude.com/en/articles/8896518 |
| Anthropic | `Claude-User` | User-fetch: a Claude user's question needs the page | Yes (documented) | https://support.claude.com/en/articles/8896518 |
| Perplexity | `PerplexityBot` | Search: surfaces and links sites in Perplexity; Perplexity says it is not used for foundation-model training | Not stated on the page | https://docs.perplexity.ai/guides/bots |
| Perplexity | `Perplexity-User` | User-fetch: a user's question needs the page | "generally ignores robots.txt rules" (documented) | https://docs.perplexity.ai/guides/bots |
| Apple | `Applebot` | Search: Spotlight, Siri, Safari; Apple says the data may also train its models | Yes (documented) | https://support.apple.com/en-us/119829 |
| Apple | `Applebot-Extended` | Training opt-out token; does not crawl; does not remove you from Apple search | Yes (documented) | https://support.apple.com/en-us/119829 |
| Meta | `meta-webindexer` | Search: helps Meta AI cite and link content | Yes, no bypass mentioned (documented) | https://developers.facebook.com/docs/sharing/webmasters/web-crawlers |
| Meta | `meta-externalagent` | Training of foundation models and product indexing | Yes, no bypass mentioned (documented) | https://developers.facebook.com/docs/sharing/webmasters/web-crawlers |
| Meta | `meta-externalfetcher` | User-fetch: fetches links a user asks about | "may bypass robots.txt" (documented) | https://developers.facebook.com/docs/sharing/webmasters/web-crawlers |
| Meta | `facebookexternalhit` | Link previews when a page is shared | May bypass for security checks (documented) | https://developers.facebook.com/docs/sharing/webmasters/web-crawlers |
| Common Crawl | `CCBot` | Open web archive that many AI builders use as training data | Blocking is done through robots.txt (documented) | https://commoncrawl.org/ccbot |
| Shared signal | `__usage_ai-training` | Training preference for every participating company (see Q1.13) | Announced: Bing honors from 2027-02-01, Google "in early 2027" (documented) | https://developers.google.com/search/docs/fundamentals/gen-ai-controls |

Notes: there is no separate "AI Overviews bot". Google's AI features use normal `Googlebot` crawling plus the Search Console control in Q1.3 (documented). User-fetch agents are not reliably controlled by robots.txt at OpenAI, Perplexity and Meta (documented). Private pages need a login, not a robots.txt line. Vendors also add and rename bots, so re-check each doc link before an audit.

## Plays

### Q1.1 AI search bots and user fetchers are allowed in robots.txt

**Test** (copy-paste)

macOS/Linux:

```bash
curl -s {{SITE}}/robots.txt
curl -s {{SITE}}/robots.txt | grep -inE "user-agent: *(\*|googlebot|bingbot|oai-searchbot|chatgpt-user|claude-searchbot|claude-user|perplexitybot|perplexity-user|applebot|meta-webindexer)" -A4
```

Windows PowerShell:

```powershell
curl.exe -s {{SITE}}/robots.txt
curl.exe -s {{SITE}}/robots.txt | Select-String -Pattern "user-agent: *(\*|googlebot|bingbot|oai-searchbot|chatgpt-user|claude-searchbot|claude-user|perplexitybot|perplexity-user|applebot|meta-webindexer)" -Context 0,4
```

**Pass if** no group that applies to a search bot or user-fetch agent from the table contains `Disallow: /` (or disallows the folders that hold public pages), unless the owner has chosen that on purpose and written the reason down.

**Impact** Critical

**Fix**

1. Remember how groups work: a crawler follows only the most specific group that names it, and ignores the `*` group completely once it finds its own name (documented, RFC 9309). So a site with `User-agent: *` / `Allow: /` plus a separate `User-agent: OAI-SearchBot` / `Disallow: /` group is invisible in ChatGPT search.
2. Delete any group that blocks a search bot without a business reason. If a group exists only to set `Crawl-delay` or to block a private folder, copy the private-folder rules into it so the bot still follows them.
3. If the owner wants every AI product to use the site, the simplest correct file is Template B in Q1.4.
4. Publish the file at exactly `{{SITE}}/robots.txt` and once per subdomain (documented by Google and Anthropic; each host has its own file).

**Confirm** Re-run the test. In server or CDN logs, the allowed bots should receive 200 responses for normal pages within a few days. OpenAI says `OAI-SearchBot` changes take about 24 hours (documented).

**Source** https://www.rfc-editor.org/rfc/rfc9309.html , https://developers.openai.com/api/docs/bots , https://support.claude.com/en/articles/8896518 , https://docs.perplexity.ai/guides/bots

### Q1.2 The CDN or firewall does not block the bots robots.txt allows

**Test** (copy-paste)

macOS/Linux:

```bash
for ua in \
 "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.4; +https://openai.com/searchbot" \
 "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ChatGPT-User/1.0; +https://openai.com/bot" \
 "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; GPTBot/1.4; +https://openai.com/gptbot" \
 "Claude-SearchBot" "Claude-User" "PerplexityBot" "Perplexity-User" "meta-webindexer/1.1" ; do
  printf "%s  =>  " "$ua"; curl -s -o /dev/null -w "%{http_code}\n" -A "$ua" {{URL}}
done
```

Windows PowerShell:

```powershell
$uas = @(
 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.4; +https://openai.com/searchbot',
 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ChatGPT-User/1.0; +https://openai.com/bot',
 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; GPTBot/1.4; +https://openai.com/gptbot',
 'Claude-SearchBot','Claude-User','PerplexityBot','Perplexity-User','meta-webindexer/1.1')
foreach ($ua in $uas) { "$ua  =>  " + (curl.exe -s -o NUL -w "%{http_code}" -A $ua {{URL}}) }
```

The OpenAI strings are the published ones; the short names just contain the token.

**Pass if** every bot the owner allowed gets `200`. A `403`, `429`, `503` or a challenge page for these user agents is a finding to investigate.

**Impact** Critical

**Fix**

1. Read the result carefully. This test sends a fake user agent from your own IP address. A well-configured firewall may block it because it checks IP ranges and sees an impostor. So a 403 here means "go check the CDN rules", not "proven blocked" (rule of thumb).
2. Check the real evidence: the CDN or server logs, filtered by each token, for the last 7 days. Look at the status codes the real bots received.
3. Cloudflare: go to Security, Settings, filter by Bot traffic, open "AI Crawler and Agent access policies". It has separate actions for Search, Agent and Training. Set Search and Agent to allow if the owner wants AI visibility; set Training to match Q1.4 (documented).
4. Other CDNs, WAFs and WordPress security plugins: look for rules named "AI bots", "AI scrapers" or "bad bots", exclude the search and user-fetch agents the owner wants, and raise rate limits (429 responses) for verified bots rather than blocking them.
5. When allow-listing by IP, use the official lists: OpenAI `https://openai.com/searchbot.json`, `https://openai.com/gptbot.json`, `https://openai.com/chatgpt-user.json`; Perplexity `https://www.perplexity.ai/perplexitybot.json`, `https://www.perplexity.ai/perplexity-user.json`; Anthropic `https://claude.com/crawling/bots.json`; Common Crawl `https://index.commoncrawl.org/ccbot.json` (documented).

**Confirm** After the change, the CDN logs show 200 responses for the real bots. Re-run the test; spoofed requests may still be blocked, which is fine if real bots pass.

**Source** https://developers.cloudflare.com/bots/additional-configurations/block-ai-bots/ , https://developers.openai.com/api/docs/bots , https://docs.perplexity.ai/guides/bots , https://support.claude.com/en/articles/8896518 , https://commoncrawl.org/ccbot

### Q1.3 Google's "Search generative AI" setting includes the site

**Test** (copy-paste)

Exact thing to check: open `https://search.google.com/search-console/settings/search-gen-ai` while signed in as a Search Console owner of the property (or Settings, then "Search generative AI"). Read which option is selected: Include, Exclude or Inherit. If Inherit, open the parent property and read its setting.

**Pass if** the effective setting is Include (or the owner chose Exclude on purpose and knows the cost).

**Impact** Critical

**Fix**

1. Know what it does: excluding keeps the site's links and content out of AI Overviews, AI Mode and gen-AI features in Discover, and the content cannot be used as input for those answers (documented).
2. Google's guide says a site "must be included in Search generative AI features in Search Console" to be eligible (documented). Include is the default for properties; Inherit is the default for properties with a parent (documented).
3. If the owner wants AI Overviews visibility, choose Include and save.
4. If the owner wants out of AI features but in normal Search, choose Exclude. Google says this control is not a ranking or inclusion signal for the rest of Search and does not affect AI training (documented). Training is handled by `Google-Extended` (Q1.4).
5. Check every property the business owns (domain property and URL-prefix properties), because settings inherit from the closest manually configured parent (documented).

**Confirm** Google says exclusion usually takes effect within 1-2 days, sometimes longer (documented). Watch the Generative AI performance report (Q1.8) for the following weeks.

**Source** https://support.google.com/webmasters/answer/16908024 , https://developers.google.com/search/docs/fundamentals/gen-ai-controls , https://developers.google.com/search/docs/fundamentals/ai-optimization-guide

### Q1.4 The training choice is deliberate (two copy-paste templates)

**Test** (copy-paste)

macOS/Linux:

```bash
curl -s {{SITE}}/robots.txt | grep -inE "user-agent: *(gptbot|claudebot|google-extended|applebot-extended|meta-externalagent|ccbot|__usage_ai-training)" -A3
```

Windows PowerShell:

```powershell
curl.exe -s {{SITE}}/robots.txt | Select-String -Pattern "user-agent: *(gptbot|claudebot|google-extended|applebot-extended|meta-externalagent|ccbot|__usage_ai-training)" -Context 0,3
```

Then ask the owner one question: "Are you happy for AI companies to train models on your public pages?"

**Pass if** the robots.txt rules for training tokens match the owner's answer, and no search bot was blocked as a side effect.

**Impact** High

**Fix**

1. Explain the trade-off in plain words. Blocking training tokens is documented by Google, Apple and OpenAI as separate from search inclusion: `Google-Extended` "doesn't impact a site's inclusion in Google Search", and pages that disallow `Applebot-Extended` "can still be included in search results" (documented).
2. Template A, "Show me in AI search, do not train on me". Replace `{{PRIVATE_PATH}}` or delete those lines:

   ```text
   # Search indexes and live fetches for a person's question: allowed
   User-agent: Googlebot
   User-agent: bingbot
   User-agent: OAI-SearchBot
   User-agent: Claude-SearchBot
   User-agent: PerplexityBot
   User-agent: Applebot
   User-agent: meta-webindexer
   User-agent: ChatGPT-User
   User-agent: Claude-User
   User-agent: Perplexity-User
   Allow: /
   Disallow: /{{PRIVATE_PATH}}/

   # Model training: not allowed
   User-agent: GPTBot
   User-agent: ClaudeBot
   User-agent: Google-Extended
   User-agent: Applebot-Extended
   User-agent: meta-externalagent
   User-agent: CCBot
   Disallow: /

   # Shared training preference (Bing from 2027-02-01, Google planned early 2027)
   User-agent: __usage_ai-training
   Disallow: /

   # Everyone else
   User-agent: *
   Allow: /
   Disallow: /{{PRIVATE_PATH}}/

   Sitemap: {{SITE}}/sitemap.xml
   ```

3. Template B, "Use my content everywhere, including training":

   ```text
   User-agent: *
   Allow: /
   Disallow: /{{PRIVATE_PATH}}/

   Sitemap: {{SITE}}/sitemap.xml
   ```

   No named groups are needed. Allow is the default for every token in the table.
4. Side effects to tell the owner about with Template A: disallowing `Google-Extended` also stops grounding in Google gen-AI products outside Search, such as Gemini Apps (documented). Disallowing `meta-externalagent` covers Meta training; `meta-webindexer` stays allowed for citations (documented). Note that `Applebot` itself may also feed Apple training; `Applebot-Extended` is the opt-out (documented).

**Confirm** Fetch robots.txt again and read it as served. Google's robots.txt report in Search Console shows the version Google last fetched.

**Source** https://developers.google.com/crawling/docs/google-extended , https://support.apple.com/en-us/119829 , https://developers.openai.com/api/docs/bots , https://developers.facebook.com/docs/sharing/webmasters/web-crawlers , https://commoncrawl.org/ccbot

### Q1.5 Snippet rules do not accidentally hide key content from AI answers

**Test** (copy-paste)

macOS/Linux:

```bash
curl -s {{URL}} | grep -ioE '<meta[^>]+name="(robots|googlebot|bingbot)"[^>]*>'
curl -s -I {{URL}} | grep -i "x-robots-tag"
curl -s {{URL}} | grep -io "data-nosnippet" | wc -l
```

Windows PowerShell:

```powershell
curl.exe -s {{URL}} | Select-String -Pattern '<meta[^>]+name="(robots|googlebot|bingbot)"[^>]*>' -AllMatches | ForEach-Object { $_.Matches.Value }
curl.exe -s -I {{URL}} | Select-String -Pattern "x-robots-tag"
(curl.exe -s {{URL}} | Select-String -Pattern "data-nosnippet" -AllMatches).Matches.Count
```

**Pass if** public pages that should be cited have no `nosnippet`, no small `max-snippet:N`, and `data-nosnippet` wraps only text the owner deliberately wants out of snippets.

**Impact** High

**Fix**

1. Know the effects: `nosnippet` "will also prevent the content from being used as a direct input for AI Overviews and AI Mode"; `max-snippet` also limits how much can be used as direct input; `max-snippet:0` equals `nosnippet` (documented).
2. `data-nosnippet` works on `span`, `div` and `section` elements only (documented). Make sure it does not wrap the main content.
3. For normal public pages the generous setting is:

   ```html
   <meta name="robots" content="max-snippet:-1, max-image-preview:large">
   ```

4. Keep `nosnippet` only where the owner has a reason (for example paywalled previews or legal text).
5. Bing's page-level `ai-grounding:disallow` (from 2027-02-01) keeps a page out of Copilot grounding; see Q1.13 and do not add it unless the owner wants out (documented).

**Confirm** Re-run the test. Search Console URL Inspection shows the indexed page; in a few weeks the page can appear in the Generative AI performance report.

**Source** https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag , https://developers.google.com/search/docs/fundamentals/gen-ai-controls , https://blogs.bing.com/search/2026/10/your-content-your-choice-clearer-preferences-for-training-and-grounding/

### Q1.6 The answer text is in the HTML, not only after JavaScript

**Test** (copy-paste)

Pick the one sentence on the page that best answers its main question.

macOS/Linux:

```bash
curl -s -A "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.4; +https://openai.com/searchbot" {{URL}} | grep -c "{{KEY_SENTENCE}}"
```

Windows PowerShell:

```powershell
(curl.exe -s -A "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.4; +https://openai.com/searchbot" {{URL}} | Select-String -Pattern "{{KEY_SENTENCE}}" -SimpleMatch).Count
```

**Pass if** the count is 1 or more: the key sentence arrives in the raw HTML.

**Impact** High

**Fix**

1. Google renders JavaScript (documented), but AI vendors do not document whether their crawlers run JavaScript. Assume many read raw HTML only (rule of thumb).
2. Render public content on the server or at build time (see F1.11 in Playbook 01 for framework steps).
3. Do not hide answers in tabs, accordions or "read more" widgets that fetch text only after a click. Collapsed text that is already in the HTML is fine (rule of thumb).
4. Put prices, hours, specifications and other key facts in text, not only in images or PDFs.

**Confirm** Re-run the test for the five most important pages; each returns 1 or more.

**Source** https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics , https://developers.google.com/search/docs/fundamentals/ai-optimization-guide

### Q1.7 Key passages can be quoted on their own

**Test** (copy-paste)

Exact thing to check: copy the first paragraph under each H2 of `{{URL}}` into a blank document. Read each one alone. Does it name its subject (not "it" or "this"), answer the heading, and make sense without the rest of the page?

**Pass if** at least 80 percent of these paragraphs pass the "read it alone" check (the 80 percent bar is a rule of thumb).

**Impact** High

**Fix**

1. Start each section with a direct answer in one to three sentences, then explain (rule of thumb). Playbook 07 has the full answer-first template.
2. Replace pronouns at the start of a section with the real noun: "{{PRODUCT}} costs ..." not "It costs ...".
3. Put one idea per paragraph. AI answers often lift a sentence or two; a paragraph that mixes three ideas is harder to use cleanly (rule of thumb).
4. Do not chop pages into tiny fragments for AI. Google says "There's no requirement to break your content into tiny pieces" (documented). The goal is clear writing for people, which also happens to quote well.
5. Before/after pattern:

   ```text
   Before: As mentioned above, it depends on several factors, which we cover below.
   After:  {{SERVICE}} in {{CITY}} usually costs {{PRICE_RANGE}} for a {{TYPICAL_JOB}}
           ({{SOURCE_OR_BASIS}}, {{MONTH_YEAR}}). The main factors are {{FACTOR_1}},
           {{FACTOR_2}} and {{FACTOR_3}}.
   ```

**Confirm** Repeat the check. Then run the measurement prompts from Q1.9 after a few weeks and see whether the engine quotes the new sentences.

**Source** https://developers.google.com/search/docs/fundamentals/ai-optimization-guide , https://developers.google.com/search/docs/fundamentals/creating-helpful-content

### Q1.8 AI visibility is measured with the official reports

**Test** (copy-paste)

Exact thing to check:

1. Google Search Console, Performance, "Generative AI" report: note clicks, impressions and CTR for the last 3 months, and the top pages.
2. Search Console Insights: note the query groups and the impression share for the site's core topics.
3. Bing Webmaster Tools, "AI Performance": note Total Citations, Average Cited Pages, the top grounding queries and the most-cited pages.

**Pass if** all three reports are set up for the site and their numbers are copied into the project notes with the date.

**Impact** High

**Fix**

1. Verify the site in Google Search Console and Bing Webmaster Tools if not done yet. Google's Generative AI performance report covers AI Overviews and AI Mode with clicks, impressions and CTR, broken down by page, country, date and device (documented). Query groups and impression share ("how often generative AI responses for a query group included a link to your site") are in the Insights report (documented).
2. Bing's AI Performance report (public preview) shows how often pages are cited in Copilot, Bing AI summaries and some partners. Newer views add intents, topics, citation share and period comparison (documented). Citations are not rankings and grounding queries are a sample (documented).
3. Record a baseline before making changes, then compare monthly. Look for pages with many AI impressions but few clicks, and make sure the cited passage leads naturally to a reason to visit (a tool, price list, booking, deeper data) (rule of thumb).

**Confirm** A dated log exists with at least one baseline row per report.

**Source** https://support.google.com/webmasters/answer/16984139 , https://developers.google.com/search/docs/fundamentals/ai-optimization-guide , https://blogs.bing.com/webmaster/February-2026/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview , https://blogs.bing.com/search/June-2026/New-AI-Visibility-Insights-in-Bing-Webmaster-Tools-Intents-Topics-Citation-Share-Compare

### Q1.9 AI answers are spot-checked by hand with a fixed prompt set

**Test** (copy-paste)

Create the log file:

macOS/Linux:

```bash
printf "date,engine,mode,prompt_id,prompt,run,brand_mentioned,site_cited,cited_urls,facts_correct,notes\n" > ai-visibility-log.csv
```

Windows PowerShell:

```powershell
"date,engine,mode,prompt_id,prompt,run,brand_mentioned,site_cited,cited_urls,facts_correct,notes" | Out-File -Encoding utf8 ai-visibility-log.csv
```

**Pass if** a prompt set exists, each prompt was run on each target engine at least 3 times on the same day, and every run is a row in the log.

**Impact** High

**Fix**

1. Write 20 to 40 prompts in the words real customers use (rule of thumb). Mix four kinds:
   - Brand: "What is {{BRAND}}?", "Is {{BRAND}} any good?"
   - Category: "Best {{CATEGORY}} in {{CITY}}", "How do I choose a {{CATEGORY}}?"
   - Problem: "How do I {{PROBLEM_THE_PRODUCT_SOLVES}}?"
   - Comparison: "{{BRAND}} vs {{COMPETITOR}}"
2. Engines to cover: Google AI Mode and AI Overviews (in a signed-out or private window), ChatGPT with search, Perplexity, Copilot, Claude with web search, Gemini. Record the mode (for example "search on").
3. Run each prompt 3 times per engine because answers vary from run to run (rule of thumb). Use a fresh chat each time.
4. Fill each row, for example:

   ```text
   2026-12-12,perplexity,default,P07,"best {{CATEGORY}} in {{CITY}}",1,yes,no,"{{URL_A}} {{URL_B}}",yes,"competitor list"
   ```

5. Summarize per engine: share of runs that mention the brand, share that cite the site, and any wrong facts. Re-run monthly with the same prompts.
6. Results depend on location, account and time. Treat this as a sample, not a ranking (rule of thumb).

**Confirm** The CSV has rows for every prompt, engine and run, and a monthly summary line is in the project notes.

**Source** https://developers.google.com/search/docs/fundamentals/ai-optimization-guide

### Q1.10 Facts are specific, dated and sourced

**Test** (copy-paste)

macOS/Linux:

```bash
curl -s {{URL}} | sed 's/<[^>]*>/ /g' | grep -oE "[0-9][0-9,.]*( ?%| percent| per cent)" | wc -l
curl -s {{URL}} | grep -oiE '<a [^>]*href="https?://[^"]+"' | grep -vi "{{DOMAIN}}" | wc -l
```

Windows PowerShell:

```powershell
$t = (curl.exe -s {{URL}}) -join " "
([regex]::Matches(($t -replace '<[^>]+>',' '), '[0-9][0-9,.]*( ?%| percent| per cent)')).Count
([regex]::Matches($t, '<a [^>]*href="https?://[^"]+"') | Where-Object { $_.Value -notmatch '{{DOMAIN}}' }).Count
```

Replace `{{DOMAIN}}` with the bare domain (for example `example.com`).

**Pass if** the page's main claims use concrete numbers where numbers exist, each borrowed number links to its source, and nothing on the page repeats keywords unnaturally "for AI".

**Impact** Medium

**Fix**

1. Swap vague words for facts the owner can stand behind: "{{NUMBER}} {{UNIT}}" instead of "lots", "since {{YEAR}}" instead of "for years". Link each outside number to its primary source with the date: "({{SOURCE_NAME}}, {{YEAR}})".
2. Where it helps the reader, add a short attributed quote from a named expert or customer (with permission). Never invent statistics or quotes; without data, say what is true without a number.
3. Why this is worth doing, from the GEO paper ("GEO: Generative Engine Optimization", Aggarwal and co-authors, arXiv 2311.09735 v3, June 2024, noted as accepted to KDD 2024) (research):
   - Setup: 10,000 queries (GEO-bench); a GPT-3.5 based answer engine given the top 5 Google results per query; one source rewritten with each of nine methods; visibility measured as how much of the answer came from that source.
   - Helped: adding quotations, adding statistics and citing sources, roughly 30-40 percent on their word-count measure, "up to 40%" overall. On a 200-query Perplexity.ai test, quotation addition gave about 22 percent.
   - Did not help: keyword stuffing scored below the unmodified baseline, and about 10 percent worse on Perplexity.
   - The catch: gains were large for sources ranked 5th (citing sources +115 percent) but negative for sources already ranked 1st (citing sources -30 percent), and results varied by domain.
   - Limits the authors state: engines change, so methods may need to adapt; effects on search rankings were not measured; query mixes shift over time.
4. Practical reading: real quotes, real numbers and real citations are good writing anyway and the study supports them. Treat the percentages as a lab result with older models, not a promise for today's ChatGPT, Gemini or Copilot. Correct any internal brief that quotes "40 percent more AI traffic" as a guarantee.

**Confirm** Re-run the test, open a sample of the source links to check they say what the page claims, and check briefs now describe the GEO paper with its limits.

**Source** https://arxiv.org/abs/2311.09735 , https://arxiv.org/html/2311.09735v3 , https://developers.google.com/search/docs/fundamentals/creating-helpful-content

### Q1.11 The business is one clear entity, on the site and off it

**Test** (copy-paste)

macOS/Linux:

```bash
curl -s {{SITE}}/ | grep -o '"@type" *: *"[A-Za-z]*"' | sort | uniq -c
curl -s {{SITE}}/ | tr -d '\n' | grep -oE '"sameAs" *: *\[[^]]*\]'
```

Windows PowerShell:

```powershell
$h = (curl.exe -s {{SITE}}/) -join ""
[regex]::Matches($h, '"@type"\s*:\s*"[A-Za-z]+"') | ForEach-Object Value | Group-Object | Select-Object Count, Name
[regex]::Matches($h, '"sameAs"\s*:\s*\[[^\]]*\]') | ForEach-Object Value
```

Then search Google and Bing for `"{{BRAND}}" -site:{{DOMAIN}}` and `"{{BRAND}}" reviews`. For the first 20 third-party pages, note whether the name, location, offer and contact details match the site.

**Pass if** the home page has `Organization` (or a more specific type such as `LocalBusiness`) structured data with the same name, logo and URL the site shows, a `sameAs` list of the business's real official profiles, and none of the first 20 third-party results spells the name differently or states outdated facts.

**Impact** Medium

**Fix**

1. Pick one official name and use it on the site, social profiles, directories and the Google Business Profile.
2. Add or correct the markup on the home page (fill only fields that are true):

   ```html
   <script type="application/ld+json">
   {
     "@context": "https://schema.org",
     "@type": "Organization",
     "name": "{{BRAND}}",
     "url": "{{SITE}}/",
     "logo": "{{SITE}}/{{LOGO_PATH}}",
     "description": "{{ONE_SENTENCE_WHAT_YOU_DO}}",
     "sameAs": [
       "{{OFFICIAL_PROFILE_URL_1}}",
       "{{OFFICIAL_PROFILE_URL_2}}"
     ]
   }
   </script>
   ```

3. Only list profiles the business controls or that are about it. Never list a competitor or an unrelated page.
4. Keep an "About" page that states who runs the business, where, since when and what it does, in plain sentences.
5. Structured data is not required for Google's AI features (documented), but Organization markup helps Google connect the business to its logo and profiles in Search (documented); the effect on other AI engines is a rule of thumb.
6. Off-site presence: AI answers often lean on reviews, directories, news and comparison pages (rule of thumb), and Google notes a site may appear in AI responses because other sites link to it (documented). Claim and update Google Business Profile, Bing Places, Apple Business Connect and the field's main directories; fix outdated facts at the source; earn real mentions with useful data or expert comment. Never buy mentions or reviews: Google says seeking inauthentic mentions is not helpful and its spam systems act on it (documented).
7. Wikipedia and Wikidata only if truly notable. Wikipedia expects significant coverage in reliable sources independent of the subject (documented); most small businesses do not meet it, and that is normal. Owners with a conflict of interest should not edit their own article and should propose changes on the talk page (documented). Wikidata has its own notability policy and still needs verifiable references (documented). Never create entries just for marketing.

**Confirm** Google's Rich Results Test or the Schema Markup Validator shows the Organization item without errors; brand searches show consistent naming and current facts a month later; any Wikipedia or Wikidata entry that exists is accurate and sourced.

**Source** https://developers.google.com/search/docs/appearance/structured-data/organization , https://developers.google.com/search/docs/fundamentals/ai-optimization-guide , https://validator.schema.org/ , https://en.wikipedia.org/wiki/Wikipedia:Notability , https://en.wikipedia.org/wiki/Wikipedia:Conflict_of_interest , https://www.wikidata.org/wiki/Wikidata:Notability , https://developers.google.com/crawling/docs/google-extended

### Q1.12 Wrong AI answers about the business get traced and fixed

**Test** (copy-paste)

Exact thing to check: from the Q1.9 log, filter rows where `facts_correct` is `no`. For each, copy the wrong statement and the cited URLs.

**Pass if** every wrong statement has a known source (or "no source shown") and an action with a date.

**Impact** Medium

**Fix**

1. Open each cited page. Most wrong answers repeat an outdated or unclear page: an old directory listing, an old blog post, or the site's own unclear wording (rule of thumb).
2. Fix your own pages first: state the correct fact in one plain sentence near the top of the relevant page, with a date ("Prices as of {{MONTH_YEAR}}"). Remove or update contradicting old pages; redirect retired ones.
3. Fix third-party sources: update profiles you control, ask site owners to correct others.
4. Check that the corrected page is crawlable by the engine's bots (Q1.1, Q1.2) and ask for a recrawl: URL Inspection in Search Console, IndexNow or URL submission in Bing Webmaster Tools.
5. Use the feedback button in the AI product on the wrong answer and describe the correct fact with a link. The effect is not documented; treat it as a small extra step (rule of thumb).
6. For Google knowledge panel facts, use the knowledge panel feedback route (Playbook 07).

**Confirm** Re-run the affected prompts after 2 to 6 weeks and log the result.

**Source** https://developers.google.com/search/docs/fundamentals/ai-optimization-guide , https://www.bing.com/indexnow/getstarted

### Q1.13 Upcoming training and grounding signals are planned for

**Test** (copy-paste)

macOS/Linux:

```bash
curl -s {{SITE}}/robots.txt | grep -inE "__usage|content-usage"
curl -s -i {{URL}} | grep -ioE "(<meta[^>]+(noarchive|nocache|ai-training|ai-grounding)[^>]*>|^x-robots-tag:.*)"
```

Windows PowerShell:

```powershell
curl.exe -s {{SITE}}/robots.txt | Select-String -Pattern "__usage|content-usage"
curl.exe -s -i {{URL}} | Select-String -Pattern '(<meta[^>]+(noarchive|nocache|ai-training|ai-grounding)[^>]*>|^x-robots-tag:.*)' -AllMatches | ForEach-Object { $_.Matches.Value }
```

**Pass if** the site's training and grounding preferences are written in the new forms where the owner wants an opt-out, and the owner knows that `noarchive` and `nocache` stop counting for Bing AI after 2027-03-01.

**Impact** Medium

**Fix**

1. Shared training token. Google, Microsoft and others announced support for a shared robots.txt group. Spell it exactly, with one underscore after "usage":

   ```text
   User-agent: __usage_ai-training
   Disallow: /
   ```

   Bing honors it as pages are crawled from 2027-02-01 (documented). Google intends to support it "in early 2027" (documented, planned).
2. Bing grounding is page-level only (documented): `<meta name="Bingbot" content="ai-grounding:disallow">` or the header `X-Robots-Tag: Bingbot: ai-grounding:disallow`. Use only if the owner wants pages kept out of Copilot answers.
3. Bing will stop reading `noarchive` and `nocache` as AI preferences after 2027-03-01. Sites that used them on 2026-12-15 can record a temporary grounding preference in Bing Webmaster Tools (documented). Remove them or replace them with the new tags.
4. The IETF AI Preferences working group is drafting a related standard: a `Content-Usage` rule for robots.txt (for example `Content-Usage: train-ai=n`). It is still an Internet-Draft (draft-ietf-aipref-attach-05, August 2026), not an RFC (documented). Do not rely on it alone yet.
5. Anthropic says it is rolling out support for a machine-readable "no AI training" signal following an IETF draft, and that rules naming `ClaudeBot` take priority (documented). Keep the named groups from Q1.4 as well.

**Confirm** The served robots.txt and headers show exactly the intended lines; Bing Webmaster Tools shows any recorded temporary preference.

**Source** https://blogs.bing.com/search/2026/10/your-content-your-choice-clearer-preferences-for-training-and-grounding/ , https://developers.google.com/crawling/docs/google-extended , https://datatracker.ietf.org/doc/draft-ietf-aipref-attach/ , https://support.claude.com/en/articles/8896518

### Q1.14 llms.txt is optional, honest and cheap

**Test** (copy-paste)

macOS/Linux:

```bash
curl -s -o /dev/null -w "%{http_code}\n" {{SITE}}/llms.txt
curl -s {{SITE}}/llms.txt | head -30
```

Windows PowerShell:

```powershell
curl.exe -s -o NUL -w "%{http_code}`n" {{SITE}}/llms.txt
curl.exe -s {{SITE}}/llms.txt | Select-Object -First 30
```

**Pass if** either there is no llms.txt and nobody is counting on one, or the file exists, returns 200, and every link in it works and points to current pages.

**Impact** Low

**Fix**

1. Honest status: llms.txt is a proposal by Jeremy Howard (llmstxt.org), not a standard (documented). Google says Google Search does not use llms.txt and that creating one will not help or hurt visibility in Search (documented). No major AI search vendor in the table above documents using it for ranking or citations.
2. It can still help agents and developer tools that read documentation, so it is reasonable for software, API or documentation sites (rule of thumb).
3. If the owner wants one, keep it short. The format is Markdown: an H1 with the site name (the only required part), a blockquote summary, then H2 sections with link lists:

   ```markdown
   # {{BRAND}}

   > {{ONE_SENTENCE_WHAT_THE_SITE_OFFERS}}

   ## Main pages
   - [{{PAGE_TITLE_1}}]({{SITE}}/{{PATH_1}}): {{ONE_LINE_DESCRIPTION}}
   - [{{PAGE_TITLE_2}}]({{SITE}}/{{PATH_2}}): {{ONE_LINE_DESCRIPTION}}

   ```

   Do not spend time on it before Q1.1 to Q1.9 pass.

**Confirm** The file returns 200 and every link returns 200.

**Source** https://llmstxt.org/ , https://developers.google.com/search/docs/fundamentals/ai-optimization-guide

## Owner-friendly explanations

| Term | What it means for your business |
|---|---|
| AI Overviews / AI Mode | Google's AI-written answers at the top of results (Overviews) and its chat-style search (AI Mode). |
| Search bot | A program that reads your pages so an AI search product can find and cite them later. Blocking it makes you invisible there. |
| Training bot or token | A program or robots.txt name that controls whether AI companies may use your pages to teach their models. Blocking it usually does not remove you from search. |
| User-fetch agent | A visit made because one person asked an assistant about your page right now. Some of these do not follow robots.txt. |
| robots.txt | A public text file of "please read / please do not read" requests for bots. It is a polite request, not a lock. |
| Search generative AI setting | A switch in Google Search Console that keeps your site in or out of Google's AI answers without affecting normal results. |
| nosnippet / max-snippet | Page tags that limit how much text Google may show or feed into AI answers. |
| Grounding | When an AI looks up live web pages to support its answer, then cites them. |
| Entity | The business as a "thing" search engines recognise, with one name, one address and linked official profiles. |
| sameAs | A list in your site's code that says "these profiles are also us". |
| llms.txt | An optional file that gives AI tools a short map of your site; not used by Google Search. |

## Sources (checked 2026-12-12)

- OpenAI, Overview of OpenAI crawlers: https://developers.openai.com/api/docs/bots
- Anthropic, Does Anthropic crawl data from the web, and how can site owners block the crawler: https://support.claude.com/en/articles/8896518
- Perplexity, Perplexity crawlers: https://docs.perplexity.ai/guides/bots
- Apple, About Applebot: https://support.apple.com/en-us/119829
- Meta, Meta web crawlers: https://developers.facebook.com/docs/sharing/webmasters/web-crawlers
- Common Crawl, CCBot: https://commoncrawl.org/ccbot
- Google, Common crawlers and user agent tokens: https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers
- Google, Overview of the Google-Extended token: https://developers.google.com/crawling/docs/google-extended
- Google, Control how your content is used for generative AI at Google: https://developers.google.com/search/docs/fundamentals/gen-ai-controls
- Google, AI features and your website: https://developers.google.com/search/docs/appearance/ai-features
- Google, Guide to optimizing for generative AI features on Google Search: https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- Google, Robots meta tag, data-nosnippet and X-Robots-Tag: https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag
- Google, JavaScript SEO basics: https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics
- Google, Creating helpful, reliable, people-first content: https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- Google, Organization structured data: https://developers.google.com/search/docs/appearance/structured-data/organization
- Search Console Help, Search generative AI control: https://support.google.com/webmasters/answer/16908024
- Search Console Help, Generative AI performance report (Search): https://support.google.com/webmasters/answer/16984139
- Bing, Which crawlers does Bing use: https://www.bing.com/webmasters/help/which-crawlers-does-bing-use-8c184ec0
- Bing, Your content, your choice: clearer preferences for training and grounding (October 2026): https://blogs.bing.com/search/2026/10/your-content-your-choice-clearer-preferences-for-training-and-grounding/
- Bing, Introducing AI Performance in Bing Webmaster Tools (public preview, February 2026): https://blogs.bing.com/webmaster/February-2026/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview
- Bing, New AI visibility insights: intents, topics, citation share, compare (June 2026): https://blogs.bing.com/search/June-2026/New-AI-Visibility-Insights-in-Bing-Webmaster-Tools-Intents-Topics-Citation-Share-Compare
- Bing, IndexNow: https://www.bing.com/indexnow/getstarted
- Cloudflare, AI Crawler and Agent access policies: https://developers.cloudflare.com/bots/additional-configurations/block-ai-bots/
- IETF, draft-ietf-aipref-attach (Internet-Draft, version 05, August 2026): https://datatracker.ietf.org/doc/draft-ietf-aipref-attach/
- RFC 9309, Robots Exclusion Protocol: https://www.rfc-editor.org/rfc/rfc9309.html
- llms.txt proposal: https://llmstxt.org/
- Aggarwal et al., GEO: Generative Engine Optimization, arXiv 2311.09735 v3: https://arxiv.org/abs/2311.09735
- Wikipedia, Notability: https://en.wikipedia.org/wiki/Wikipedia:Notability
- Wikipedia, Conflict of interest: https://en.wikipedia.org/wiki/Wikipedia:Conflict_of_interest
- Wikidata, Notability: https://www.wikidata.org/wiki/Wikidata:Notability
