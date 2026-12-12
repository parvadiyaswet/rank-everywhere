# Playbook 07: Answers

**Pillar:** Quotable

**Why this matters:** People increasingly get a direct answer (a featured snippet, an AI summary, a voice reply or a business card on the map) before they ever click. Pages and profiles that state the answer plainly, in the words people use, are the ones search engines and assistants can lift, show and credit.

How to use this playbook:

- Replace `{{SITE}}` with the site origin, `{{URL}}` with one full page address, `{{BRAND}}` with the business name and `{{COMPETITOR_URL_1}}` and so on with real competitor pages for the same question.
- The perl one-liners work on macOS and most Linux systems without installing anything. In PowerShell always type `curl.exe`, not `curl`.
- Evidence labels: (documented) means an official page says it, (research) means a published study found it, (rule of thumb) means common practice that no search engine guarantees. Featured snippet lengths and People Also Ask behaviour are not documented by Google, so every number about them here is a rule of thumb.
- Playbook 06 covers whether AI bots can read the page at all. Fix that first.

## Plays

### Q2.1 Each key page answers its main question in the first lines

**Test** (copy-paste)

Prints the first paragraph after the H1 and its word count.

macOS/Linux:

```bash
curl -s {{URL}} | perl -0777 -ne 'if (/<h1.*?<\/h1>.*?<p[^>]*>(.*?)<\/p>/is) { ($p=$1) =~ s/<[^>]+>//g; $p =~ s/\s+/ /g; print "$p\n"; @w = split(" ", $p); print scalar(@w), " words\n" }'
```

Windows PowerShell:

```powershell
$h = (curl.exe -s {{URL}}) -join " "
$p = ([regex]::Match($h, '(?is)<h1.*?</h1>.*?<p[^>]*>(.*?)</p>').Groups[1].Value -replace '<[^>]+>','' -replace '\s+',' ').Trim()
$p; "$(($p -split ' ' | Where-Object { $_ }).Count) words"
```

**Pass if** the printed paragraph answers the page's main question directly (who, what, how much, how long or yes/no), names its subject, and is roughly 25 to 70 words (the range is a rule of thumb).

**Impact** High

**Fix**

1. Write the page's main question down in the customer's words. If you cannot, the page has no clear job yet.
2. Use this answer-first template for the opening and for each main section:

   ```markdown
   # {{MAIN_QUESTION_OR_TOPIC}}

   {{SUBJECT}} {{DIRECT_ANSWER_IN_ONE_OR_TWO_SENTENCES}}. {{KEY_NUMBER_OR_CONDITION}}
   ({{SOURCE_OR_BASIS}}, {{MONTH_YEAR}}).

   {{WHY_OR_HOW_IN_TWO_TO_FOUR_SENTENCES}}

   - {{DETAIL_1}}
   - {{DETAIL_2}}
   - {{DETAIL_3}}

   [{{NEXT_STEP_LABEL}}]({{SITE}}/{{NEXT_STEP_PATH}})
   ```

3. Move greetings, company history and "In this article we will..." below the answer.
4. If the true answer is "it depends", say what it depends on in the same sentence: "{{SERVICE}} usually takes {{RANGE}}, depending on {{FACTOR_1}} and {{FACTOR_2}}."
5. Keep it honest. Google's guidance is to write for people first; there is no special AI phrasing to add (documented).

**Confirm** Re-run the test. Read the paragraph aloud to someone who has not seen the page: they should be able to repeat the answer.

**Source** https://developers.google.com/search/docs/fundamentals/creating-helpful-content , https://developers.google.com/search/docs/fundamentals/ai-optimization-guide

### Q2.2 Headings are the questions people actually ask

**Test** (copy-paste)

macOS/Linux:

```bash
curl -s {{URL}} | perl -0777 -ne 'while (/<(h[1-3])[^>]*>(.*?)<\/\1>/gis) { ($t,$x)=(uc $1,$2); $x =~ s/<[^>]+>//g; $x =~ s/\s+/ /g; print "$t: $x\n" }'
```

Windows PowerShell:

