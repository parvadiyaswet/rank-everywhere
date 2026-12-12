# 03 Page content: say clearly what each page is about

**Pillar:** Understandable

**Why this matters:** Search engines and AI assistants can only send people to a page when they can tell what the page answers and who it is for. Clear titles, headings, text and links make that obvious, and they also make people more likely to click.

How to use this file: run each play's **Test** on the page you are auditing. Replace `https://example.com/page` with the real address. The macOS/Linux commands use bash. The Windows commands use PowerShell with `curl.exe`, which is the real curl, not the PowerShell alias. Work through the plays in order, because they are sorted from highest impact to lowest.

## Plays

### U1.1 Match search intent

**Test** (copy-paste)
1. Write down the main query the page should be found for (for example `best running shoes for flat feet`).
2. Search it on Google and on Bing in a private window. Look at the top 10 results and note:
   - the type of page (guide, list, product page, category page, tool, video, local map pack, forum thread)
   - the format (step list, comparison table, short definition, long article)
   - the angle (for beginners, cheapest, for 2026, near me)
3. Open your page and note the same three things.

**Pass if** your page's type, format and angle match what most of the top results show.

**Impact** Critical

**Fix**
1. If the results are mostly product or category pages and you have a blog post, link the post to a product or category page and aim that page at the query instead.
2. If the results are mostly guides and you have a sales page, write a guide that answers the question and links to the sales page.
3. Match the format the results reward. Before and after example for the query `how to descale a kettle`:
   - Before: 900 words of company history, steps buried at the bottom.
   - After: a one-line answer, then numbered steps with amounts and times, then tips and safety notes.
4. Match the angle in the title and the first paragraph, for example "for beginners" or "in under 10 minutes", only if the page really delivers it.

**Confirm** Search again after Google recrawls the page (days to weeks). In Search Console, open Performance, filter by the page, and check that impressions for the target query rise over the next 4 to 8 weeks (rule of thumb).

**Source** https://developers.google.com/search/docs/fundamentals/creating-helpful-content

### U1.2 Helpful, people-first content

**Test** (copy-paste)
Read the page as a first-time visitor and answer these questions, taken from Google's self-assessment, with yes or no:
1. Does it give original information, research or analysis, not just a rewrite of other pages?
2. Does it fully cover the topic someone came for?
3. Would someone leave feeling they learned enough to reach their goal?
4. Does it show first-hand experience or real expertise (photos you took, tests you ran, numbers you measured)?
5. Is it free of obvious errors and easy to verify?
6. Would you bookmark it, share it, or recommend it?

**Pass if** every answer is yes.

**Impact** Critical

**Fix**
1. Add what only you can add: your own photos, test results, prices you paid, mistakes you made, a worked example.
2. Cut filler: intros that repeat the question, generic advice found everywhere, and paragraphs written only to reach a word count. Google says there is no preferred word count.
3. Answer the follow-up questions a real reader would ask next.
4. Check every fact, number and date. Link to the source where a reader would want proof.
5. Remove anything written mainly to attract search visits on topics your site is not about.

**Confirm** Ask someone who matches the target reader to use the page to reach their goal. If they succeed without searching again, it passes. Over the next months, watch Search Console clicks for the page.

**Source** https://developers.google.com/search/docs/fundamentals/creating-helpful-content

### U1.3 No spam patterns in the text

