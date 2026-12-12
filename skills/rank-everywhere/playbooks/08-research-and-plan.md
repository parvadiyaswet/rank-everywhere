# 08 Research and Plan

**Pillar:** Growth (not scored)

**Why this matters:** A technically perfect site still gets no visitors if its pages answer questions nobody asks, or answer them in a form that does not match what searchers want. This playbook turns free data (your own Search Console, the live results page and the words your customers use) into a short, honest plan: which page targets which query, what to write next and what to fix first.

This pillar is not scored. It runs after the audit pillars, and its output is a plan the owner can act on. Every template below uses `{{PLACEHOLDERS}}`. Fill them with real data from the site; never invent volumes, rankings or numbers.

## Plays

### G1.1 Mine your own Search Console queries

**Test** (copy-paste)
In Google Search Console, select the property, then open: **Performance > Search results**. Set **Date: Last 3 months**. Tick **Total clicks, Total impressions, Average CTR, Average position**. Open the **Queries** tab. Click **Export** (top right) and choose **Download CSV**, **Download Excel** or **Google Sheets**.

**Pass if** you have an exported query list with clicks, impressions, CTR and position, saved with the date range in the file name.

**Impact** Critical

**Fix**
1. Export twice: once for the **Queries** tab and once for the **Pages** tab. Name the files `gsc-queries-{{SITE}}-{{START_DATE}}-to-{{END_DATE}}.csv` and `gsc-pages-{{SITE}}-{{START_DATE}}-to-{{END_DATE}}.csv`.
2. Know the limit: the Search Console interface and its export show at most **1,000 rows**. The totals at the top are still the real totals. For a bigger site, get more rows like this:
   - filter by page (**+ Add filter > Page > URLs containing > `{{FOLDER}}`**) and export each section separately, or
   - use the Search Analytics API or the Looker Studio connector (higher row limits), or
   - set up bulk data export to BigQuery (**Settings > Bulk data export**; property owners only; BigQuery usage beyond the free tier is billed).
3. Sort the queries export by **Impressions**, highest first. Mark three groups:
   - **Quick wins**: average position about 8 to 20 with real impressions. The page is close; improve it (rule of thumb).
   - **Low CTR**: position 1 to 5 but CTR well below the site's own average. Rewrite the title and description.
   - **Wrong page**: the query is shown with a page that does not really answer it. Map it to a better page (see G1.2).
4. To see which page ranks for a query, click the query row, then open the **Pages** tab.
5. Paste the results into the research sheet (G1.7) with `source = GSC`.

**Confirm** The research sheet has a GSC tab with up to 1,000 rows, a date range in the header and a filled `group` column (quick win, low CTR, wrong page, keep).

**Source**
- https://support.google.com/webmasters/answer/7576553
- https://developers.google.com/search/blog/2022/10/performance-data-deep-dive
- https://support.google.com/webmasters/answer/12918484

### G1.2 Map one primary query per URL

**Test** (copy-paste)
In the research sheet, filter the `target_url` column for duplicates. Then, in Search Console, open **Performance > Search results**, click any one primary query and open the **Pages** tab.

**Pass if** every primary query has exactly one target URL, every important URL has exactly one primary query, and Search Console does not show two of your pages taking turns for the same primary query.

**Impact** Critical

**Fix**
1. Add these columns to the sheet if they are missing: `primary_query`, `target_url`, `secondary_queries`, `intent`, `status`.
2. For each URL, choose one primary query: the one that best matches the page's main purpose and has the most real demand in your data. Put close variants (plurals, word order, synonyms) in `secondary_queries`. Do not make a new page for them.
3. Where two pages target the same primary query, choose one:
   - **Merge**: move the best content into the stronger page, then 301-redirect the weaker URL to it.
   - **Split**: if the intents really differ (for example "{{TOPIC}} price" vs "how to {{TOPIC}}"), rewrite each page so it clearly serves one intent and retarget one of them.
   - **Link**: if both must stay, link the supporting page to the main page with descriptive anchor text.
4. Write the decision into the sheet:
   ```
   primary_query: {{PRIMARY_QUERY}}
   target_url: {{URL}}
   action: keep | merge into {{URL}} | split | new page
   reason: {{ONE_LINE_REASON}}
   ```
5. New pages get a row (with `status = planned`) before anyone writes them.

**Confirm** After 4 to 8 weeks, the **Pages** tab for each primary query shows one dominant URL (rule of thumb for timing).