```powershell
$h = (curl.exe -s {{URL}}) -join " "
[regex]::Matches($h, '(?is)<(h[1-3])[^>]*>(.*?)</\1>') | ForEach-Object { $_.Groups[1].Value.ToUpper() + ': ' + (($_.Groups[2].Value -replace '<[^>]+>','') -replace '\s+',' ').Trim() }
```

**Pass if** there is exactly one H1, the H2s read like a table of contents a customer would recognise, and the main sections are phrased as questions or clear topics ("How much does {{SERVICE}} cost?" rather than "Our approach").

**Impact** High

**Fix**

1. List the questions customers ask by phone, email and chat, plus Search Console queries for the page (Q2.9) and People Also Ask questions (Q2.10).
2. Turn the most important ones into H2s, in the order a customer would ask them: what it is, who it is for, cost, time, how it works, alternatives.
3. Put the direct answer in the first one or two sentences under each H2 (Q2.1 template).
4. Use H3s for sub-questions. Do not skip levels for styling; use CSS for size.
5. Do not create one page per tiny variation of a question. Google warns that mass-producing pages for query variations can violate its scaled content abuse policy (documented).

**Confirm** Re-run the test; the printed outline reads like a sensible list of customer questions.

**Source** https://developers.google.com/search/docs/fundamentals/ai-optimization-guide , https://developers.google.com/search/docs/fundamentals/creating-helpful-content

### Q2.3 Answer gaps against competitors are found and filled

**Test** (copy-paste)

Run the Q2.2 heading extractor on your page and on three competitor pages that rank for the same question.

macOS/Linux:

```bash
for u in {{URL}} {{COMPETITOR_URL_1}} {{COMPETITOR_URL_2}} {{COMPETITOR_URL_3}}; do
  echo "== $u"; curl -s "$u" | perl -0777 -ne 'while (/<(h[2-3])[^>]*>(.*?)<\/\1>/gis) { ($x=$2) =~ s/<[^>]+>//g; $x =~ s/\s+/ /g; print "  $x\n" }'
done
```

Windows PowerShell:

```powershell
foreach ($u in @('{{URL}}','{{COMPETITOR_URL_1}}','{{COMPETITOR_URL_2}}','{{COMPETITOR_URL_3}}')) {
  "== $u"; $h = (curl.exe -s $u) -join " "
  [regex]::Matches($h, '(?is)<(h[2-3])[^>]*>(.*?)</\1>') | ForEach-Object { '  ' + (($_.Groups[2].Value -replace '<[^>]+>','') -replace '\s+',' ').Trim() }
}
```

**Pass if** every question that two or more competitors answer is also answered on your page (or deliberately left out for a stated reason), and your page answers at least one useful question the others do not.

**Impact** High

**Fix**

1. Build a gap sheet:

   ```text
   question,our_page,competitor_1,competitor_2,competitor_3,gap,action,owner,due
   "How much does {{SERVICE}} cost?",yes,yes,yes,no,no,"add {{MONTH_YEAR}} price range",{{NAME}},{{DATE}}
   "{{QUESTION}}",no,yes,yes,no,yes,"new H2 with answer-first paragraph",{{NAME}},{{DATE}}
   ```

2. Add the missing questions as H2 or H3 sections with direct answers (Q2.1). Answer them better, not just longer: real numbers, the owner's own experience, photos or examples.
3. Add the information gain: something only this business can say (its own prices, process, data, local knowledge). Google's guidance stresses original, non-commodity content (documented).
4. Do not copy competitor text. Use their headings only to see which questions exist.
5. Some competitor pages only load text with JavaScript, so empty output can be a false gap. Open those pages in a browser to check.

**Confirm** Re-run the test; the gap column has no "yes" left without an action, and Search Console shows impressions for the new questions within a few weeks.

**Source** https://developers.google.com/search/docs/fundamentals/creating-helpful-content , https://developers.google.com/search/docs/fundamentals/ai-optimization-guide

### Q2.4 The Google Business Profile is claimed, verified and complete

**Test** (copy-paste)