**Test** (copy-paste)
macOS/Linux (counts how many times a phrase appears in the visible text):
```bash
curl -sL https://example.com/page | sed -e 's/<[^>]*>/ /g' | grep -io "running shoes" | wc -l
```
Windows PowerShell:
```powershell
$h = (curl.exe -sL https://example.com/page) -join "`n"
([regex]::Matches(($h -replace '<[^>]+>',' '), 'running shoes', 'IgnoreCase')).Count
```
Also look for: lists of cities or keywords stuffed into a paragraph, hidden text (same color as the background, tiny font), and many near-identical pages made from one template with only a place name swapped.

**Pass if** the phrase reads naturally when spoken aloud, nothing is hidden, and no group of pages exists only to rank for small keyword variations.

**Impact** High

**Fix**
1. Rewrite stuffed sentences. Before: "Our running shoes store sells running shoes for running shoes fans." After: "We stock trail and road shoes in wide fittings."
2. Delete hidden text, or make it visible if it helps the reader.
3. Merge templated doorway pages into one useful page, or give each one genuinely different content (real local staff, address, opening hours, photos). Redirect the rest with 301 to the merged page.
4. If you publish many pages made with automation or AI, make sure each one adds real value. Google's spam policies call mass-produced pages with little value "scaled content abuse", whatever tool made them.

**Confirm** In Search Console, open Security & Manual actions, then Manual actions, and check it says "No issues detected". Re-run the count test.

**Source** https://developers.google.com/search/docs/essentials/spam-policies

### U1.4 Unique, descriptive title

**Test** (copy-paste)
macOS/Linux:
```bash
curl -sL https://example.com/page | grep -io '<title[^>]*>[^<]*</title>'
```
Windows PowerShell:
```powershell
$h = (curl.exe -sL https://example.com/page) -join "`n"
[regex]::Matches($h, '(?is)<title[^>]*>(.*?)</title>') | ForEach-Object { $_.Groups[1].Value.Trim() }
```
For duplicates across the site: in Search Console or a crawler export, sort all page titles and look for repeats.

**Pass if** there is exactly one `<title>`, it names the page's main topic in plain words, and no other page on the site uses the same title.

**Impact** High

**Fix**
1. Write one title per page: main topic first, then the brand, separated by a dash or pipe.
   - Before: `<title>Home</title>`
   - After: `<title>Handmade Oak Dining Tables, Made to Order | Fernwood Studio</title>`
2. Keep it short enough to read at a glance; around 50 to 60 characters usually avoids cut-off on desktop (rule of thumb). Google sets no character limit and truncates to fit the device.
3. Do not repeat keywords. Before: `Cheap Shoes, Cheap Running Shoes, Buy Cheap Shoes`. After: `Running Shoes Under $80: 12 Tested Picks`.
4. Remove stale dates. If the title says 2024 and the page was updated in 2026, update both or remove the year.
5. Give templated pages distinct titles (add the product name, city, episode number, or page number).
6. Next.js App Router example:
```tsx
// app/tables/page.tsx
export const metadata = {
  title: 'Handmade Oak Dining Tables, Made to Order | Fernwood Studio',
}
```

**Confirm** Re-run the test. After recrawl (days to weeks), search `site:example.com/page` and check the title link Google shows. If Google still rewrites it, compare against the common issues on the title link page.

**Source** https://developers.google.com/search/docs/appearance/title-link

### U1.5 One clear main heading (H1)

**Test** (copy-paste)
macOS/Linux:
```bash
curl -sL https://example.com/page | grep -io '<h1[^>]*>.*</h1>'
```
Windows PowerShell:
```powershell
$h = (curl.exe -sL https://example.com/page) -join "`n"
[regex]::Matches($h, '(?is)<h1[^>]*>(.*?)</h1>') | ForEach-Object { ($_.Groups[1].Value -replace '<[^>]+>','').Trim() }
```
Then look at the page: is the H1 the biggest, most obvious text at the top?

**Pass if** the page has one visible main heading that states the same topic as the title, and it is the most prominent text on the page.

**Impact** High

**Fix**
1. Make the main heading say what the page is about, in words a searcher would use.
   - Before: `<h1>Welcome!</h1>`
   - After: `<h1>Handmade oak dining tables</h1>`
2. If the logo or a banner slogan is wrapped in `<h1>`, change it to a `<div>` or `<p>` and give the real page topic the `<h1>`.
3. If several headings look equally big, make the main one clearly larger. Google says unclear main titles can lead it to pick a different title link.
4. If the page builds its heading with JavaScript, check the rendered HTML with the URL Inspection tool (View tested page).

**Confirm** Re-run the test. In Search Console URL Inspection, run a live test and check the rendered HTML contains the H1.

**Source** https://developers.google.com/search/docs/appearance/title-link

### U1.6 Keyword cannibalization (several pages fighting for one query)

**Test** (copy-paste)
Search Console procedure:
1. Open Search Console, choose the property, then **Performance** > **Search results**.
2. Set the date range to the last 3 months.
3. Click **+ Add filter** > **Query** > **Exact query** and enter the target query.
4. Open the **Pages** tab.
5. Note every URL with impressions for that query, plus its clicks and average position.
6. Repeat for your 10 to 20 most important queries.

**Pass if** each important query has one clear main page, or every page that appears serves a clearly different purpose (for example a buying guide and a product page).

**Impact** High

**Fix**
1. Pick a winner for each query: the page with the most useful content, links and clicks.
2. If the other pages cover the same intent, merge their best parts into the winner, then 301 redirect them to it.
   - Apache: `Redirect 301 /old-guide/ https://example.com/main-guide/`
   - Nginx: `location = /old-guide/ { return 301 https://example.com/main-guide/; }`
   - Next.js `next.config.js`:
```js
module.exports = {
  async redirects() {
    return [{ source: '/old-guide', destination: '/main-guide', permanent: true }]
  },
}
```
3. If the pages must stay (for example print or filter versions), add a canonical tag to point at the winner: `<link rel="canonical" href="https://example.com/main-guide/">`.
4. If the pages serve different intents, make the difference obvious in each title and H1, and link from the weaker page to the winner with a descriptive anchor.
5. Update internal links so they point to the winner.

**Confirm** Repeat the Search Console steps 4 to 8 weeks later (rule of thumb). Most impressions for the query should now go to one URL.

**Source** https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls and https://support.google.com/webmasters/answer/7576553

### U1.7 Thin pages

**Test** (copy-paste)
1. List pages with very little unique content: empty category or tag pages, "coming soon" pages, auto-generated pages, short posts that only link elsewhere.
2. In Search Console, open **Indexing** > **Pages** and look at "Crawled - currently not indexed" and "Discovered - currently not indexed". Thin pages often end up here.
3. For a quick word count of the visible text:

macOS/Linux:
```bash
curl -sL https://example.com/page | sed -e 's/<script.*<\/script>//g' -e 's/<[^>]*>/ /g' | wc -w
```
Windows PowerShell:
```powershell
$h = (curl.exe -sL https://example.com/page) -join "`n"
(($h -replace '(?is)<script.*?</script>','' -replace '<[^>]+>',' ') -split '\s+' | Where-Object { $_ }).Count
```

**Pass if** every indexable page gives a visitor something useful they cannot get from another page on your site. Word count is only a hint, not a rule.

**Impact** High

**Fix**
1. Improve: add the missing detail, examples, photos, specs or answers.
2. Merge: combine several thin pages on the same topic into one strong page and 301 redirect the old ones.
3. Hide: keep pages people need but searchers do not (thank-you pages, internal search results, empty filters) out of the index with `<meta name="robots" content="noindex">`. Do not also block them in robots.txt, or Google cannot see the noindex.
4. Delete: remove pages with no value and no visitors, and return 404 or 410.

**Confirm** Re-check the Pages report after a few weeks. Improved pages should move to "Indexed". Noindexed pages should show "Excluded by 'noindex' tag".

**Source** https://developers.google.com/search/docs/fundamentals/creating-helpful-content and https://developers.google.com/search/docs/crawling-indexing/block-indexing

### U1.8 Duplicate pages and the canonical choice

**Test** (copy-paste)
macOS/Linux:
```bash
curl -sL https://example.com/page | grep -io '<link[^>]*rel="canonical"[^>]*>'
for u in "http://example.com/page" "https://www.example.com/page" "https://example.com/page/" "https://example.com/page?utm_source=x"; do echo "$u -> $(curl -s -o /dev/null -w '%{http_code} %{redirect_url}' "$u")"; done
```
Windows PowerShell:
```powershell
$h = (curl.exe -sL https://example.com/page) -join "`n"
[regex]::Matches($h, '(?i)<link[^>]*rel="canonical"[^>]*>') | ForEach-Object { $_.Value }
"http://example.com/page","https://www.example.com/page","https://example.com/page/","https://example.com/page?utm_source=x" | ForEach-Object { "$_ -> " + (curl.exe -s -o NUL -w "%{http_code} %{redirect_url}" $_) }
```
Then in Search Console URL Inspection, compare "User-declared canonical" with "Google-selected canonical".

**Pass if** each page has one self-referencing canonical, the other versions redirect to it (or point their canonical at it), and Google's chosen canonical matches yours.

**Impact** High

**Fix**
1. Pick one version of every URL: https, one host (with or without www), one trailing-slash style.
2. 301 redirect the other host and protocol versions to it.
3. Add `<link rel="canonical" href="https://example.com/page">` to the page, using the absolute URL.
4. Link internally only to the canonical version, and list only canonical URLs in the sitemap.
5. For near-duplicates you must keep (color variants, sort orders), point their canonical at the main page, or make each version clearly different.

**Confirm** Re-run the test, then URL Inspection: "Google-selected canonical" should equal your URL. The Pages report reason "Duplicate, Google chose different canonical than user" should shrink.

**Source** https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls

### U1.9 Raise click-through rate on pages that already show

**Test** (copy-paste)
1. Search Console > **Performance** > **Search results**, last 3 months.
2. Tick **Average CTR** and **Average position**.
3. Open the **Pages** tab and sort by **Impressions**.
4. Mark pages with many impressions, a position in the top 10, and a CTR clearly lower than your other pages in similar positions.
5. Search the page's main query and read your result next to the others.

**Pass if** your title and snippet clearly promise what the searcher wants and stand out from the results around them.

**Impact** Medium

**Fix**
1. Rewrite the title to lead with the benefit or answer the searcher wants (see U1.4).
   - Before: `Product Range | Fernwood Studio`
   - After: `Oak Dining Tables Built to Your Size, Free UK Delivery | Fernwood Studio`
2. Write a meta description that adds concrete details: price range, delivery time, number of tested items (see U1.10).
3. Make sure the page qualifies for any rich result that fits it (see playbook 05).
4. Keep a log: page, old title, new title, date changed. Change one group of pages at a time so you can see what worked.
5. Never promise something the page does not deliver. Misleading titles can be rewritten by Google and lose trust with readers.

**Confirm** Compare the same page's CTR for 4 weeks before and 4 weeks after the change, at a similar average position (rule of thumb). Use Search Console's **Compare** date option.

**Source** https://developers.google.com/search/docs/appearance/title-link and https://developers.google.com/search/docs/appearance/snippet

### U1.10 Meta description

**Test** (copy-paste)
macOS/Linux:
```bash
curl -sL https://example.com/page | grep -io '<meta[^>]*name="description"[^>]*>'
```
Windows PowerShell:
```powershell
$h = (curl.exe -sL https://example.com/page) -join "`n"
[regex]::Matches($h, '(?i)<meta[^>]*name="description"[^>]*>') | ForEach-Object { $_.Value }
```

**Pass if** there is one meta description, it is unique to the page, and it summarizes the page in readable sentences with specific details.

**Impact** Medium

**Fix**
1. Write it like a short pitch to the searcher. Include useful facts: price, location, author, date, number of items.
   - Before: `<meta name="description" content="tables, oak tables, dining tables, buy tables">`
   - After: `<meta name="description" content="Solid oak dining tables made to order in 4 to 6 weeks. Choose any size from 120 to 300 cm, with free delivery across the UK.">`
2. Keep the key point near the start; roughly 150 to 160 characters usually shows in full on desktop (rule of thumb). Google sets no maximum and truncates as needed.
3. Give every important page its own description. If you cannot write all of them, start with the home page and top traffic pages.
4. Google often builds the snippet from page text instead, picked per query. That is normal. A clear first paragraph helps too.

**Confirm** Re-run the test. After recrawl, search the main query and check the snippet.

**Source** https://developers.google.com/search/docs/appearance/snippet

### U1.11 Logical heading outline

**Test** (copy-paste)
macOS/Linux:
```bash
curl -sL https://example.com/page | grep -io '<h[1-6][^>]*>.*</h[1-6]>' | sed -e 's/<[^>]*>//g'
```
Windows PowerShell:
```powershell
$h = (curl.exe -sL https://example.com/page) -join "`n"
[regex]::Matches($h, '(?is)<(h[1-6])[^>]*>(.*?)</\1>') | ForEach-Object { $_.Groups[1].Value + '  ' + ($_.Groups[2].Value -replace '<[^>]+>','').Trim() }
```

**Pass if** reading only the headings gives a sensible outline of the page, and each section's heading says what that section answers.

**Impact** Medium

**Fix**
1. Use H2 for main sections and H3 for parts inside them. Do not choose heading levels for font size; use CSS for that.
2. Make headings specific.
   - Before: `<h2>Overview</h2>`, `<h2>More info</h2>`
   - After: `<h2>How long does an oak table take to make?</h2>`, `<h2>Which finish is best for families with kids?</h2>`
3. Write headings that read like the questions real people ask, when that is natural. It helps readers scan and helps search engines and AI assistants find the passage that answers a question (rule of thumb).
4. Remove headings used for decoration, such as `<h3>Share this</h3>` in the footer of every page.

**Confirm** Re-run the test and read the outline out loud.

**Source** https://developers.google.com/search/docs/fundamentals/seo-starter-guide

### U1.12 Put the answer first

**Test** (copy-paste)
Open the page and read only the first 100 words under the main heading.

**Pass if** those words directly answer the main question or state what the page offers, without throat-clearing.

**Impact** Medium

**Fix**
1. Start with a one to three sentence answer, then give the detail.
   - Before: "Since the dawn of time, people have wondered about coffee. In this article we will explore..."
   - After: "Use 15 g of ground coffee per 250 ml of water, a 1:16 ratio. Adjust by 1 g at a time to taste. The details below explain grind size and water temperature."
2. Put key facts in plain text, not only inside images, tabs that load later, or PDFs.
3. Use short paragraphs, lists for steps, and tables for comparisons.
4. Keep the answer self-contained so it still makes sense if quoted alone, which is how snippets and AI assistant citations often show it (rule of thumb).

**Confirm** Read the first 100 words to someone who has not seen the page and ask them what the answer is.

**Source** https://developers.google.com/search/docs/fundamentals/creating-helpful-content and https://developers.google.com/search/docs/appearance/featured-snippets

### U1.13 Show who made it, how and why

**Test** (copy-paste)
Look at the page for:
1. An author byline (on articles, guides, reviews) that links to an author page with real background.
2. An explanation of how the content was made where readers would expect it (for example "We tested 12 kettles for 3 weeks", or a note on how automation or AI was used).
3. Clear contact and about information for the site.

**Pass if** a reader can easily see who is behind the content, why they are qualified, and how it was produced.

**Impact** Medium

**Fix**
1. Add a byline: `<p>By <a href="/authors/sam-lee/">Sam Lee</a>, kitchen equipment tester since 2016</p>`.
2. Create an author page with the person's experience, photo, and links to their profiles elsewhere.
3. On reviews and comparisons, add a short "How we tested" section with what you actually did.
4. If AI or automation helped create the content and a reader would reasonably wonder about it, say so plainly.
5. Add an About page and a Contact page and link them from the footer.

**Confirm** Ask a stranger: "Who wrote this and why should I trust them?" They should answer in 10 seconds.

**Source** https://developers.google.com/search/docs/fundamentals/creating-helpful-content

### U1.14 Descriptive internal link anchors

**Test** (copy-paste)
macOS/Linux (lists link text and targets):
```bash
curl -sL https://example.com/page | grep -io '<a [^>]*href="[^"]*"[^>]*>[^<]*</a>' | sed -E 's/.*href="([^"]*)"[^>]*>([^<]*)<\/a>/\2  ->  \1/'
```
Windows PowerShell:
```powershell
$h = (curl.exe -sL https://example.com/page) -join "`n"
[regex]::Matches($h, '(?is)<a\s[^>]*href="([^"]*)"[^>]*>(.*?)</a>') | ForEach-Object { (($_.Groups[2].Value -replace '<[^>]+>','').Trim()) + '  ->  ' + $_.Groups[1].Value }
```
Look for empty anchors and anchors like "click here", "read more", "this".

**Pass if** every link that points to an important page says what that page is about, and links are real `<a href>` elements.

**Impact** Medium

**Fix**
1. Rewrite vague anchors.
   - Before: `To learn about finishes, <a href="/finishes/">click here</a>.`
   - After: `Compare <a href="/finishes/">oil, wax and lacquer finishes for oak</a>.`
2. Keep anchors short and natural. Do not stuff the same keyword into every link.
3. For image links, the image's alt text acts as the anchor, so give it a description.
4. Use `<a href="/path/">` for navigation. Links that only work through JavaScript click handlers may not be followed.
5. Link from strong, related pages to pages that need help, using descriptive anchors.

**Confirm** Re-run the test and read the list of anchors alone. Each should make sense without the surrounding text.

**Source** https://developers.google.com/search/docs/crawling-indexing/links-crawlable

### U1.15 Image alt text

**Test** (copy-paste)
macOS/Linux (shows images with no alt or empty alt):
```bash
curl -sL https://example.com/page | grep -io '<img[^>]*>' | grep -ivE 'alt="[^"]+'
```
Windows PowerShell:
```powershell
$h = (curl.exe -sL https://example.com/page) -join "`n"
[regex]::Matches($h, '(?i)<img[^>]*>') | Where-Object { $_.Value -notmatch 'alt="[^"]+' } | ForEach-Object { $_.Value }
```

**Pass if** every meaningful image has alt text that describes it, and purely decorative images have `alt=""`.

**Impact** Medium

**Fix**
1. Describe what the image shows, in context.
   - Before: `<img src="IMG_0042.jpg">` or `<img src="t.jpg" alt="table table oak table buy table">`
   - After: `<img src="oak-table-extended.jpg" alt="Oak dining table extended to seat eight, with matching benches">`
2. Use `alt=""` for spacers and decorative flourishes so screen readers skip them.
3. Give image files readable names (`oak-table-extended.jpg`, not `IMG_0042.jpg`).
4. Put important images near the text that relates to them, and use a real `<img>` element, not a CSS background, for images you want found.

**Confirm** Re-run the test. Turn on a screen reader (VoiceOver on Mac, Narrator on Windows) and listen to the images being read.

**Source** https://developers.google.com/search/docs/appearance/google-images

### U1.16 Freshness and visible dates

**Test** (copy-paste)
1. Look at the page: is there a visible "Published" or "Updated" date near the top, for articles and guides?
2. Check the dates in the code match:

macOS/Linux:
```bash
curl -sL https://example.com/page | grep -ioE '"date(Published|Modified)"[^,}]*'
```
Windows PowerShell:
```powershell
$h = (curl.exe -sL https://example.com/page) -join "`n"
[regex]::Matches($h, '"date(Published|Modified)"[^,}]*') | ForEach-Object { $_.Value }
```
3. Check facts, prices, screenshots and years in the text are still correct.

**Pass if** time-sensitive pages show a clear date, the structured data dates match the visible ones, and the content is current.

**Impact** Medium

**Fix**
1. Show one clear date label near the title: `<p>Updated <time datetime="2026-12-12">12 December 2026</time></p>`.
2. Only change the "Updated" date when you make a meaningful change. Changing dates without changing content does not make a page fresher.
3. Keep `datePublished` and `dateModified` in the Article markup equal to the visible dates, in ISO 8601 with a timezone, for example `2026-12-12T09:00:00+00:00` (see playbook 05).
4. Remove conflicting dates (for example an old date in the sidebar or comments that looks like the page date).
5. Review time-sensitive pages on a schedule (for example every 6 or 12 months, rule of thumb) and update facts, prices and screenshots.

**Confirm** Re-run the test. After recrawl, search the page and check the date shown in the result, if any, matches.

**Source** https://developers.google.com/search/docs/appearance/publication-dates

### U1.17 Readable URL slugs

**Test** (copy-paste)
Look at the page address in the browser bar, and at a sample of addresses in your sitemap:

macOS/Linux:
```bash
curl -sL https://example.com/sitemap.xml | grep -o '<loc>[^<]*</loc>' | head -50
```
Windows PowerShell:
```powershell
$s = (curl.exe -sL https://example.com/sitemap.xml) -join "`n"
[regex]::Matches($s, '<loc>([^<]*)</loc>') | Select-Object -First 50 | ForEach-Object { $_.Groups[1].Value }
```

**Pass if** URLs use readable words separated by hyphens, and do not contain session IDs, long random strings, or many parameters for the same content.

**Impact** Low

**Fix**
1. For new pages, use short, descriptive slugs.
   - Before: `https://example.com/index.php?id=7731&cat=2&sess=a8f3`
   - After: `https://example.com/tables/oak-dining-table/`
2. Use hyphens, not underscores, between words.
3. Use lowercase, and the language of the page.
4. Do not change working URLs of established pages only to add a keyword. If you must change one, 301 redirect the old URL to the new one and update internal links and the sitemap.

**Confirm** Visit the old URL and check it 301 redirects to the new one. Run URL Inspection on the new URL.

**Source** https://developers.google.com/search/docs/crawling-indexing/url-structure

## Owner-friendly explanations

- **Search intent:** what the person searching actually wants to get done, such as buy, learn, compare or find a place.
- **Title link:** the blue clickable headline of your result in Google, usually taken from your page's title tag.
- **Title tag:** a line in the page's code that names the page; it shows in the browser tab and often in search results.
- **Meta description:** a short summary in the page's code that search engines may show under your headline.
- **Snippet:** the gray text under your headline in search results.
- **H1 / headings:** the main heading and section headings on the page, like chapter titles in a book.
- **Helpful, people-first content:** pages made to help real readers, not just to attract search traffic.
- **Thin page:** a page with so little useful content that it gives visitors nothing new.
- **Duplicate pages:** the same or almost the same content at more than one web address.
- **Canonical tag:** a note in the code that says "this address is the main version of this page".
- **301 redirect:** a permanent forward from an old address to a new one, which also passes the old page's value.
- **Keyword cannibalization:** several of your own pages competing for the same search, so none of them does well.
- **Click-through rate (CTR):** out of everyone who saw your result, the share who clicked it.
- **Anchor text:** the clickable words of a link.
- **Alt text:** a short written description of an image, read aloud to blind users and used by search engines.
- **URL slug:** the readable last part of a web address, like `oak-dining-table`.
- **Noindex:** a tag that tells search engines to keep a page out of their results.
- **Search Console:** Google's free tool that shows how your site appears and performs in Google Search.
- **Scaled content abuse:** publishing lots of low-value pages mainly to grab search traffic; it breaks Google's spam rules.

## Sources (checked 2026-12-12)

- Creating helpful, reliable, people-first content: https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- Spam policies for Google web search: https://developers.google.com/search/docs/essentials/spam-policies
- Influencing your title links: https://developers.google.com/search/docs/appearance/title-link
- Control your snippets (meta descriptions, nosnippet, max-snippet): https://developers.google.com/search/docs/appearance/snippet
- Featured snippets: https://developers.google.com/search/docs/appearance/featured-snippets
- SEO Starter Guide: https://developers.google.com/search/docs/fundamentals/seo-starter-guide
- Consolidate duplicate URLs (canonicals, redirects): https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls
- Block indexing with noindex: https://developers.google.com/search/docs/crawling-indexing/block-indexing
- Link best practices (crawlable links, anchor text): https://developers.google.com/search/docs/crawling-indexing/links-crawlable
- Image SEO best practices (alt text, file names): https://developers.google.com/search/docs/appearance/google-images
- Publication dates in Google Search: https://developers.google.com/search/docs/appearance/publication-dates
- URL structure best practices: https://developers.google.com/search/docs/crawling-indexing/url-structure
- Search Console Performance report: https://support.google.com/webmasters/answer/7576553
- Google Search Central updates log: https://developers.google.com/search/updates