**Source**
- https://developers.google.com/search/docs/fundamentals/seo-starter-guide
- https://developers.google.com/search/docs/crawling-indexing/301-redirects

### G1.3 Read intent from the live results page

**Test** (copy-paste)
Open a private browser window and search for the query on google.com and bing.com. Write down what the first page shows: page types (guides, product pages, category pages, videos, tools, local listings, forums), the features shown (People Also Ask, video, map, shopping, images) and the format of the top results.

**Pass if** every primary query in the sheet has an `intent` value and a `format` value taken from the live results page, not guessed.

**Impact** High

**Fix**
1. Use four intent labels:
   - **Know**: the searcher wants an answer or explanation (guides, definitions, how-to).
   - **Do**: the searcher wants to buy, sign up, download or book (product, pricing, sign-up pages).
   - **Compare**: the searcher is choosing (reviews, "best", "vs", "alternatives").
   - **Go**: the searcher wants a specific site or place (brand, login, local listings).
2. Label by what ranks, not by what you would like to sell. If the top results are all guides, a product page is unlikely to fit (rule of thumb).
3. Record it:
   ```
   query: {{QUERY}}
   checked_on: {{DATE}}  location: {{COUNTRY_OR_CITY}}
   intent: know | do | compare | go | mixed
   dominant_format: {{GUIDE_LIST_TOOL_PRODUCT_CATEGORY_VIDEO_FORUM}}
   serp_features: {{PAA_VIDEO_MAP_SHOPPING_IMAGES_NONE}}
   top3_urls: {{URL_1}}, {{URL_2}}, {{URL_3}}
   ```
4. If the results are **mixed**, serve the most common type first and cover the second type in a section of the page.
5. Results vary by country and over time. Re-check before writing a brief.

**Confirm** Spot-check five rows: a second person searching the same query reaches the same intent label.

**Source**
- https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- https://developers.google.com/search/docs/fundamentals/seo-starter-guide

### G1.4 Group keywords into topic clusters

**Test** (copy-paste)
For two keywords you think belong together, search each and compare the top 10 organic URLs. Count how many URLs appear in both lists.

**Pass if** every keyword in the sheet has a `cluster` value, and each cluster has one pillar page plus its supporting pages.

**Impact** High

**Fix**
1. **Shared-results method (rule of thumb):** if two queries share about 3 or more of the same top 10 URLs, Google probably sees them as one topic. Put them on one page. If they share 0 or 1, they usually need separate pages.
2. Sort the sheet by your best guess at topic, then test borderline pairs with the method above.
3. Name each cluster after its broadest query. The broadest query usually goes to the **pillar page**; narrower queries go to **supporting pages**.
4. Write the cluster down:
   ```
   cluster: {{CLUSTER_NAME}}
   pillar: {{PILLAR_QUERY}} -> {{PILLAR_URL}}
   supporting:
     - {{QUERY_A}} -> {{URL_A}}
     - {{QUERY_B}} -> {{URL_B}}
   merged into pillar (same results): {{QUERY_C}}, {{QUERY_D}}
   ```
5. Keep clusters small enough for one team to finish. 5 to 15 pages per cluster is a workable size (rule of thumb).

**Confirm** No two rows with the same `cluster` and the same `target_url` have different primary queries, and every supporting page has a link to its pillar (see G1.9).

**Source**
- https://developers.google.com/search/docs/fundamentals/seo-starter-guide
- https://developers.google.com/search/docs/fundamentals/creating-helpful-content

### G1.5 Collect real questions from autocomplete and People Also Ask

**Test** (copy-paste)
In a private window on google.com, type `{{SEED_TOPIC}}` slowly and note the suggestions. Then try `{{SEED_TOPIC}} a`, `{{SEED_TOPIC}} b` and so on, plus `how {{SEED_TOPIC}}`, `why {{SEED_TOPIC}}`, `can {{SEED_TOPIC}}`, `{{SEED_TOPIC}} vs`. Search the seed and open three **People also ask** boxes, noting the new questions that appear.

**Pass if** the sheet has at least one question list per cluster, each row marked `source = autocomplete` or `source = PAA` with the date checked.

**Impact** High

**Fix**
1. Use this prefix list for autocomplete:
   ```
   how {{SEED}} / how to {{SEED}} / why {{SEED}} / what is {{SEED}}
   can {{SEED}} / does {{SEED}} / is {{SEED}} / {{SEED}} vs
   {{SEED}} for {{AUDIENCE}} / {{SEED}} near / {{SEED}} cost
   best {{SEED}} / {{SEED}} without / {{SEED}} not working
   ```