Exact thing to check: search Google and Google Maps for `{{BRAND}} {{CITY}}`. On the business card, check: is it verified and managed by the owner (sign in at `https://business.google.com/`), is the primary category right, are the hours, special hours, phone, website link, service area or address correct, are there recent photos, and have recent reviews been answered.

**Pass if** the owner manages a verified profile and every field above is correct today. Skip this play only if the business has no physical location or service area customers visit or are visited at.

**Impact** High

**Fix**

1. Claim or create the profile at `https://business.google.com/` and complete verification. Follow Google's guidelines for representing your business: real business name (no extra keywords), real address or service area.
2. Choose the most specific primary category; add secondary categories only if true.
3. Fill hours, special hours for holidays, phone, website (link to the most relevant page, not always the home page), services or products, and a plain description.
4. Add real photos of the place, team and work. Keep them current.
5. Ask happy customers for reviews in a fair, consistent way and reply to reviews, good and bad. Never buy or gate reviews.
6. Google says local results are based mainly on relevance, distance and prominence, and that there is no way to request or pay for a better local ranking (documented). Complete, accurate information helps relevance; reviews and links to the business help prominence (documented).
7. Google's AI guide notes Business Profiles help local businesses appear in AI responses (documented).
8. Also claim Bing Places (`https://www.bingplaces.com/`) and Apple Business Connect (`https://businessconnect.apple.com/`) so Bing, Copilot, Apple Maps and Siri have the same facts (rule of thumb for the AI effect).

**Confirm** The profile shows as verified in the owner's dashboard, the card on Google matches the facts, and the profile's performance view shows calls, direction requests or website clicks.

**Source** https://support.google.com/business/answer/7091 , https://support.google.com/business/answer/3038177 , https://developers.google.com/search/docs/fundamentals/ai-optimization-guide

### Q2.5 A weak page is restructured (before and after)

**Test** (copy-paste)

Exact thing to check: pick the page with the most Search Console impressions and a low click rate, or the page the owner most wants found. Run the Q2.1 and Q2.2 tests on it. Count how many of its H2 sections start with a direct answer.

**Pass if** the page opens with a direct answer and at least most of its H2 sections start with one; if not, it needs the restructure below.

**Impact** High

**Fix**

1. Before (typical pattern, placeholders only):

   ```markdown
   # Welcome to {{BRAND}}

   Since {{YEAR}}, {{BRAND}} has been passionate about delivering excellence. We believe
   every customer deserves the best, and our team works hard every day.

   ## Our approach
   We take a holistic view and tailor everything to you...

   ## Get in touch
   Call us today to find out more!
   ```

2. After (same facts, answer-first, question-led):

   ```markdown
   # {{SERVICE}} in {{CITY}}

   {{BRAND}} provides {{SERVICE}} for {{CUSTOMER_TYPE}} in {{CITY}} and {{AREA}}. Most jobs
   cost {{PRICE_RANGE}} and take {{TIME_RANGE}} ({{BASIS}}, {{MONTH_YEAR}}).

   ## How much does {{SERVICE}} cost in {{CITY}}?
   {{SERVICE}} at {{BRAND}} usually costs {{PRICE_RANGE}}. The price depends on {{FACTOR_1}}
   and {{FACTOR_2}}.

   | Job size | Typical price | Typical time |
   |---|---|---|
   | {{SIZE_1}} | {{PRICE_1}} | {{TIME_1}} |
   | {{SIZE_2}} | {{PRICE_2}} | {{TIME_2}} |

   ## How does {{SERVICE}} work?
   1. {{STEP_1}}
   2. {{STEP_2}}
   3. {{STEP_3}}

   ## Who is {{SERVICE}} for?
   {{SERVICE}} suits {{CUSTOMER_TYPE}} who {{NEED}}. It is not the right choice if {{EXCEPTION}}.

   ## Questions customers ask
   ### {{QUESTION_1}}?
   {{ANSWER_1}}

   [Book {{SERVICE}}]({{SITE}}/{{BOOKING_PATH}}) or call {{PHONE}}.
   ```

