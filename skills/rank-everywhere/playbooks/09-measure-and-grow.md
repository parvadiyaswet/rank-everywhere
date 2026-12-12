# Playbook 09: Measure and grow (see what is working, then do more of it)

**Pillar:** Growth (not scored)

**Why this matters:** Without Search Console, Bing Webmaster Tools and analytics you are guessing: you cannot see which searches find you, which pages AI assistants cite, or why traffic fell. These free tools turn guessing into a short monthly routine that tells you what to fix and what to write next.

This pillar is not scored in the audit because it measures results rather than the site itself. Run it after the scored pillars, and set it up as early as possible: most reports only start collecting data from the day you connect.

Placeholders: `{{DOMAIN}}` (example.com, no https), `{{URL}}` (full page URL), `{{GA4_ID}}` (G-XXXXXXX), `{{INDEXNOW_KEY}}` (your key), `{{BRAND}}`.

Account safety: only the site owner (or someone they grant access to) should sign in to these tools. Never type the owner's passwords for them; ask them to sign in and then add you as a user with the least access needed.

## Plays

### G2.1 Verify the whole domain in Google Search Console

**Test** (copy-paste) Check for a Google verification record in DNS:

macOS/Linux:
```bash
dig +short TXT {{DOMAIN}} | grep -i google-site-verification
```
Windows PowerShell:
```powershell
Resolve-DnsName -Type TXT {{DOMAIN}} | Select-Object -ExpandProperty Strings | Select-String google-site-verification
```
Then open https://search.google.com/search-console and look at the property picker: is there a property shown as `{{DOMAIN}}` (a Domain property, no `https://` in front)?

**Pass if** a Domain property exists and is verified, so every subdomain and both http and https are covered in one place.

**Impact** Critical

**Fix**
1. Go to https://search.google.com/search-console > property picker > **Add property** > **Domain** > type `{{DOMAIN}}` > **Continue**.
2. Copy the TXT record Google shows (it starts with `google-site-verification=`).
3. At the DNS host (registrar, Cloudflare and similar), add a TXT record: name/host `@` (or blank, depending on the provider), value = the copied text. Save.
4. Back in Search Console click **Verify**. DNS changes can take time to show; if it fails, wait and retry.
5. Leave the TXT record in place permanently; removing it can remove verification.
6. Add the people who need access under **Settings > Users and permissions**, with "Restricted" unless they need more.

**Confirm** The test command prints the record, and Search Console shows the Domain property with data starting to appear (allow a few days).

**Source** https://support.google.com/webmasters/answer/34592

### G2.2 Submit the sitemap and read Page indexing

**Test** (copy-paste)

macOS/Linux:
```bash
curl -s -o /dev/null -w "%{http_code} %{content_type}\n" "https://{{DOMAIN}}/sitemap.xml"
curl -s "https://{{DOMAIN}}/robots.txt" | grep -i '^sitemap:'
```
Windows PowerShell:
```powershell
curl.exe -s -o NUL -w "%{http_code} %{content_type}" "https://{{DOMAIN}}/sitemap.xml"
curl.exe -s "https://{{DOMAIN}}/robots.txt" | Select-String -Pattern '^sitemap:'
```
Then in Search Console: **Indexing > Sitemaps** (status) and **Indexing > Pages** (reasons pages are not indexed).

**Pass if** the sitemap returns 200 as XML, is listed in robots.txt, shows "Success" in Search Console, and the pages you care about are in the "Indexed" count.

**Impact** High

**Fix**
1. In Search Console go to **Indexing > Sitemaps** > enter `sitemap.xml` (or your sitemap path) > **Submit**.
2. Add `Sitemap: https://{{DOMAIN}}/sitemap.xml` to robots.txt.
3. In **Indexing > Pages**, open each "Why pages aren't indexed" reason. Fix the ones that are mistakes (accidental `noindex`, robots.txt blocks, redirect loops, server errors). Many reasons are normal, such as duplicates with a proper canonical.
4. Use **URL inspection** (search bar at the top) on a key page > **Test live URL** to check it can be indexed, then **Request indexing** for important new or fixed pages.
5. Keep `<lastmod>` in the sitemap accurate; Google uses it only when it is consistently correct.