2. Repeat on bing.com; its suggestions are often different.
3. For People Also Ask, open a question; new ones usually load below it. Copy the question text exactly, not the answers.
4. Group the questions into the clusters from G1.4. A question that has its own distinct results page can get its own page; most questions belong as an H2 or FAQ section on an existing page (rule of thumb).
5. Answer each question in the first one or two sentences under its heading, then add detail. Short, direct answers are easier for search features and AI assistants to quote.

**Confirm** Each brief (G1.8) lists the questions it will answer, and the published page has a heading for each.

**Source**
- https://support.google.com/websearch/answer/7368877
- https://developers.google.com/search/docs/fundamentals/creating-helpful-content

### G1.6 Use the words your customers use

**Test** (copy-paste)
Search `site:reddit.com {{TOPIC}}` and `{{TOPIC}} forum` on Google. Open YouTube, search `{{TOPIC}}`, open the three most-viewed relevant videos and read the top comments. Read the last {{N}} support emails, chats or sales-call notes if the owner can share them.

**Pass if** the sheet has a `customer_words` tab with real phrases, each with its source link or source type, and at least one phrase per cluster that differs from the "industry" term.

**Impact** High

**Fix**
1. Copy phrases word for word. Look for: problems in their own words, the terms they use for your product type, objections, comparisons they make and questions that keep coming back.
2. Record them:
   ```
   phrase: "{{EXACT_PHRASE}}"
   source: reddit | forum | youtube comment | support ticket | review | sales call
   link_or_ref: {{URL_OR_TICKET_ID}}
   cluster: {{CLUSTER}}
   use_as: heading | primary query candidate | FAQ | objection to answer
   ```
3. Check each strong phrase in Search Console (G1.1) and autocomplete (G1.5). If people search it, it can become a query; if not, use it in the copy so the page feels familiar.
4. Do not copy other people's posts onto your page. Use the language and the problem, then write your own answer.
5. Remove names and personal details from anything taken from support tickets.

**Confirm** Briefs use customer phrases in headings, and the owner agrees that they sound like real customers.

**Source**
- https://developers.google.com/search/docs/fundamentals/creating-helpful-content

### G1.7 Lay out the research spreadsheet

**Test** (copy-paste)
Open the research sheet and check the header row against the layout below.

**Pass if** the sheet has every column below, one row per query, and no cell holds a made-up number.

**Impact** High

**Fix**
1. Create a sheet named `{{SITE}} research {{DATE}}` with these columns:
   ```
   A query
   B source              (GSC | autocomplete | PAA | Bing KW | Trends | Keyword Planner | customer words)
   C clicks_90d          (GSC only, else blank)
   D impressions_90d     (GSC only, else blank)
   E avg_position        (GSC only, else blank)
   F volume_or_range     (as reported by the tool, with tool name; else blank)
   G intent              (know | do | compare | go | mixed)
   H dominant_format     (from the live results page)
   I cluster
   J role                (pillar | supporting | FAQ on page | skip)
   K primary_or_secondary
   L target_url          (existing URL or "new: /{{SLUG}}/")
   M action              (keep | improve | merge | new | redirect | skip)
   N priority            (1-3)
   O owner
   P due_date
   Q status              (planned | briefed | drafted | published | refreshed)
   R checked_on
   S notes
   ```
2. Add tabs: `GSC raw`, `questions`, `customer_words`, `clusters`, `plan_90d`.
3. Score priority simply (rule of thumb): 1 = matches what the business sells and already has impressions or clear demand; 2 = matches the business with unclear demand; 3 = nice to have.
4. Leave a cell blank when you do not have real data. Blank is honest; a guess is not.

**Confirm** Filtering by `cluster` shows a pillar row and its supporting rows, each with an owner and a status.

**Source**
- https://support.google.com/webmasters/answer/7576553

### G1.8 Write a content brief before every new or rewritten page

**Test** (copy-paste)
Open the brief for the next page scheduled. Check that every field in the template below is filled.

**Pass if** no page is written or rewritten without a brief that names its primary query, intent, audience, the questions it answers and the first-hand experience it adds.

**Impact** High