3. Keep every true fact from the old page; drop only filler.
4. Keep the URL the same so existing links and rankings carry over. Update the title and meta description to match the new opening.
5. Ship one page, wait for it to be recrawled, then measure before restructuring the rest (rule of thumb).

**Confirm** After 4 to 8 weeks, compare the page's Search Console clicks, impressions and click rate with the 4 to 8 weeks before, and re-run the Playbook 06 prompt set for its topic.

**Source** https://developers.google.com/search/docs/fundamentals/creating-helpful-content , https://developers.google.com/search/docs/appearance/snippet

### Q2.6 Definition-style questions get a snippet-ready paragraph

**Test** (copy-paste)

Exact thing to check: for the page's main "what is", "why" or "how much" question, search it on Google in a private window. Note whether a featured snippet appears, whose page it uses, and its format (paragraph, list or table). Then run the Q2.1 test on your page.

**Pass if** your page has a 1 to 3 sentence answer to that exact question directly under a matching heading, and nothing on the page blocks snippets (no `nosnippet`, no tiny `max-snippet`; see Playbook 06, Q1.5).

**Impact** Medium

**Fix**

1. Know how Google chooses: Google's systems decide whether a page makes a good featured snippet for a query, and there is no markup that makes a page a featured snippet (documented).
2. Write the heading as the question and answer it immediately, naming the subject: "{{TERM}} is {{CATEGORY}} that {{WHAT_IT_DOES}}." Roughly 40 to 60 words is a common target (rule of thumb).
3. Match the format Google already shows for the query: if the current snippet is a paragraph, write a paragraph; lists and tables are covered in Q2.7 and Q2.8 (rule of thumb).
4. Opt-out controls exist if the owner wants them: `nosnippet` blocks all snippets, `data-nosnippet` hides marked text, and shorter `max-snippet` values make featured snippets less likely (documented). Featured snippets also show inside "People also ask" groups (documented).
5. When someone clicks a featured snippet, Google can scroll them to the matching section automatically, with no extra markup needed (documented). Clear headings make this land in the right place (rule of thumb).

**Confirm** Re-search the question after the page is recrawled (URL Inspection shows the crawl date). Snippets change often; check monthly, not daily.

**Source** https://developers.google.com/search/docs/appearance/featured-snippets , https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag

### Q2.7 Steps and ranked items are real HTML lists

**Test** (copy-paste)

macOS/Linux:

```bash
curl -s {{URL}} | perl -0777 -ne '$o = () = /<ol\b/gi; $u = () = /<ul\b/gi; $l = () = /<li\b/gi; print "ol=$o ul=$u li=$l\n"'
```

Windows PowerShell:

```powershell
$h = (curl.exe -s {{URL}}) -join " "
"ol=$([regex]::Matches($h,'(?i)<ol\b').Count) ul=$([regex]::Matches($h,'(?i)<ul\b').Count) li=$([regex]::Matches($h,'(?i)<li\b').Count)"
```

Navigation menus also use lists, so compare with the page's visible content.

**Pass if** every "how to" process on the page is an `<ol>` with one step per `<li>`, and every "types of" or "best" list in the content is a `<ul>` or `<ol>`, not a run of bold lines or line breaks.

**Impact** Medium

**Fix**

1. Put a one-sentence lead-in before the list that names the task: "To {{TASK}}, follow these {{N}} steps:" (rule of thumb).
2. Start each step with a verb and keep each to one action:

   ```html
   <h2>How do I {{TASK}}?</h2>
   <p>To {{TASK}}, follow these {{N}} steps:</p>
   <ol>
     <li>{{VERB}} {{STEP_1_DETAIL}}.</li>
     <li>{{VERB}} {{STEP_2_DETAIL}}.</li>
     <li>{{VERB}} {{STEP_3_DETAIL}}.</li>
   </ol>
   ```

3. In WordPress use the List block (numbered for steps). In Markdown-based sites use `1.` lists.
4. Keep the full list in the HTML, not behind a "show more" button that loads it later.

**Confirm** Re-run the test; the counts rise and the content lists are visible in the raw HTML.