**Confirm** Sitemaps report shows "Success" and the discovered URL count; the indexed count trends up over the following weeks for pages you fixed.

**Source** https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap ; https://support.google.com/webmasters/answer/7440203

### G2.3 Check Manual actions and Security issues

**Test** (copy-paste) In Search Console open **Security & Manual Actions > Manual actions**, then **Security & Manual Actions > Security issues**.

**Pass if** both say "No issues detected".

**Impact** High (Critical if an issue is listed)

**Fix**
1. Read the issue description and the "Learn more" link for the exact policy.
2. Fix the problem on every affected page, not just examples (for spam issues see playbook 04, plays T1.5 to T1.7).
3. For hacked content, clean the site, close the hole (update CMS, plugins, passwords handled by the owner), then check again.
4. Click **Request review** and explain what was wrong, what you fixed, and how you will prevent it. Be specific and honest.

**Confirm** The report returns to "No issues detected" after review (this can take days to weeks). Search Console also emails verified owners.

**Source** https://support.google.com/webmasters/answer/9044175 ; https://support.google.com/webmasters/answer/9044101

### G2.4 Install Google Analytics 4 correctly

**Test** (copy-paste)

macOS/Linux:
```bash
curl -sL "https://{{DOMAIN}}/" | grep -Eo 'G-[A-Z0-9]{6,12}|GTM-[A-Z0-9]{4,10}' | sort -u
```
Windows PowerShell:
```powershell
curl.exe -sL "https://{{DOMAIN}}/" | Select-String -Pattern 'G-[A-Z0-9]{6,12}|GTM-[A-Z0-9]{4,10}' -AllMatches | ForEach-Object { $_.Matches.Value } | Sort-Object -Unique
```
If nothing prints, the tag may be loaded by a consent tool or script: open the site, then GA4 > **Reports > Realtime** and look for your own visit.

**Pass if** exactly one GA4 measurement ID (or one Tag Manager container that loads it) is on every page, and your test visit appears in Realtime.

**Impact** High

**Fix**
1. In GA4: **Admin > Data collection and modification > Data streams > Web** > copy the Measurement ID (`G-...`). Create a property and stream first if none exists.
2. Install via the CMS's Google integration, via Google Tag Manager, or by pasting the Google tag in `<head>` on every page:
   ```html
   <script async src="https://www.googletagmanager.com/gtag/js?id={{GA4_ID}}"></script>
   <script>
     window.dataLayer = window.dataLayer || [];
     function gtag(){dataLayer.push(arguments);}
     gtag('js', new Date());
     gtag('config', '{{GA4_ID}}');
   </script>
   ```
3. Remove duplicate tags (two IDs, or the same ID loaded twice) to avoid double counting.
4. If the site uses a consent banner, make sure the tag respects it; numbers will then reflect consented visits only.
5. Link GA4 to Search Console: GA4 **Admin > Product links > Search Console links > Link**.

**Confirm** Realtime shows your visit within a minute or two; the test prints one ID.

**Source** https://support.google.com/analytics/answer/9304153 ; https://support.google.com/analytics/answer/10737381

### G2.5 Track visits from AI assistants in GA4

**Test** (copy-paste) GA4 > **Reports > Acquisition > Traffic acquisition** > set the table dimension to **Session default channel group**. Look for an **AI Assistant** row. Then switch the dimension to **Session source / medium** and search the table for `chatgpt`, `perplexity`, `claude`, `gemini`, `copilot`.

**Pass if** AI-assistant visits are visible as their own row (native channel or your custom channel), not hidden inside Referral.

**Impact** High