**Fix**
1. Copy this template:
   ```
   # Brief: {{WORKING_TITLE}}
   Target URL: {{URL}}
   Primary query: {{PRIMARY_QUERY}}
   Secondary queries: {{SECONDARY_QUERIES}}
   Cluster / role: {{CLUSTER}} / pillar | supporting
   Intent (from live results, {{DATE}}): {{INTENT}}
   Format that ranks: {{FORMAT}}
   Reader: {{WHO_THEY_ARE}} who wants to {{GOAL}}
   After reading they can: {{OUTCOME}}

   Questions to answer (exact wording):
   1. {{QUESTION_1}}
   2. {{QUESTION_2}}
   3. {{QUESTION_3}}

   Customer words to use: {{PHRASES}}
   What we add that the top results do not: {{FIRST_HAND_EXPERIENCE_DATA_PHOTOS_TESTS}}
   Author and why they are qualified: {{AUTHOR}} - {{CREDENTIAL_OR_EXPERIENCE}}
   Sources to cite: {{OFFICIAL_SOURCES}}

   Title tag draft: {{TITLE}}
   Meta description draft: {{DESCRIPTION}}
   H1: {{H1}}
   Outline: {{H2_LIST}}

   Internal links IN (pages that will link here): {{URLS + ANCHOR_TEXT}}
   Internal links OUT (pages this links to): {{URLS + ANCHOR_TEXT}}
   Call to action: {{CTA}}
   Owner: {{OWNER}}  Due: {{DATE}}
   ```
2. Fill "What we add" honestly. If the answer is "nothing", do not write the page yet; find the experience, data or example first.
3. Have the subject expert review the outline before writing starts.

**Confirm** The published page matches the brief: primary query in the title and H1 in natural wording, each listed question has a heading, and the listed internal links exist.

**Source**
- https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- https://developers.google.com/search/docs/appearance/title-link

### G1.9 Build cluster structure and internal links

**Test** (copy-paste)
Open the pillar page and every supporting page in the cluster. Check: does the pillar link to each supporting page? Does each supporting page link back to the pillar? Are the links normal `<a href="...">` links with descriptive anchor text? Run this in the browser console on each page:
```
[...document.querySelectorAll('a[href]')].map(a => a.textContent.trim() + ' -> ' + a.getAttribute('href')).join('\n')
```

**Pass if** every page in the cluster can be reached from the pillar in one click, every supporting page links back to the pillar, and no anchor text is just "click here" or "read more".

**Impact** High

**Fix**
1. Use a simple URL pattern per cluster where the site allows it: `/{{CLUSTER_SLUG}}/` for the pillar and `/{{CLUSTER_SLUG}}/{{SUBTOPIC_SLUG}}/` for supporting pages. Do not move existing URLs just for this; redirects cost effort and carry risk.
2. On the pillar, add a section like:
   ```html
   <h2>{{CLUSTER_NAME}} guides</h2>
   <ul>
     <li><a href="/{{CLUSTER_SLUG}}/{{SUB_1}}/">{{DESCRIPTIVE_ANCHOR_1}}</a></li>
     <li><a href="/{{CLUSTER_SLUG}}/{{SUB_2}}/">{{DESCRIPTIVE_ANCHOR_2}}</a></li>
   </ul>
   ```
3. In each supporting page, link to the pillar early in the body, in context: `<a href="/{{CLUSTER_SLUG}}/">{{PILLAR_TOPIC_ANCHOR}}</a>`.
4. Link sideways between supporting pages only where a reader would want to go next.
5. Add the pillar to the main navigation or a hub page so it is a few clicks from the home page.
6. Use breadcrumbs that match the structure (Home > {{CLUSTER}} > {{PAGE}}).

**Confirm** The console output on each page shows the expected links. In Search Console, **Links > Internal links** shows the pillar gaining internal links after the next crawl.

**Source**
- https://developers.google.com/search/docs/crawling-indexing/links-crawlable
- https://developers.google.com/search/docs/crawling-indexing/url-structure
- https://developers.google.com/search/docs/specialty/ecommerce/help-google-understand-your-ecommerce-site-structure

### G1.10 Refresh decaying content

**Test** (copy-paste)
In Search Console: **Performance > Search results > Date > Compare > Compare last 3 months to previous period** (or the same period last year for seasonal sites). Open the **Pages** tab and sort by **Clicks difference**, lowest first.

**Pass if** the pages that lost the most clicks are listed with a cause and an action, and no page older than {{REVIEW_INTERVAL_MONTHS}} months has gone unreviewed.

**Impact** High