**Source** https://developers.google.com/search/docs/appearance/featured-snippets , https://developer.mozilla.org/en-US/docs/Web/HTML/Element/ol

### Q2.8 Comparisons and price ranges are real HTML tables

**Test** (copy-paste)

macOS/Linux:

```bash
curl -s {{URL}} | perl -0777 -ne '$t = () = /<table\b/gi; $h = () = /<th\b/gi; print "tables=$t header_cells=$h\n"'
```

Windows PowerShell:

```powershell
$h = (curl.exe -s {{URL}}) -join " "
"tables=$([regex]::Matches($h,'(?i)<table\b').Count) header_cells=$([regex]::Matches($h,'(?i)<th\b').Count)"
```

**Pass if** any comparison, price list, size chart or schedule on the page is a `<table>` with `<th>` header cells, not an image or a grid of `<div>` elements.

**Impact** Medium

**Fix**

1. Use a real table with a caption and headers:

   ```html
   <table>
     <caption>{{SERVICE}} prices in {{CITY}}, {{MONTH_YEAR}}</caption>
     <thead><tr><th>{{OPTION}}</th><th>Price</th><th>Time</th></tr></thead>
     <tbody>
       <tr><td>{{OPTION_1}}</td><td>{{PRICE_1}}</td><td>{{TIME_1}}</td></tr>
       <tr><td>{{OPTION_2}}</td><td>{{PRICE_2}}</td><td>{{TIME_2}}</td></tr>
     </tbody>
   </table>
   ```

2. Put the table right under a heading that asks the comparison question ("{{OPTION_1}} vs {{OPTION_2}}: which costs less?") and add a one-sentence verdict above it (rule of thumb).
3. Replace image-only tables with HTML; keep the image only as an extra.
4. Tables also help people on phones when they scroll horizontally; wrap wide tables in a scrollable container.

**Confirm** Re-run the test; tables and header cells are counted, and the table text is visible in the raw HTML.

**Source** https://developers.google.com/search/docs/appearance/featured-snippets , https://developer.mozilla.org/en-US/docs/Web/HTML/Element/table

### Q2.9 Question queries that already rank 2 to 10 get a better answer

**Test** (copy-paste)

Exact thing to check: Search Console, Performance, Search results, last 3 months. Add a Query filter, choose "Custom (regex)" and paste:

```text
^(how|what|why|when|where|which|who|can|does|do|is|are|should|best)\b|\bvs\b|\bcost\b|\bprice\b
```

Turn on Average position, sort by Impressions, and export.

**Pass if** every question query with meaningful impressions and an average position between about 2 and 10 is mapped to one page that answers it directly under a matching heading.

**Impact** Medium

**Fix**

1. For each such query, open the page that ranks (Pages tab with the query filter).
2. Check the page has a heading that matches the question and a direct answer under it (Q2.1, Q2.6). If not, add one.
3. If two pages compete for the same question, merge them or make one clearly the main answer and link to it from the other.
4. Pick the top 10 by impressions; do not rewrite everything at once.
5. Record the date of each change so the effect can be compared.

**Confirm** After 4 to 8 weeks, compare clicks, click rate and position for those queries against the period before the change.

**Source** https://support.google.com/webmasters/answer/7576553 , https://developers.google.com/search/docs/appearance/featured-snippets

### Q2.10 People Also Ask questions are collected and answered (heuristic)

**Test** (copy-paste)

Exact thing to check: search the page's main query on Google in a private window. Open the "People also ask" box, expand three or four questions (it adds more as you open them) and copy the first 10 to 12 questions into a list. Repeat for two closely related queries.

**Pass if** the page or the site already answers most of these questions, or there is a planned action for each relevant one.

**Impact** Medium

**Fix**

1. Treat People Also Ask as a heuristic, not a ranking report: Google does not document how it picks these questions, and they vary by location, device and time (rule of thumb).
2. Group the questions by intent. Answer the ones that fit the page as H2 or H3 sections with answer-first paragraphs; send others to separate pages if they deserve their own.
3. Use the customer's wording in headings, but answer in the business's own voice and with its own facts.
4. Do not copy the answers Google shows from other sites.
5. Add the collected questions to the Q2.3 gap sheet and to the Playbook 06 prompt set.