**Fix**
1. Know what GA4 already does: since 2026, GA4's default channel group includes an **AI Assistant** channel. When the referrer matches Google's list of AI assistants (examples Google gives: ChatGPT, Gemini, Deepseek, Copilot, Grok), GA4 sets medium to `ai-assistant`. It does not include Google's own AI Overviews or AI Mode; those clicks arrive as Google organic search (see G2.13 for those).
2. If you want control over which sources count, add a custom channel group (applies to past data too): **Admin > Data display > Channel groups > Create new channel group** > name it `Default + AI` > **Add new channel** > name `AI referrals` > **Add condition group** > dimension **Source** > **matches regex** > paste:
   ```text
   ^(.*\.)?(chatgpt\.com|openai\.com|perplexity\.ai|claude\.ai|gemini\.google\.com|copilot\.microsoft\.com|copilot\.com|deepseek\.com|grok\.com|meta\.ai|mistral\.ai|you\.com|phind\.com|poe\.com)$
   ```
   > **Save channel** > **Reorder** and drag `AI referrals` above **Referral** (traffic goes to the first channel it matches) > **Apply** > **Save group**.
3. Why this regex: GA4 regex conditions are full match, so a plain `perplexity` would not match `www.perplexity.ai`. The `^(.*\.)?` part allows any subdomain (www., chat.), and the `$` stops lookalike domains such as `chatgpt.com.example.net`.
4. Review the list every few months (rule of thumb): AI products launch and change domains. Add new ones you see in **Session source**.
5. Many AI apps send no referrer, so some AI visits will still show as Direct. Treat the AI number as a floor, not a total.

**Confirm** In Traffic acquisition, pick your custom group in the dimension menu (it appears next to the default group) and see an `AI referrals` row; spot-check that its sources are all AI tools.

**Source** https://support.google.com/analytics/answer/9756891 ; https://support.google.com/analytics/answer/13051316 ; https://support.google.com/analytics/answer/1034324

### G2.6 Add the site to Bing Webmaster Tools by importing from Search Console

**Test** (copy-paste) Open https://www.bing.com/webmasters and look for `{{DOMAIN}}` in the site list.

**Pass if** the site is listed and verified, with the sitemap showing "Success".

**Impact** High

**Fix**
1. Ask the owner to sign in at https://www.bing.com/webmasters (Microsoft, Google or Facebook account).
2. Choose **Import from GSC** > allow access > select the sites > **Import**. Verified Search Console sites and their sitemaps come across without extra DNS work.
3. If import is not possible, use **Add your site manually** and verify with a DNS CNAME, XML file or meta tag.
4. Open **Sitemaps** and confirm the sitemap is there; add it if not.
5. Bing data also feeds other search and AI products that use Bing's index, so this one step reaches more than bing.com (rule of thumb: worth 10 minutes for any site).

**Confirm** The site dashboard shows data after about a day or two.

**Source** https://blogs.bing.com/webmaster/september-2019/Import-sites-from-Search-Console-to-Bing-Webmaster-Tools ; https://www.bing.com/webmasters/help/

### G2.7 Read the Search Console Performance report the useful way

**Test** (copy-paste) Search Console > **Performance > Search results**. Turn on all four metrics (Total clicks, Total impressions, Average CTR, Average position). Set **Date > Compare > Last 3 months vs Previous period**, then open the **Queries** and **Pages** tabs and sort by the "Difference" column.

**Pass if** you can name the top 5 queries and pages, and which ones grew or fell most, with the reason written down.

**Impact** High

**Fix**
1. Know the basics: data is usually about two days behind; up to 16 months are stored; tables show up to 1,000 rows; some rare queries are hidden for privacy, so table totals can be lower than chart totals.
2. Separate branded from non-branded: **+ Add filter > Query > Custom (regex)** > `{{BRAND}}|{{BRAND_MISSPELLING}}` (use "Doesn't match regex" for non-branded).
3. Check **Search type** at the top (Web, Image, Video, News) when a page gets image or video traffic.
4. Use **Search appearance** to see results with rich features.
5. Write three lines in the project notes each month: what grew, what fell, what you think caused it.

**Confirm** The monthly note exists with numbers and dates.

**Source** https://support.google.com/webmasters/answer/7576553

### G2.8 Diagnose a traffic drop with a decision tree

**Test** (copy-paste) Search Console > **Performance > Search results** > **Date > Compare** the drop period with the same length before it, and with the same period last year. Then walk the tree below.