**Fix**
1. Before blaming the page, rule out other causes: seasonality (check Google Trends, G1.12), tracking changes, a site-wide drop, or a technical problem (see the crawl and index playbooks).
2. For each declining page, click it, open the **Queries** tab and see which queries lost clicks or position.
3. Choose an action:
   - **Update**: facts, prices, screenshots, steps or years are out of date. Fix them, and only change a visible "updated" date when the content really changed.
   - **Expand**: the current top results answer questions yours misses. Add them (G1.5).
   - **Re-angle**: intent shifted (for example the results are now videos or tools). Re-check with G1.3.
   - **Merge**: two weak pages split the topic. Merge and redirect (G1.2).
   - **Retire**: no longer useful and no traffic. Redirect to the closest relevant page, or return 404/410 if there is none.
4. Log it:
   ```
   url: {{URL}}  clicks_before: {{N}}  clicks_after: {{N}}  period: {{DATES}}
   cause: {{CAUSE}}  action: {{ACTION}}  done_on: {{DATE}}  recheck_on: {{DATE}}
   ```
5. After big changes, use **URL Inspection > Request indexing** for that URL.

**Confirm** On the `recheck_on` date, compare the same query set for the page; record the change in the log.

**Source**
- https://support.google.com/webmasters/answer/7576553
- https://developers.google.com/search/docs/fundamentals/creating-helpful-content

### G1.11 Build programmatic pages safely

**Test** (copy-paste)
If the site generates many pages from a template and data (locations, products, integrations, comparisons), open 10 random generated pages side by side. Remove the template text in your head and ask: what is left that is unique and useful on each?

**Pass if** every generated page has unique, useful data a visitor needs, it passes the quality gates below, and a pilot batch was measured before scaling.

**Impact** High

**Fix**
1. Read Google's spam policies first. **Scaled content abuse** means making many pages mainly to manipulate rankings, with little value to users, however they are produced (by people, automation or AI). Swapping a city or keyword into the same text is the classic example.
2. Only build a page type where real searchers want each variant and you have real data for each one (inventory, prices, hours, specs, reviews, local details).
3. Quality gates, applied to every page before it is published:
   ```
   [ ] Has {{MIN_UNIQUE_FIELDS}} filled data fields specific to this page (no blanks or "N/A" filler)
   [ ] Answers the searcher's task on the page itself
   [ ] Unique title, H1 and meta description
   [ ] Not a near-duplicate of another generated page
   [ ] Linked from a real hub or category page
   [ ] A human checked a sample of {{SAMPLE_SIZE}} pages from this batch
   Pages failing a gate: do not publish, or publish with noindex until fixed.
   ```
4. **Pilot before scaling**: publish {{PILOT_COUNT}} pages (for example 20 to 50, rule of thumb), wait {{PILOT_WEEKS}} weeks, then check in Search Console: are they indexed (**Indexing > Pages**), do they get impressions, do visitors engage?
5. Scale only if the pilot pages get indexed and earn impressions. If most are "Crawled - currently not indexed", improve the template and data instead of adding more pages.
6. Keep thin variants out of the index with `<meta name="robots" content="noindex">` and out of the sitemap.

**Confirm** The pilot report shows indexed count, impressions and clicks per page, and a written go or no-go decision before the next batch.

**Source**
- https://developers.google.com/search/docs/essentials/spam-policies#scaled-content
- https://developers.google.com/search/docs/fundamentals/creating-helpful-content

### G1.12 Check demand and seasonality with Google Trends and Bing

**Test** (copy-paste)
Open trends.google.com, enter `{{QUERY_A}}`, click **+ Compare**, enter `{{QUERY_B}}`, set the country and **Past 5 years**. Then in Bing Webmaster Tools, open **Keyword Research** in the left menu (menu labels can change), enter `{{SEED}}`, choose country and language, and read the related keywords.

**Pass if** each cluster's main query has a trend direction (rising, flat, falling, seasonal) and the Bing list has been checked for extra queries, both noted in the sheet with the date.

**Impact** Medium

**Fix**
1. Read Trends correctly: values run from 0 to 100 and are **relative** to the peak in the chosen time and place. They are not search counts. Compare terms in the same chart, not across charts.
2. Use Trends for three decisions:
   - **Wording**: which of two phrasings people use more in your country.
   - **Timing**: publish or refresh seasonal pages a few weeks before the usual rise (rule of thumb).
   - **Direction**: do not build a large cluster around a topic that has fallen steadily for years.
3. Check **Related queries** (Top and Rising) at the bottom of Trends for new ideas, and add them with `source = Trends`.
4. In Bing Webmaster Tools, add the site first if it is not verified (you can import from Search Console). Use **Keyword Research** for related queries and the impressions Bing reports. Record figures exactly as shown with `source = Bing KW`.
5. Treat Bing data as a useful second view of demand alongside Google's.