**Confirm** Repeat the search monthly; note which questions now show your page in the expanded answer.

**Source** https://developers.google.com/search/docs/appearance/featured-snippets

### Q2.11 Local facts match everywhere on the site and in markup

**Test** (copy-paste)

macOS/Linux:

```bash
for path in / /contact /about; do
  printf "%s phone=" "$path"; curl -s {{SITE}}$path | grep -c "{{PHONE}}"
done
curl -s {{SITE}}/ | grep -oE '"@type" *: *"[A-Za-z]*Business[A-Za-z]*"|"@type" *: *"(Organization|Store|Restaurant|Dentist|Attorney)"'
```

Windows PowerShell:

```powershell
foreach ($path in '/','/contact','/about') { "$path phone=" + ((curl.exe -s "{{SITE}}$path") | Select-String -SimpleMatch "{{PHONE}}").Count }
[regex]::Matches(((curl.exe -s {{SITE}}/) -join ""), '"@type"\s*:\s*"[A-Za-z]*(Business|Organization|Store|Restaurant|Dentist|Attorney)[A-Za-z]*"') | ForEach-Object Value
```

Use the phone number exactly as written on the site; adjust paths to the site's real contact and about pages.

**Pass if** the business name, address, phone and hours are the same on the site, in its structured data and on the Google Business Profile, and the home or contact page has `LocalBusiness` (or a more specific subtype) markup.

**Impact** Medium

**Fix**

1. Choose one exact format for name, address and phone and use it everywhere, including the footer.
2. Add LocalBusiness markup to the contact or home page (only true fields):

   ```html
   <script type="application/ld+json">
   {
     "@context": "https://schema.org",
     "@type": "{{LOCALBUSINESS_SUBTYPE_OR_LocalBusiness}}",
     "name": "{{BRAND}}",
     "url": "{{SITE}}/",
     "telephone": "{{PHONE_E164}}",
     "address": {
       "@type": "PostalAddress",
       "streetAddress": "{{STREET}}",
       "addressLocality": "{{CITY}}",
       "postalCode": "{{POSTCODE}}",
       "addressCountry": "{{COUNTRY_CODE}}"
     },
     "openingHoursSpecification": [{
       "@type": "OpeningHoursSpecification",
       "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday"],
       "opens": "{{OPEN_HH:MM}}",
       "closes": "{{CLOSE_HH:MM}}"
     }]
   }
   </script>
   ```

3. When hours or the address change, update the site, the markup, Google Business Profile, Bing Places and Apple Business Connect on the same day.
4. Show hours and address as text on the page, not only in an image or map embed.

**Confirm** Google's Rich Results Test reads the LocalBusiness item without errors, and the test above finds the phone number on every checked page.

**Source** https://developers.google.com/search/docs/appearance/structured-data/local-business , https://support.google.com/business/answer/3038177

### Q2.12 The knowledge panel is claimed and its facts are right

**Test** (copy-paste)

Exact thing to check: search Google for `{{BRAND}}` (and for the founder or public figure, if relevant). Is there a knowledge panel? If yes, look at the bottom or the About section for "Claim this knowledge panel" and note any wrong facts.

**Pass if** either no knowledge panel exists (common for small businesses), or the panel is claimed by the owner and its facts are correct.

**Impact** Medium

**Fix**

1. Local businesses that serve customers at a location or in a service area should manage their facts through Google Business Profile, not the knowledge panel claim process (documented).
2. To claim a panel for a person, brand or organization: click "Claim this knowledge panel", review the details, then sign in to one of the official profiles Google lists, such as YouTube or Search Console (documented). If Google cannot match an official profile, it asks for more verification. Not every panel can be claimed yet (documented).
3. Once verified, sign in with the same account, search the entity, use the feedback or suggest-edits option, select the wrong fact, describe the correction and add public links that support it (documented).
4. Descriptions in the panel come from other sources and cannot be edited directly; correct the source instead (documented).
5. Non-owners can still send feedback through the panel's feedback link (documented).
6. Creators and brands may also have a Google "Search profile" that can be claimed separately; Google lists requirements such as being at least 18 and having at least 10,000 followers on one supported platform (documented). Changes there may show on the knowledge panel (documented).
7. Strengthen the sources Google uses: consistent name, About page, Organization markup with `sameAs` (Playbook 06, Q1.11).