**Pass if** the drop is explained by one branch below and there is a written action.

**Impact** High

**Fix** Walk these in order and stop at the first "yes":
1. **Is it real?** Did GA4 fall but Search Console clicks did not? Then it is a tracking problem (tag removed, consent banner change, duplicate property). Fix tracking (G2.4).
2. **Is it seasonal?** Is last year's same period similarly low? Then it is demand, not you. Note it and move on.
3. **Is there a manual action or security issue?** Check G2.3. If yes, fix and request review.
4. **Did a release break something?** Did the drop start on a deploy, migration, CMS update or redesign date? Check **Indexing > Pages** for a jump in "Excluded by noindex", "Blocked by robots.txt", "Not found (404)", redirect errors or server errors. Use **URL inspection** on a fallen page. Roll back or fix.
5. **Is it the whole site or a few pages?** Compare on the **Pages** tab.
   - **Whole site, gradual, starting near a Google update date** (see https://status.search.google.com/): it is likely a ranking-system reassessment. Do not panic-edit. Review content quality across the site with `03-page-content.md` and `04-trust.md`, improve or remove weak pages, and expect any recovery to take time, often until later updates.
   - **A few pages or topics:** go to step 6.
6. **Impressions steady, clicks down?** The page still shows but fewer people click: check whether the search results page changed (AI Overviews, more ads, new features), whether your title or snippet changed, and the Generative AI report (G2.13). Improve titles and descriptions; make the page the best source to cite.
7. **Impressions and position down for specific pages?** Search the main queries yourself: newer, more complete or more trusted pages now outrank you. Update the content with real new information, fix dates honestly, and strengthen trust signals.
8. **Only branded queries down?** Fewer people are searching your name; this is a marketing or reputation question, not SEO.

**Confirm** Re-check the compared period 4 and 8 weeks after the fix; write the outcome in the project notes.

**Source** https://developers.google.com/search/docs/monitor-debug/debugging-search-traffic-drops ; https://status.search.google.com/ ; https://developers.google.com/search/docs/appearance/ranking-systems-guide

### G2.9 Run a monthly 30-minute review

**Test** (copy-paste) Open the project notes. Is there a dated entry for each of the last 3 months?

**Pass if** yes, and each entry has numbers plus at least one action.

**Impact** High

**Fix** Copy this checklist into the project notes on the first working day of each month:
```text
Monthly review {{YYYY-MM}} (30 minutes)
[ ] 3 min  Search Console > Security & Manual Actions: both "No issues"?          ___
[ ] 4 min  Indexing > Pages: indexed count vs last month; any new error reason?     ___
[ ] 6 min  Performance > Search results, last 28 days vs previous:
           clicks ___ (±__%)  impressions ___  CTR ___  avg position ___
           top riser page ___  top faller page ___
[ ] 3 min  Generative AI report: impressions ___ clicks ___ top page ___
[ ] 3 min  Bing Webmaster Tools: clicks ___ ; AI Performance citations ___
[ ] 4 min  GA4 Traffic acquisition: Organic ___  AI Assistant/AI referrals ___
           key events (leads/sales) from search ___
[ ] 2 min  Google Business Profile (local only): calls ___ directions ___ new reviews ___ replied? ___
[ ] 5 min  Pick next actions: 1 page to improve ___ ; 1 new page to write ___ ; 1 fix ___
```
Keep the same day each month so periods compare cleanly.

**Confirm** Three consecutive months logged; actions from last month marked done or carried over.

**Source** https://support.google.com/webmasters/answer/7576553 ; https://support.google.com/analytics/answer/9756891

### G2.10 Turn search data into the next pages to improve or write

**Test** (copy-paste) Search Console > **Performance > Search results** > last 3 months > **Queries** tab > **+ Add filter > Position** > "Greater than" `7` (and if available, sort by Impressions). Also add a filter **Query > Custom (regex)** > `^(how|what|why|when|which|who|can|does|is|are|should)\b` to find questions.

**Pass if** you have a short list of (a) pages to improve and (b) new pages to write, each linked to real queries.

**Impact** High

**Fix**
1. **Improve what is close:** queries where a page sits around positions 8 to 20 with good impressions are often the quickest wins (rule of thumb). Open the page ranking for each, answer the query clearly near the top, add missing detail, and link to it from related pages.
2. **Fix low CTR:** high impressions, CTR well below your site average at a similar position: rewrite the title and meta description to match what searchers want.
3. **Write what is missing:** question queries with impressions but no page that really answers them: plan one focused page per distinct need. Do not make near-duplicate pages per keyword variation (see T1.5).
4. **Group by intent:** put queries into a sheet with columns `query, impressions, clicks, position, current page, intent, action`.
5. After publishing or updating, request indexing in URL inspection and note the date.

**Confirm** In 4 to 8 weeks compare the same queries: position, clicks and CTR for the changed pages.

**Source** https://support.google.com/webmasters/answer/7576553 ; https://developers.google.com/search/docs/fundamentals/creating-helpful-content

### G2.11 Claim and complete the Google Business Profile (local businesses)

**Test** (copy-paste) Search Google for `{{BRAND}} {{CITY}}`. Is there a profile panel? Does it show "Own this business?" (unclaimed) or the owner's management tools when the owner is signed in?

**Pass if** the profile is claimed and verified by the owner, the name matches the real-world business name, and hours, category, phone, website and address (or service area) are correct.

**Impact** High (for businesses that serve customers in person or in an area; skip for online-only)

**Fix**
1. The owner goes to https://business.google.com > adds or claims the business > follows the verification method Google offers (it varies by business).
2. Use the exact real-world business name, no added keywords or locations. Pick the most specific primary category.
3. Service-area businesses that do not serve customers at their address should hide the address and set a service area.
4. Add hours (including holiday hours), website URL, phone, photos of the real premises and work, and products or services.
5. Keep name, address and phone identical to the website contact page (T1.8).

**Confirm** The profile shows as verified in the owner's dashboard, and the public panel shows correct details.

**Source** https://support.google.com/business/answer/2911778 ; https://support.google.com/business/answer/7107242 ; https://support.google.com/business/answer/3038177

### G2.12 Get and answer reviews within the rules

**Test** (copy-paste) Open the Business Profile reviews. Count: reviews in the last 90 days, share with an owner reply, and check how the business asks for reviews (email, receipt, sign).

**Pass if** the business asks all customers the same way, offers nothing in exchange, and replies to most reviews, including negative ones.

**Impact** High (for local businesses)

**Fix**
1. Get the review link: in the Business Profile tools choose **Get more reviews** and copy the link or QR code.
2. Send it to every customer after the job, not only happy ones. Google's policy forbids selectively asking for positive reviews, discouraging negative ones, and offering incentives for reviews. Staff must not review their own business.
3. Copy-paste request:
   ```text
   Thanks for choosing {{BRAND}}. If you have a minute, we'd value an honest review of your experience: {{REVIEW_LINK}}
   ```
4. Reply to reviews politely and specifically. For complaints, apologize where right, state the fix, and offer a direct contact. Never reveal customer details.
5. Report reviews that break Google's policies (spam, off-topic, conflict of interest) through the profile, rather than arguing.
6. The same honesty rules apply under the FTC consumer reviews rule (see T1.4).

**Confirm** Next month's review count rises steadily and the reply rate is high.

**Source** https://support.google.com/business/answer/3474122 ; https://support.google.com/contributionpolicy/answer/7400114 ; https://www.ftc.gov/business-guidance/resources/consumer-reviews-testimonials-rule-questions-answers

### G2.13 Read the Search Console Generative AI report

**Test** (copy-paste) Open https://search.google.com/search-console/performance/search-analytics/ai (choose your property), or in Search Console go to the **Performance** section and open **Generative AI**.

**Pass if** you know how many impressions and clicks the site got from AI Overviews and AI Mode last month, and which pages earned them.

**Impact** Medium

**Fix**
1. Know what it covers: impressions, clicks and CTR for links to your site shown in Google's generative AI features in Search (AI Overviews and AI Mode together). It does not cover the Gemini app or other Google products.
2. Know how it counts: in the chart, several links from your site in one AI answer count as one impression; filtering by URL switches to page-level counting.
3. Use the **Pages** tab to find pages that AI features already link to. Keep those accurate and current; they are your most cited assets.
4. Compare with the main Performance report: pages with strong search impressions but no generative AI impressions are candidates for clearer, quotable answers and better sourcing (rule of thumb).
5. If the report is missing, the property may have too few AI impressions yet; check back later.

**Confirm** The monthly review (G2.9) records AI impressions and clicks and the top cited page.

**Source** https://support.google.com/webmasters/answer/16984139 ; https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports

### G2.14 Read Bing's AI Performance report

**Test** (copy-paste) Bing Webmaster Tools > select the site > open **AI Performance** in the left menu.

**Pass if** you know total citations, the most cited pages, and the top grounding queries for the last month.

**Impact** Medium

**Fix**
1. Know what it shows: how often your pages are cited as sources in Microsoft Copilot, AI summaries in Bing, and some partner experiences; average cited pages; page-level citations; and a sample of grounding queries (the phrases the AI used to retrieve your content). Newer views add intents, topics and citation share. It shows citations, not clicks.
2. Export or copy the top grounding queries into the content sheet from G2.10.
3. For heavily cited pages: keep facts current, add dates and sources, and make sure the key answer is stated plainly.
4. For important pages with no citations: check they are indexed in Bing (**URL Inspection**) and submit changes via IndexNow (G2.15).

**Confirm** Citations and cited pages trend in the monthly note.

**Source** https://blogs.bing.com/webmaster/February-2026/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview ; https://blogs.bing.com/search/June-2026/New-AI-Visibility-Insights-in-Bing-Webmaster-Tools-Intents-Topics-Citation-Share-Compare

### G2.15 Set up IndexNow for Bing and other participating engines

**Test** (copy-paste)

macOS/Linux:
```bash
curl -s -w "\n%{http_code}\n" "https://{{DOMAIN}}/{{INDEXNOW_KEY}}.txt"
```
Windows PowerShell:
```powershell
curl.exe -s -w "`n%{http_code}" "https://{{DOMAIN}}/{{INDEXNOW_KEY}}.txt"
```

**Pass if** the key file returns 200 and contains exactly the key, and new or changed URLs are submitted automatically.

**Impact** Medium

**Fix**
1. Know who uses it: IndexNow is supported by Microsoft Bing, Naver, Seznam.cz, Yandex and Yep. Google does not use IndexNow; for Google, rely on sitemaps with accurate `lastmod` (G2.2).
2. Easiest: turn on IndexNow in your CMS, CDN or plugin if it offers it. Otherwise generate a key (8 to 128 characters, letters, digits and dashes) and save it as a UTF-8 text file at `https://{{DOMAIN}}/{{INDEXNOW_KEY}}.txt` containing only the key.
3. Submit one URL:
   ```bash
   curl -s -w "%{http_code}\n" "https://api.indexnow.org/indexnow?url=https%3A%2F%2F{{DOMAIN}}%2F{{PATH}}&key={{INDEXNOW_KEY}}"
   ```
   ```powershell
   curl.exe -s -w "%{http_code}" "https://api.indexnow.org/indexnow?url=https%3A%2F%2F{{DOMAIN}}%2F{{PATH}}&key={{INDEXNOW_KEY}}"
   ```
4. Submit many (up to 10,000 per request). Save as `indexnow.json`:
   ```json
   {
     "host": "{{DOMAIN}}",
     "key": "{{INDEXNOW_KEY}}",
     "keyLocation": "https://{{DOMAIN}}/{{INDEXNOW_KEY}}.txt",
     "urlList": ["https://{{DOMAIN}}/{{PATH_1}}", "https://{{DOMAIN}}/{{PATH_2}}"]
   }
   ```
   then run (same on both systems; use `curl.exe` in PowerShell):
   ```bash
   curl -s -w "%{http_code}\n" -X POST "https://api.indexnow.org/indexnow" -H "Content-Type: application/json; charset=utf-8" --data-binary "@indexnow.json"
   ```
5. Read the response: 200 or 202 = accepted; 403 = key not found or wrong; 422 = URLs do not match the host or key; 429 = submitting too often.
6. Only submit URLs that were added, changed or removed. Do not resubmit unchanged pages.

**Confirm** Bing Webmaster Tools > **IndexNow** shows received URLs; changed pages are re-crawled faster in Bing (check with URL Inspection).

**Source** https://www.indexnow.org/ ; https://www.indexnow.org/documentation

### G2.16 Turn AI grounding queries and citations into content decisions

**Test** (copy-paste) Put side by side: Bing AI Performance grounding queries (G2.14), Search Console Generative AI top pages (G2.13), and GA4 AI-assistant landing pages (GA4 **Traffic acquisition**, filter channel to AI, secondary dimension **Landing page + query string**).

**Pass if** you have a list of topics where AI tools already lean on you and topics where you are absent, with one action each.

**Impact** Medium

**Fix**
1. **Topics where you are cited:** protect them. Update facts and dates, keep a clear one-paragraph answer near the top, cite primary sources, add first-hand evidence (T1.12, T1.13).
2. **Grounding queries with no strong page:** write or expand a page that directly answers the question, with named author and sources.
3. **AI-assistant landing pages with high exits:** check that the page delivers what the AI summary promised; add the next step (contact, product, related guide).
4. Do not write pages aimed at a single AI phrasing; group similar queries into one helpful page (rule of thumb).

**Confirm** Next month, citations or AI impressions rise for the updated pages; log it in the monthly note.

**Source** https://blogs.bing.com/webmaster/February-2026/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview ; https://support.google.com/webmasters/answer/16984139 ; https://support.google.com/analytics/answer/9756891

### G2.17 Get past the 1,000-row limit when you need more data

**Test** (copy-paste) In Search Console Performance, click **Export** and check whether the Queries sheet has exactly 1,000 rows. If yes, you are seeing only part of the data.

**Pass if** larger sites (or anyone hitting the cap) have a way to pull complete data.

**Impact** Low

**Fix**
1. Narrow the export first: filter by page folder or country and export several times.
2. Use the Search Console API (Search Analytics query, up to 25,000 rows per request, paged with `startRow`) through Looker Studio's Search Console connector, a Sheets add-on, or a script.
3. For big sites, set up **Settings > Bulk data export** to BigQuery, which sends daily data without the row cap (it needs a Google Cloud project with billing).
4. Store a monthly export in the project folder so history survives past the 16-month window.

**Confirm** Your exported data has more than 1,000 query rows, or a saved BigQuery table updates daily.

**Source** https://support.google.com/webmasters/answer/12919192 ; https://developers.google.com/webmaster-tools/v1/searchanalytics/query ; https://support.google.com/webmasters/answer/12918484

### G2.18 Use the Insights report for a quick owner summary

**Test** (copy-paste) Search Console > open **Insights** (in the left menu or from the overview page, depending on the account). Note the date range.

**Pass if** the owner can read clicks, top content, trending queries, branded versus non-branded, and the generative AI card without help.

**Impact** Low

**Fix**
1. Show the owner the Insights report as their simple view: it summarizes clicks and impressions, grouped queries, Search generative AI features, countries, branded versus non-branded traffic and other traffic sources.
2. Use it for the quick monthly glance; use the full Performance reports (G2.7, G2.13) for decisions.
3. If it is not visible yet, Google is still rolling it out; the Performance report has the same underlying data.

**Confirm** The owner can open it on their own and read the top three numbers back to you.

**Source** https://support.google.com/webmasters/answer/16308503

## Owner-friendly explanations

- **What is Search Console?** Google's free tool that shows which searches show your site, how often people click, and whether Google has problems reading your pages. It is the only first-hand view of how Google sees you.
- **Why also Bing?** Bing powers search for Microsoft products and feeds other tools, and its AI Performance report shows when AI answers cite you. Importing from Search Console takes about 10 minutes.
- **What is GA4 for, if Search Console already shows clicks?** Search Console stops at the click. GA4 shows what visitors did next (calls, forms, sales) and counts visits from AI assistants such as ChatGPT or Perplexity.
- **Can I see traffic from Google's AI Overviews?** Partly. Search Console's Generative AI report shows impressions and clicks from AI Overviews and AI Mode together. In GA4 those clicks look like normal Google search visits.
- **What is IndexNow?** A way to tell Bing and some other search engines "this page changed" instantly. Google does not use it; for Google, a correct sitemap does that job.
- **My traffic dropped. Should I change everything?** No. First check whether tracking broke, whether it is seasonal, or whether a site change broke something. Only then look at content quality, and change things deliberately so you can see what helped.
- **How much time does this take?** About 30 minutes a month once set up, using the checklist in G2.9.

## Sources (checked 2026-12-12)

- Search Console Help, Add a website or platform property: https://support.google.com/webmasters/answer/34592
- Search Console Help, Performance report (Search results): https://support.google.com/webmasters/answer/7576553
- Search Console Help, Page indexing report: https://support.google.com/webmasters/answer/7440203
- Search Console Help, Manual actions report: https://support.google.com/webmasters/answer/9044175
- Search Console Help, Security issues report: https://support.google.com/webmasters/answer/9044101
- Search Console Help, Generative AI performance report (Search): https://support.google.com/webmasters/answer/16984139
- Google Search Central blog, Introducing Search Generative AI performance reports in Search Console (June 2026): https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports
- Search Console Help, Insights report: https://support.google.com/webmasters/answer/16308503
- Search Console Help, Export Search Console data using the Search Console API: https://support.google.com/webmasters/answer/12919192
- Search Console Help, About bulk data export to BigQuery: https://support.google.com/webmasters/answer/12918484
- Search Console API, Search Analytics query: https://developers.google.com/webmaster-tools/v1/searchanalytics/query
- Google Search Central, Build and submit a sitemap: https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
- Google Search Central, Debugging drops in Google Search traffic: https://developers.google.com/search/docs/monitor-debug/debugging-search-traffic-drops
- Google Search Central, A guide to Google Search ranking systems: https://developers.google.com/search/docs/appearance/ranking-systems-guide
- Google Search Status Dashboard: https://status.search.google.com/
- Analytics Help, Traffic-source dimensions and default channel group (includes AI Assistant): https://support.google.com/analytics/answer/9756891
- Analytics Help, Custom channel groups: https://support.google.com/analytics/answer/13051316
- Analytics Help, About regular expressions (full match by default): https://support.google.com/analytics/answer/1034324
- Analytics Help, Set up Analytics for a website: https://support.google.com/analytics/answer/9304153
- Analytics Help, Connect Search Console to Google Analytics: https://support.google.com/analytics/answer/10737381
- Bing Webmaster blog, Import sites from Search Console to Bing Webmaster Tools: https://blogs.bing.com/webmaster/september-2019/Import-sites-from-Search-Console-to-Bing-Webmaster-Tools
- Bing Webmaster blog, Introducing AI Performance in Bing Webmaster Tools Public Preview (Feb 2026): https://blogs.bing.com/webmaster/February-2026/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview
- Bing blog, New AI Visibility Insights in Bing Webmaster Tools (June 2026): https://blogs.bing.com/search/June-2026/New-AI-Visibility-Insights-in-Bing-Webmaster-Tools-Intents-Topics-Citation-Share-Compare
- IndexNow: https://www.indexnow.org/ and https://www.indexnow.org/documentation
- Google Business Profile Help, Add or claim your Business Profile: https://support.google.com/business/answer/2911778
- Google Business Profile Help, Verify your business: https://support.google.com/business/answer/7107242
- Google Business Profile Help, Guidelines for representing your business: https://support.google.com/business/answer/3038177
- Google Business Profile Help, Tips to get more reviews: https://support.google.com/business/answer/3474122
- Google Maps user-contributed content policy, Prohibited and restricted content: https://support.google.com/contributionpolicy/answer/7400114
- FTC, Consumer Reviews and Testimonials Rule Q&A: https://www.ftc.gov/business-guidance/resources/consumer-reviews-testimonials-rule-questions-answers