**Confirm** The `clusters` tab shows trend direction and peak months per cluster, and the 90-day plan (G1.15) schedules seasonal pages before their peak.

**Source**
- https://support.google.com/trends/answer/4365533
- https://www.bing.com/webmasters/help/
- https://blogs.bing.com/webmaster/

### G1.13 Write comparison and alternative pages honestly

**Test** (copy-paste)
Open each "{{BRAND}} vs {{COMPETITOR}}", "{{COMPETITOR}} alternatives" or "best {{CATEGORY}}" page. For every claim about a competitor, find the source and the date it was checked.

**Pass if** every competitor claim is accurate, dated and sourced, the page says who it is written by (including that you sell one of the options), and it names cases where the competitor is the better choice.

**Impact** Medium

**Fix**
1. Only build these pages where the live results show "compare" intent (G1.3) and customers really compare these options (G1.6).
2. Use this structure:
   ```
   H1: {{PRODUCT_A}} vs {{PRODUCT_B}}: {{HONEST_ONE_LINE_SUMMARY}}
   Who wrote this: {{AUTHOR}}, {{ROLE}} at {{BRAND}}. We make {{PRODUCT_A}}.
   Last checked: {{DATE}}
   Quick answer: choose {{A}} if {{CASE}}; choose {{B}} if {{CASE}}.
   Comparison table: {{FEATURE}} | {{A_VALUE}} | {{B_VALUE}} | source + date
   How we tested: {{METHOD}}
   Where {{B}} is better: {{HONEST_POINTS}}
   Where {{A}} is better: {{POINTS}}
   Pricing (as listed on {{DATE}}): {{LINKS_TO_OFFICIAL_PRICING}}
   ```
3. Link to the competitor's own pages for prices and features. Plain links are fine; editorial links do not need `nofollow`.
4. Re-check competitor facts every {{REVIEW_INTERVAL_MONTHS}} months and update the "Last checked" date only when you actually check.
5. Do not use competitor trademarks in a misleading way, invent reviews or show fake ratings.

**Confirm** A reviewer who did not write the page can verify every claim from the linked sources in under {{MINUTES}} minutes.

**Source**
- https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- https://developers.google.com/search/docs/specialty/ecommerce/write-high-quality-reviews

### G1.14 Earn links white-hat and label them correctly

**Test** (copy-paste)
In Search Console, open **Links** and read **Top linking sites** and **Top linked pages** under External links. On your own site, run this in the browser console on a page with sponsored or user content:
```
[...document.querySelectorAll('a[href^="http"]')].filter(a => !a.href.includes(location.hostname)).map(a => (a.rel || '(no rel)') + ' -> ' + a.href).join('\n')
```

**Pass if** no links were bought or swapped for ranking, paid or affiliate outbound links carry `rel="sponsored"`, user-submitted links carry `rel="ugc"`, and there is a written plan for earning links.

**Impact** Medium

**Fix**
1. Label outbound links on your own site:
   ```html
   <a href="{{URL}}" rel="sponsored">{{ANCHOR}}</a>   <!-- paid, affiliate, sponsored -->
   <a href="{{URL}}" rel="ugc">{{ANCHOR}}</a>         <!-- comments, forum posts -->
   <a href="{{URL}}" rel="nofollow">{{ANCHOR}}</a>    <!-- you do not want to vouch for it -->
   ```
   You can combine values, for example `rel="ugc nofollow"`.
2. Never buy links that pass ranking credit, run excessive link exchanges or use automated link programs. These break Google's link spam policy.
3. Earn links with things people want to cite (rule of thumb on what works):
   - original data or a survey you ran: `{{DATASET_NAME}}`, with method and date,
   - a free tool, calculator or template,
   - expert answers to journalists' requests on topics you know,
   - partner, supplier, association and event pages where you have a real relationship,
   - fixing broken links: tell a site owner about a dead link and offer your page if it truly replaces it.
4. Digital PR pitch template (the owner sends it; do not send on their behalf without approval):
   ```
   Subject: {{ONE_LINE_FINDING}}
   Hi {{NAME}},
   We {{WHAT_YOU_DID}} ({{SAMPLE_SIZE_OR_METHOD}}, {{DATE}}). The main finding: {{FINDING}}.
   Full data and charts, free to use with credit: {{URL}}
   {{AUTHOR}} can comment: {{CONTACT}}
   ```
5. If a guest post or sponsored placement links to you, ask for `rel="sponsored"` on that link.