**Confirm** Google emails the outcome of feedback (documented). Re-check the panel after a few weeks.

**Source** https://support.google.com/knowledgepanel/answer/7534902 , https://support.google.com/knowledgepanel/answer/7534842 , https://support.google.com/knowledgepanel/answer/9163198 , https://support.google.com/websearch/answer/16905608

### Q2.13 Answers with facts that change are dated and kept current

**Test** (copy-paste)

macOS/Linux:

```bash
curl -s {{URL}} | grep -oiE '"date(Published|Modified)" *: *"[^"]+"|(updated|last reviewed)[^<]{0,40}'
```

Windows PowerShell:

```powershell
[regex]::Matches(((curl.exe -s {{URL}}) -join " "), '(?i)"date(Published|Modified)"\s*:\s*"[^"]+"|(updated|last reviewed)[^<]{0,40}') | ForEach-Object Value
```

**Pass if** pages that state prices, laws, hours, statistics or other changeable facts show a visible "Updated {{DATE}}" line and the facts are still true today.

**Impact** Medium

**Fix**

1. List the pages with changeable facts and give each a review date in the content calendar (every 3 to 12 months depending on how fast the facts change; rule of thumb).
2. Show a visible date near the answer: "Prices updated {{MONTH_YEAR}}". Only change the date when the content really changed.
3. If the page uses Article markup, keep `dateModified` in sync with real edits.
4. Google's AI guide asks for accurate, up-to-date facts so content is represented correctly when linked in AI responses (documented).

**Confirm** Re-run the test; the date is present and the review calendar has the next check date.

**Source** https://developers.google.com/search/docs/fundamentals/ai-optimization-guide , https://developers.google.com/search/docs/appearance/publication-dates

### Q2.14 FAQ sections exist for people, without expecting FAQ rich results

**Test** (copy-paste)

macOS/Linux:

```bash
curl -s {{URL}} | grep -c '"FAQPage"'
curl -s {{URL}} | grep -ciE '<h[2-4][^>]*>[^<]*(faq|questions)'
```

Windows PowerShell:

```powershell
(curl.exe -s {{URL}} | Select-String -SimpleMatch '"FAQPage"').Count
(curl.exe -s {{URL}} | Select-String -Pattern '(?i)<h[2-4][^>]*>[^<]*(faq|questions)').Count
```

**Pass if** pages where customers have recurring questions show a short visible FAQ section with real answers, and nobody on the team expects FAQ rich results from the markup.

**Impact** Low

**Fix**

1. Status as of 2026-12-12: Google stopped showing FAQ rich results in Search from 2026-05-07, and removed the FAQ rich result documentation on 2026-06-15 (documented). Earlier, since 2023, they were already limited to well-known government and health sites.
2. FAQ sections are still useful to people and give clear question-and-answer passages that search engines and assistants can quote (rule of thumb).
3. Write 3 to 8 real questions from sales calls, emails and Q2.10, each with a direct answer in the first sentence.
4. Existing `FAQPage` markup no longer creates a Google rich result. Leaving valid markup in place is harmless as far as anyone has reported; do not spend new time adding it for Google (rule of thumb).
5. Do not put the same FAQ on every page; answer each question on the page where it matters most.

**Confirm** The FAQ is visible in the raw HTML and the team's content brief no longer lists "FAQ rich results" as a goal.

**Source** https://developers.google.com/search/docs/appearance/structured-data/faqpage , https://developers.google.com/search/updates

### Q2.15 Voice and quick local answers are short, spoken-friendly and consistent

**Test** (copy-paste)

Exact thing to check: ask a phone assistant (Google or Gemini on Android, Siri on iPhone) and type into Google and Bing: "Is {{BRAND}} open now?", "{{BRAND}} phone number", "How far is {{BRAND}}?", and the page's main question. Write down each answer and its source.

**Pass if** every answer matches today's facts and comes from the business's own profile or site.

**Impact** Low

**Fix**

1. Quick local answers such as hours, phone and directions come mainly from business listings, so fix Q2.4 and Q2.11 first (rule of thumb).
2. Apple Maps and Siri use Apple's business data; manage it in Apple Business Connect. Bing and Copilot local answers use Bing Places (rule of thumb for which source each assistant reads).
3. For question answers, write a first sentence that sounds natural when read aloud: short, no tables, no "click here", subject named (rule of thumb).
4. Add special hours before holidays so "open now" answers are right.
5. Do not chase voice-specific markup unless a current official document supports it for your market.

**Confirm** Repeat the spoken checks after updating listings; answers match the facts.

**Source** https://support.google.com/business/answer/7091 , https://businessconnect.apple.com/ , https://www.bingplaces.com/

## Owner-friendly explanations

| Term | What it means for your business |
|---|---|
| Answer-first | Putting the direct answer at the top of a page or section, before the background. |
| Featured snippet | The box at the top of some Google results that quotes a short answer from one page. |
| People Also Ask | The box of related questions in Google that expands into short answers. |
| Snippet | The short text under a result's title in search. |
| Answer gap | A question customers ask that competitors answer and your site does not. |
| Google Business Profile | Your free business card on Google Search and Maps: hours, phone, reviews, photos. |
| NAP | Name, address and phone number; these should match everywhere. |
| LocalBusiness markup | Hidden code that tells search engines your address, phone and hours in a standard format. |
| Knowledge panel | The information box about a known person, brand or organization on the right of Google results (or at the top on phones). |
| Search profile | A Google page that gathers a creator's or brand's posts from several platforms; it can be claimed. |
| FAQ rich result | The expandable questions Google used to show under some results; Google stopped showing them in May 2026. |
| Search Console | Google's free dashboard showing which searches bring people to your site. |
| Regex filter | A pattern in Search Console that picks out, for example, every query that starts with "how" or "what". |

## Sources (checked 2026-12-12)

- Google, Featured snippets and your website: https://developers.google.com/search/docs/appearance/featured-snippets
- Google, Robots meta tag, data-nosnippet and X-Robots-Tag: https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag
- Google, Control your snippets in search results: https://developers.google.com/search/docs/appearance/snippet
- Google, Creating helpful, reliable, people-first content: https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- Google, Guide to optimizing for generative AI features on Google Search: https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- Google, Influence your byline dates in Google Search: https://developers.google.com/search/docs/appearance/publication-dates
- Google, FAQ structured data page and deprecation notes (feature not shown from 2026-05-07; documentation removed 2026-06-15): https://developers.google.com/search/docs/appearance/structured-data/faqpage
- Google, Search Central documentation updates: https://developers.google.com/search/updates
- Google, Local business structured data: https://developers.google.com/search/docs/appearance/structured-data/local-business
- Search Console Help, Performance report (Search results): https://support.google.com/webmasters/answer/7576553
- Google Business Profile Help, Tips to improve your local ranking on Google: https://support.google.com/business/answer/7091
- Google Business Profile Help, Guidelines for representing your business on Google: https://support.google.com/business/answer/3038177
- Knowledge Panel Help, Get verified on Google: https://support.google.com/knowledgepanel/answer/7534902
- Knowledge Panel Help, Submit feedback on content about you: https://support.google.com/knowledgepanel/answer/7534842
- Knowledge Panel Help, About knowledge panels: https://support.google.com/knowledgepanel/answer/9163198
- Google Search Help, Claim an existing Search profile: https://support.google.com/websearch/answer/16905608
- Bing Places for Business: https://www.bingplaces.com/
- Apple Business Connect: https://businessconnect.apple.com/
- MDN, the ol element: https://developer.mozilla.org/en-US/docs/Web/HTML/Element/ol
- MDN, the table element: https://developer.mozilla.org/en-US/docs/Web/HTML/Element/table