**Confirm** The console list shows the correct `rel` value on every paid and user link, and **Links > Top linking sites** grows over the quarter with relevant sites.

**Source**
- https://developers.google.com/search/docs/crawling-indexing/qualify-outbound-links
- https://developers.google.com/search/docs/crawling-indexing/links-crawlable
- https://developers.google.com/search/docs/essentials/spam-policies#link-spam

### G1.15 Build a 90-day plan

**Test** (copy-paste)
Open the `plan_90d` tab. Check that every week has an owner, a task and a KPI, and that the KPIs can be read from a real tool.

**Pass if** there is a 13-week plan with one named owner per task, a measurable KPI per task and a review date every 4 weeks.

**Impact** Medium

**Fix**
1. Copy and fill this table. Order work by the impact in the audit, then by priority in the sheet (G1.7).
   ```
   | Week | Owner     | Task                                                    | KPI (where to read it)                              |
   |------|-----------|---------------------------------------------------------|-----------------------------------------------------|
   | 1    | {{OWNER}} | Fix Critical items from the audit                       | Critical items closed: {{N}}/{{TOTAL}}              |
   | 2    | {{OWNER}} | GSC export, quick-win list, keyword-to-URL map (G1.1-2) | Sheet complete, {{N}} quick wins chosen             |
   | 3    | {{OWNER}} | Improve quick-win pages 1-{{N}}                         | GSC avg position for those queries (baseline {{X}}) |
   | 4    | {{OWNER}} | Rewrite titles on low-CTR pages                         | GSC CTR for those pages (baseline {{X}})            |
   | 5    | {{OWNER}} | Cluster 1: briefs for pillar + {{N}} supporting pages   | Briefs approved: {{N}}                              |
   | 6    | {{OWNER}} | Cluster 1: publish pillar, add internal links           | Pillar indexed (URL Inspection)                     |
   | 7    | {{OWNER}} | Cluster 1: publish supporting pages                     | Pages indexed: {{N}}/{{TOTAL}}                      |
   | 8    | {{OWNER}} | Review: compare weeks 1-7 vs baseline                   | GSC clicks and impressions vs baseline              |
   | 9    | {{OWNER}} | Refresh top {{N}} decaying pages (G1.10)                | Clicks on refreshed pages vs before                 |
   | 10   | {{OWNER}} | Link-earning asset: {{ASSET}}                           | Asset published; pitches sent by owner: {{N}}       |
   | 11   | {{OWNER}} | Cluster 2 briefs, or programmatic pilot (G1.11)         | Briefs approved / pilot pages indexed               |
   | 12   | {{OWNER}} | Cluster 2 publishing                                    | Pages indexed: {{N}}/{{TOTAL}}                      |
   | 13   | {{OWNER}} | Quarter review and next plan                            | Clicks, impressions, leads vs baseline              |
   ```
2. Record a baseline in week 1: GSC clicks and impressions for the last 3 months, conversions from analytics, and indexed pages.
3. Plan for capacity you actually have: if the owner has {{HOURS_PER_WEEK}} hours a week, plan only that much.
4. Expect delay. Search changes often take weeks to show (rule of thumb), so judge content by the week 8 and week 13 reviews, not day by day.

**Confirm** At each 4-week review, every row is marked done, moved or dropped, with the KPI value written next to it.

**Source**
- https://support.google.com/webmasters/answer/7576553
- https://developers.google.com/search/docs/fundamentals/seo-starter-guide

### G1.16 Use Keyword Planner only if an Ads account exists

**Test** (copy-paste)
Ask the owner: "Do you have a Google Ads account you are happy to use?" If yes, in Google Ads open **Tools > Planning > Keyword Planner > Discover new keywords**, enter `{{SEED}}` or the site URL, and set location and language. (Menu labels can change between Ads interface versions.)

**Pass if** Keyword Planner data, when used, is labelled `source = Keyword Planner` with the date and whether it showed exact figures or ranges; when no Ads account exists, the plan relies on G1.1 to G1.12 and does not invent volumes.

**Impact** Low

**Fix**
1. Keyword Planner is free to open but needs a Google Ads account. Do not create an Ads account, add billing or start a campaign for the owner; ask first, and the owner sets it up.
2. Accounts without much ad spend may see broad volume **ranges** instead of exact figures. Copy the range as shown.
3. Use Keyword Planner for **relative** demand and for new phrasing ideas, not as a traffic promise. Its numbers are built for advertising.
4. **Forecasts** and bid figures are about ads. Do not present them as organic traffic estimates.
5. Export the ideas (**Download keyword ideas**) and add them to the sheet; cluster and check intent like any other query (G1.3, G1.4).

**Confirm** The sheet's `volume_or_range` column shows Keyword Planner figures only on rows marked with that source, exactly as the tool displayed them.

**Source**
- https://support.google.com/google-ads/answer/7337243

## Owner-friendly explanations

- **Search Console queries (G1.1):** Google tells you, for free, which searches already show your site and how often people click. This is the best starting point because it is about your own site, not guesses.
- **The 1,000-row limit:** The Search Console screen and its download stop at 1,000 rows. Your totals are still correct. Bigger sites can get more rows by filtering by folder or with Google's other export options.
- **One main search per page (G1.2):** If two of your pages chase the same search, they compete with each other and both can do worse. Give each page one clear job.
- **Intent (G1.3):** The same words can mean "teach me", "sell me", "help me choose" or "take me there". The current top results show which one Google thinks people mean, so we match that.
- **Topic clusters (G1.4, G1.9):** One main guide page on a topic, with smaller pages on its parts, all linked together. It helps visitors find their way and helps search engines understand what you cover.
- **Customer words (G1.6):** People search in their own words, not industry terms. Pages that use their words feel familiar and match more searches.
- **Content briefs (G1.8):** A one-page plan for each article, so the writer knows the search it targets, the questions to answer and what makes it better than what already exists.
- **Content refresh (G1.10):** Pages slowly lose visits as facts go out of date and competitors improve. Updating a page that already ranks is often faster than writing a new one.
- **Programmatic pages (G1.11):** Making many pages from a template can work, but Google treats mass-produced low-value pages as spam. We test a small batch first and only grow what proves useful.
- **Comparison pages (G1.13):** Honest comparisons that admit when a rival is better build trust with readers. Misleading ones lose it quickly.
- **Links (G1.14):** Links from other sites act like recommendations. Buying them breaks Google's rules; earning them with useful data, tools and real relationships is safe.
- **Google Trends (G1.12):** Shows whether interest is rising, falling or seasonal. The numbers are a 0 to 100 scale, not the number of searches.
- **Keyword Planner (G1.16):** Google's advertising tool. It needs an Ads account and often shows ranges, so we treat it as a rough guide.
- **90-day plan (G1.15):** A week-by-week list of who does what and how we measure it. Search results take weeks to react, so we review every four weeks rather than every day.

## Sources (checked 2026-12-12)

- Google Search Central, SEO Starter Guide: https://developers.google.com/search/docs/fundamentals/seo-starter-guide
- Google Search Central, Creating helpful, reliable, people-first content: https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- Google Search Central, Spam policies (scaled content abuse; link spam): https://developers.google.com/search/docs/essentials/spam-policies
- Google Search Central, Link best practices: https://developers.google.com/search/docs/crawling-indexing/links-crawlable
- Google Search Central, Qualify your outbound links: https://developers.google.com/search/docs/crawling-indexing/qualify-outbound-links
- Google Search Central, URL structure best practices: https://developers.google.com/search/docs/crawling-indexing/url-structure
- Google Search Central, Help Google understand your ecommerce site structure: https://developers.google.com/search/docs/specialty/ecommerce/help-google-understand-your-ecommerce-site-structure
- Google Search Central, Redirects and Google Search: https://developers.google.com/search/docs/crawling-indexing/301-redirects
- Google Search Central, Title links: https://developers.google.com/search/docs/appearance/title-link
- Google Search Central, Write high quality reviews: https://developers.google.com/search/docs/specialty/ecommerce/write-high-quality-reviews
- Search Console Help, Performance report (Search results): https://support.google.com/webmasters/answer/7576553
- Search Central Blog, A deep dive into Search Console performance data filtering and limits: https://developers.google.com/search/blog/2022/10/performance-data-deep-dive
- Search Console Help, Export data directly from a Search Console report: https://support.google.com/webmasters/answer/12919797
- Search Console Help, About bulk data export to BigQuery: https://support.google.com/webmasters/answer/12918484
- Google Search Help, How Google autocomplete predictions work: https://support.google.com/websearch/answer/7368877
- Google Trends Help, FAQ about Google Trends data: https://support.google.com/trends/answer/4365533
- Google Ads Help, Use Keyword Planner: https://support.google.com/google-ads/answer/7337243
- Bing Webmaster Tools Help: https://www.bing.com/webmasters/help/
- Bing Webmaster Blog (Keyword Research tool announcements): https://blogs.bing.com/webmaster/
