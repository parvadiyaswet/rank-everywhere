# Playbook 04: Trust (who is behind the site, and can people believe it)

**Pillar:** Trustworthy

**Why this matters:** Search engines and AI assistants try to send people to sources a careful reader would trust, so a site that hides who runs it, who wrote each page, or how it makes money starts at a disadvantage. Trust is also the place where search quality meets the law: fake reviews and hidden affiliate deals can get a site demoted and can get a business in trouble with regulators.

A note on E-E-A-T before you start. Experience, Expertise, Authoritativeness and Trust is a concept from Google's Search Quality Rater Guidelines. Raters use it to judge sample results, and Google uses their ratings to check whether its ranking systems work. Google has said E-E-A-T is not a single ranking factor and there is no "E-E-A-T score". The plays below are about making trust visible and real, which is what the many underlying signals reward. Do not promise an owner that any single play will move rankings.

Placeholders used below: `{{DOMAIN}}` (for example example.com, no https), `{{URL}}` (a full page URL), `{{BRAND}}`, `{{ORG_NAME}}`, `{{AUTHOR_FULL_NAME}}`, `{{AUTHOR_SLUG}}` and so on. Replace every placeholder before publishing anything.

## Plays

### T1.1 Say plainly who runs the site

**Test** (copy-paste)

macOS/Linux:
```bash
for p in about about-us company who-we-are; do printf "%s " "$p"; curl -s -o /dev/null -w "%{http_code}\n" -L "https://{{DOMAIN}}/$p"; done
curl -sL "https://{{DOMAIN}}/about" | grep -Eio 'founded|owned by|operated by|registered|our team|headquarter[s]?|company number' | sort | uniq -c
```
Windows PowerShell:
```powershell
foreach ($p in 'about','about-us','company','who-we-are') { "$p " + (curl.exe -s -o NUL -w "%{http_code}" -L "https://{{DOMAIN}}/$p") }
curl.exe -sL "https://{{DOMAIN}}/about" | Select-String -Pattern 'founded|owned by|operated by|registered|our team|headquarters|company number' -AllMatches | ForEach-Object { $_.Matches.Value } | Group-Object
```
Then open the home page and look: is there a link to an About page in the header or footer?

**Pass if** an About page loads (200), is linked from every page, and names the real person or registered organization responsible for the site.

**Impact** Critical

**Fix**
1. Create or rewrite `/about` using this outline:
   ```text
   # About {{BRAND}}
   {{BRAND}} is run by {{ORG_NAME_OR_PERSON}}, based in {{CITY}}, {{COUNTRY}}.
   We started in {{YEAR}} because {{ONE_SENTENCE_REAL_REASON}}.
   What we cover: {{TOPICS}}. What we do not cover: {{OUT_OF_SCOPE}}.
   Who writes here: see our authors page ({{AUTHORS_PAGE_URL}}).
   How we make money: {{ADS / AFFILIATE LINKS / PRODUCTS / SERVICES / SUBSCRIPTIONS}}.
     Details: {{DISCLOSURE_PAGE_URL}}.
   How we check our work: {{EDITORIAL_POLICY_URL}}.
   Legal name and registration: {{LEGAL_NAME}}, {{REGISTRATION_NUMBER_IF_ANY}}.
   Contact: {{CONTACT_PAGE_URL}}.
   ```
2. Link "About" from the site-wide footer (and header if there is room).
3. Use real photos of real people and premises if you show any. Do not use stock photos presented as staff.
4. Add `Organization` JSON-LD on the home page with `name`, `url`, `logo` and `sameAs` links to official profiles.

**Confirm** Re-run the test: 200 status and the ownership words now appear. A first-time visitor can answer "who is behind this?" in under 10 seconds (rule of thumb).

**Source** https://developers.google.com/search/docs/fundamentals/creating-helpful-content and the Search Quality Rater Guidelines section on finding who is responsible for a website: https://guidelines.raterhub.com/searchqualityevaluatorguidelines.pdf

### T1.2 Hold YMYL pages to a stricter bar

**Test** (copy-paste) List the site's pages that touch money, health, safety, legal rights, or civic life (voting, government services, public information). For each one, check: named author with relevant qualification, named expert reviewer where advice could cause harm, sources cited, review date shown, and a clear way to contact the publisher.

macOS/Linux (find candidate pages in the sitemap):
```bash
curl -s "https://{{DOMAIN}}/sitemap.xml" | grep -Eo '<loc>[^<]+' | sed 's/<loc>//' | grep -Ei 'loan|credit|tax|invest|insur|mortgage|debt|health|symptom|dose|medic|diet|legal|law|visa|immigra|vote|election|safety|recall'
```
Windows PowerShell:
```powershell
(curl.exe -s "https://{{DOMAIN}}/sitemap.xml") -join "`n" | Select-String -Pattern '<loc>([^<]+)' -AllMatches | ForEach-Object { $_.Matches | ForEach-Object { $_.Groups[1].Value } } | Select-String -Pattern 'loan|credit|tax|invest|insur|mortgage|debt|health|symptom|dose|medic|diet|legal|law|visa|immigra|vote|election|safety|recall'
```

**Pass if** every YMYL page has all five items, or the page is rewritten to stay away from advice it cannot back up.

**Impact** Critical

**Fix**
1. Classify each page: "Your Money or Your Life" topics are those that could significantly affect a person's health, financial stability, safety, or the welfare of society. The rater guidelines ask for the highest level of trust on these.
2. For each YMYL page, add: author with relevant credentials (T1.10), a qualified reviewer (T1.11), citations to primary sources (T1.13), "Reviewed on {{DATE}}" (T1.15), and a short "This is general information, not {{medical / legal / financial}} advice for your situation" line where it is true.
3. If the site has no one qualified, narrow the page to what the team has really done or seen (experience), point readers to authoritative bodies, and remove dosage, legal-strategy or investment-pick advice.
4. Review YMYL pages on a fixed schedule, for example every 6 to 12 months (rule of thumb), and whenever the underlying rules change.

**Confirm** A spreadsheet of YMYL URLs with five ticked columns, all ticked.

**Source** Search Quality Rater Guidelines (YMYL sections): https://guidelines.raterhub.com/searchqualityevaluatorguidelines.pdf ; https://developers.google.com/search/blog/2022/12/google-raters-guidelines-e-e-a-t

### T1.3 Disclose affiliate links and sponsorships the way the FTC expects

**Test** (copy-paste)

macOS/Linux:
```bash
curl -sL "{{URL}}" | grep -Eoi 'amzn\.to|tag=[a-z0-9-]+|/go/|/recommends/|/out/|rel="[^"]*sponsored[^"]*"|affiliate|commission|sponsored|paid partnership' | sort | uniq -c
```
Windows PowerShell:
```powershell
curl.exe -sL "{{URL}}" | Select-String -Pattern 'amzn\.to|tag=[a-z0-9-]+|/go/|/recommends/|/out/|rel="[^"]*sponsored[^"]*"|affiliate|commission|sponsored|paid partnership' -AllMatches | ForEach-Object { $_.Matches.Value } | Group-Object | Select-Object Count,Name
```
Then open the page on a phone and look: can you see the disclosure before or right next to the first paid link, without scrolling to the footer or clicking?

**Pass if** every page with paid or affiliate links shows a plain-language disclosure near the top and near the recommendation, and the links carry `rel="sponsored"` (Google also accepts `rel="nofollow"`). The visible disclosure is what the FTC cares about; the `rel` value is a Google requirement.

**Impact** Critical

**Fix**
1. Put a short disclosure above the first recommendation. Copy-paste options:
   ```text
   We earn a commission if you buy through links on this page, at no extra cost to you. It does not change what we recommend.
   {{BRAND}} was paid by {{SPONSOR}} to write this post. {{SPONSOR}} did not approve the text, and our opinions are our own.
   {{SPONSOR}} gave us the {{PRODUCT}} for free to test. We did not have to return it.
   I own shares in {{COMPANY}}, which makes a product mentioned here.
   ```
2. Next to individual product boxes, repeat a short label such as "Paid link" or "Ad". The FTC says a disclosure should be hard to miss, and that a single footer or separate disclosure page is not enough on its own.
3. Write the full policy on `/disclosure` (who pays you, which programs, how you choose products) and link it from the short disclosure.
4. Add `rel="sponsored"` to affiliate and paid links:
   ```html
   <a href="{{AFFILIATE_URL}}" rel="sponsored noopener">{{PRODUCT_NAME}}</a>
   ```
5. Follow any extra wording your affiliate program requires (some programs mandate a specific sentence).

**Confirm** Re-run the test on 5 sample pages: each link pattern found is matched by a visible disclosure and `rel="sponsored"`.

**Source** https://www.ftc.gov/business-guidance/resources/ftcs-endorsement-guides ; https://www.ftc.gov/business-guidance/advertising-marketing/endorsements-influencers-reviews ; https://developers.google.com/search/docs/crawling-indexing/qualify-outbound-links

### T1.4 Keep reviews and testimonials honest (FTC consumer reviews rule)

**Test** (copy-paste) Answer these with the owner, yes or no:
1. Has anyone written, bought, or generated (including with AI) a review or testimonial that does not reflect a real customer's real experience?
2. Has anyone offered a discount, gift or payment in exchange for a review that is positive (or that changes a negative one)?
3. Are any reviews on the site written by staff, owners, managers or their relatives without saying so?
4. Are negative reviews hidden, deleted, or kept off the page while the page implies it shows all reviews?
5. Has the business bought followers, likes or views?

**Pass if** every answer is "no".

**Impact** Critical

**Fix**
1. Remove any review or testimonial that fails question 1 or 3 (or add a clear insider disclosure for 3).
2. Stop any incentive tied to the sentiment of a review. Asking all customers for an honest review is fine; paying only for good ones is not.
3. Publish all genuine reviews, positive and negative, unless a review breaks a clear content rule that you apply to everyone (for example, abusive language or unrelated content). Write that rule down on the page.
4. If you run a "review" or "comparison" site that you or a brand controls, say so on every page.
5. Add a line near on-site reviews:
   ```text
   We show every review we receive from verified customers, except ones that break our posting rules ({{RULES_URL}}). We do not pay for reviews.
   ```

**Confirm** The five answers are recorded as "no" in the audit notes with the date, and a spot check of the review widget shows recent low-star reviews still visible.

**Source** https://www.ftc.gov/business-guidance/resources/consumer-reviews-testimonials-rule-questions-answers (the rule is 16 CFR Part 465, in force since October 2024)

### T1.5 Check for scaled content abuse

**Test** (copy-paste)

macOS/Linux:
```bash
curl -s "https://{{DOMAIN}}/sitemap.xml" | grep -c '<loc>'
curl -s "https://{{DOMAIN}}/sitemap.xml" | grep -Eo '<loc>[^<]+' | sed -E 's#<loc>https?://[^/]+/##; s#[^/]+/?$##' | sort | uniq -c | sort -rn | head -20
```
Windows PowerShell:
```powershell
$locs = (curl.exe -s "https://{{DOMAIN}}/sitemap.xml") -join "`n" | Select-String -Pattern '<loc>([^<]+)' -AllMatches | ForEach-Object { $_.Matches | ForEach-Object { $_.Groups[1].Value } }
$locs.Count
$locs | ForEach-Object { ($_ -replace '^https?://[^/]+/','') -replace '[^/]+/?$','' } | Group-Object | Sort-Object Count -Descending | Select-Object -First 20 Count,Name
```
(If the sitemap is a sitemap index, run it on each child sitemap.) Open 5 random pages from the largest folder and compare them side by side.

**Pass if** no large group of pages differs only by a swapped word (city, product, keyword) with little unique, useful content on each.

**Impact** Critical

**Fix**
1. For each template-made cluster, decide: merge into one strong page, enrich each page with genuinely unique information (local prices, real photos, real staff, real availability), or remove and redirect.
2. Stop publishing pages whose main purpose is to catch search variations. Google's policy applies whether the pages were made by AI, people, or both.
3. If AI helps write drafts, require human fact-checking and real added value before publishing, and be open about how content is produced where readers would reasonably expect to know.
4. Return removed pages with 301 (merged) or 410/404 (gone), and remove them from the sitemap.

**Confirm** Re-run the test: the big template folders shrink or each sampled page has clear, distinct substance. Watch Search Console > Security and manual actions > Manual actions stay at "No issues detected".

**Source** https://developers.google.com/search/docs/essentials/spam-policies (scaled content abuse) ; https://developers.google.com/search/docs/fundamentals/using-gen-ai-content

### T1.6 Do not rent out the site's reputation

**Test** (copy-paste) Look for sections written or run by a third party: coupon directories, "partner" product review sections, sponsored casino or loan pages, white-label content. Find them with:

macOS/Linux:
```bash
curl -s "https://{{DOMAIN}}/sitemap.xml" | grep -Eio '<loc>[^<]*(coupon|promo-code|deals|casino|betting|partner|sponsored|loans?)[^<]*' | head -30
```
Windows PowerShell:
```powershell
(curl.exe -s "https://{{DOMAIN}}/sitemap.xml") -join "`n" | Select-String -Pattern '<loc>[^<]*(coupon|promo-code|deals|casino|betting|partner|sponsored|loans?)[^<]*' -AllMatches | ForEach-Object { $_.Matches.Value } | Select-Object -First 30
```

**Pass if** any third-party content is fully part of the site: same design, same quality bar, clear authorship and ownership, and real editorial involvement from the site's own team.

**Impact** High

**Fix**
1. For each third-party section, write down who creates it, who edits it, and who profits.
2. If the site's own team does not meaningfully review and shape it, either bring it under real editorial control (your editors, your standards, clear bylines) or move it off the domain, or block it with `noindex`.
3. Do not put unrelated third-party content on a strong domain to borrow its rankings. Google's spam policies list this under the site reputation policy and look at factors such as matching design, consistent quality, stated authorship and ownership, and whether the same content appears elsewhere.

**Confirm** Each third-party section has a named in-house editor on the page and passes the same checks as the rest of the site, or it is no longer indexed.

**Source** https://developers.google.com/search/docs/essentials/spam-policies (site reputation policy)

### T1.7 Do not repurpose an expired domain to borrow its past

**Test** (copy-paste) Check what the domain used to be:

macOS/Linux:
```bash
curl -s "https://archive.org/wayback/available?url={{DOMAIN}}&timestamp=20150101"
whois {{DOMAIN}} | grep -Ei 'creation date|updated date|registrar:'
```
Windows PowerShell:
```powershell
curl.exe -s "https://archive.org/wayback/available?url={{DOMAIN}}&timestamp=20150101"
```
Open the returned archive link and compare the old site's topic with today's.

**Pass if** the domain has always been about the same business or topic, or it changed hands openly with a clearly new purpose and no attempt to pass as the old site.

**Impact** High

**Fix**
1. If the domain was bought because of its old links or reputation and now hosts unrelated content made to rank, stop: Google treats this as expired domain abuse.
2. If you bought it for a legitimate new project, make the new ownership obvious on the About page, and do not keep old pages, old author names or old branding that imply continuity.
3. Remove redirects of an old domain into an unrelated site.

**Confirm** The About page explains current ownership, and no old-brand pages remain indexed (`site:{{DOMAIN}} "{{OLD_BRAND}}"` in Google shows nothing).

**Source** https://developers.google.com/search/docs/essentials/spam-policies (expired domain abuse)

### T1.8 Make contact details easy to find and real

**Test** (copy-paste)

macOS/Linux:
```bash
curl -s -o /dev/null -w "%{http_code}\n" -L "https://{{DOMAIN}}/contact"
curl -sL "https://{{DOMAIN}}/contact" | grep -Eoi 'mailto:[^"]+|tel:[^"]+|<address[^>]*>' | sort -u
```
Windows PowerShell:
```powershell
curl.exe -s -o NUL -w "%{http_code}" -L "https://{{DOMAIN}}/contact"
curl.exe -sL "https://{{DOMAIN}}/contact" | Select-String -Pattern 'mailto:[^"]+|tel:[^"]+|<address[^>]*>' -AllMatches | ForEach-Object { $_.Matches.Value } | Sort-Object -Unique
```

**Pass if** the Contact page loads, is linked site-wide, and offers at least one way to reach a human (email, phone, or form), plus a physical address for shops and local businesses.

**Impact** High

**Fix**
1. Publish `/contact` with: email address or form, phone if you answer it, postal address if the business has one, expected reply time.
2. Shops: also publish returns, refunds, shipping and customer-service pages and link them from the footer. The rater guidelines treat clear customer-service information as especially important for sites that take money.
3. Keep the name, address and phone the same everywhere (site, Google Business Profile, directories).
4. Send a test message and check someone replies.

**Confirm** Test message answered within the stated time; links visible in the footer of a random page.

**Source** Search Quality Rater Guidelines (website information and customer service): https://guidelines.raterhub.com/searchqualityevaluatorguidelines.pdf

### T1.9 Put a real name on every article

**Test** (copy-paste)

macOS/Linux:
```bash
curl -sL "{{URL}}" | grep -Eoi 'rel="author"[^>]*>|class="[^"]*(byline|author)[^"]*"|"author":\s*\{[^}]*\}' | head
```
Windows PowerShell:
```powershell
curl.exe -sL "{{URL}}" | Select-String -Pattern 'rel="author"[^>]*>|class="[^"]*(byline|author)[^"]*"|"author":\s*\{[^}]*\}' -AllMatches | ForEach-Object { $_.Matches.Value } | Select-Object -First 10
```

**Pass if** each article shows a visible byline with a real person's name (or the organization, for genuinely team-written pages) linked to an author page, and the Article markup names the same author.

**Impact** High

**Fix**
1. Add an author box at the top or bottom of each article:
   ```html
   <aside class="author-box" aria-label="About the author">
     <img src="{{AUTHOR_PHOTO_URL}}" alt="{{AUTHOR_FULL_NAME}}" width="96" height="96" loading="lazy">
     <div>
       <p class="byline">By <a href="https://{{DOMAIN}}/authors/{{AUTHOR_SLUG}}" rel="author">{{AUTHOR_FULL_NAME}}</a>, {{JOB_TITLE}}</p>
       <p>{{ONE_SENTENCE_RELEVANT_EXPERIENCE, e.g. "has repaired bicycles professionally since 2012"}}</p>
       <p class="reviewed">Reviewed by <a href="https://{{DOMAIN}}/authors/{{REVIEWER_SLUG}}">{{REVIEWER_FULL_NAME}}</a>, {{REVIEWER_CREDENTIAL}}</p>
       <p class="dates">Published <time datetime="{{YYYY-MM-DD}}">{{HUMAN_DATE}}</time> · Updated <time datetime="{{YYYY-MM-DD}}">{{HUMAN_DATE}}</time></p>
     </div>
   </aside>
   ```
   Remove the "Reviewed by" line if nobody reviewed the page.
2. In Article JSON-LD, set `author` to the same person with a `url` pointing to their author page:
   ```json
   "author": [{ "@type": "Person", "name": "{{AUTHOR_FULL_NAME}}", "url": "https://{{DOMAIN}}/authors/{{AUTHOR_SLUG}}" }]
   ```
3. Never invent authors or use made-up personas with fake photos and credentials.

**Confirm** Re-run the test on 5 articles: byline, author link and markup all present and matching. Validate with https://search.google.com/test/rich-results.

**Source** https://developers.google.com/search/docs/appearance/structured-data/article (author markup best practices) ; https://developers.google.com/search/docs/fundamentals/creating-helpful-content ("Who" section)

### T1.10 Give each author a page that proves who they are

**Test** (copy-paste)

macOS/Linux:
```bash
curl -sL "https://{{DOMAIN}}/authors/{{AUTHOR_SLUG}}" | grep -Eo '"@type":\s*"(Person|ProfilePage)"|"sameAs"|"jobTitle"|"hasCredential"' | sort -u
```
Windows PowerShell:
```powershell
curl.exe -sL "https://{{DOMAIN}}/authors/{{AUTHOR_SLUG}}" | Select-String -Pattern '"@type":\s*"(Person|ProfilePage)"|"sameAs"|"jobTitle"|"hasCredential"' -AllMatches | ForEach-Object { $_.Matches.Value } | Sort-Object -Unique
```

**Pass if** every author has a page with photo, role, relevant experience or qualifications that a reader could verify, links to their other professional profiles, a list of their articles, and Person markup.

**Impact** High

**Fix**
1. Build `/authors/{{AUTHOR_SLUG}}` with: name, photo, role, 3 to 6 sentences on relevant experience, verifiable qualifications (licence number and issuing body where public), links to professional profiles, and their latest articles.
2. Add this JSON-LD (remove any line you cannot back up):
   ```html
   <script type="application/ld+json">
   {
     "@context": "https://schema.org",
     "@type": "ProfilePage",
     "mainEntity": {
       "@type": "Person",
       "@id": "https://{{DOMAIN}}/authors/{{AUTHOR_SLUG}}#person",
       "name": "{{AUTHOR_FULL_NAME}}",
       "url": "https://{{DOMAIN}}/authors/{{AUTHOR_SLUG}}",
       "image": "{{AUTHOR_PHOTO_URL}}",
       "jobTitle": "{{JOB_TITLE}}",
       "worksFor": { "@type": "Organization", "name": "{{ORG_NAME}}", "url": "https://{{DOMAIN}}/" },
       "knowsAbout": ["{{TOPIC_1}}", "{{TOPIC_2}}"],
       "hasCredential": {
         "@type": "EducationalOccupationalCredential",
         "credentialCategory": "{{CREDENTIAL_CATEGORY, e.g. license or degree}}",
         "name": "{{CREDENTIAL_NAME}}",
         "recognizedBy": { "@type": "Organization", "name": "{{ISSUING_BODY}}" }
       },
       "sameAs": ["{{PROFILE_URL_1}}", "{{PROFILE_URL_2}}"]
     }
   }
   </script>
   ```
3. Structured data helps machines connect the person across the web; it is not a ranking shortcut and does not replace visible facts (rule of thumb: if it is not on the page, do not put it in the markup).
4. Keep an `/authors` index page that lists everyone.

**Confirm** Rich Results Test (https://search.google.com/test/rich-results) shows the ProfilePage detected without errors, and the visible page shows every fact that the markup claims.

**Source** https://developers.google.com/search/docs/appearance/structured-data/profile-page ; https://developers.google.com/search/docs/appearance/structured-data/article

### T1.11 Have qualified people review advice that could cause harm

**Test** (copy-paste) For each YMYL page from T1.2, look for a visible "Reviewed by" line naming a person whose qualification fits the topic (for example a licensed professional for medical, legal or tax content), with a review date.

**Pass if** every YMYL page with advice has a named, suitably qualified reviewer and a review date, and the reviewer really read the page.

**Impact** High

**Fix**
1. Recruit reviewers with verifiable credentials in the topic. Give each an author page (T1.10).
2. Keep a review log: URL, reviewer, date, changes requested, changes made.
3. Show the line under the byline:
   ```html
   <p class="reviewed">Medically reviewed by <a href="https://{{DOMAIN}}/authors/{{REVIEWER_SLUG}}">{{REVIEWER_FULL_NAME}}, {{CREDENTIAL}}</a> on <time datetime="{{YYYY-MM-DD}}">{{HUMAN_DATE}}</time></p>
   ```
4. Optional markup on the page: add `"reviewedBy": { "@type": "Person", "name": "{{REVIEWER_FULL_NAME}}", "url": "{{REVIEWER_PAGE}}" }` to a `WebPage` node. This is a schema.org property; Google does not list it as a rich result feature, so treat it as a clarity aid only.
5. Never display a reviewer who did not review the page.

**Confirm** Review log has a row for every YMYL URL; the review dates on pages match the log.

**Source** Search Quality Rater Guidelines (expertise for YMYL): https://guidelines.raterhub.com/searchqualityevaluatorguidelines.pdf ; https://schema.org/reviewedBy

### T1.12 Show first-hand experience, not just summaries

**Test** (copy-paste) Open the 5 most-visited review, comparison or how-to pages. For each, count proof of real use: original photos or video of the actual product or place, measurements or test results you took, specific details only a user would know, what went wrong, how long you used it.

**Pass if** each page has at least two kinds of first-hand proof (rule of thumb) and says how the testing was done.

**Impact** High

**Fix**
1. Add a "How we tested" box to every review:
   ```text
   How we tested: {{AUTHOR_FULL_NAME}} used the {{PRODUCT}} for {{DURATION}} at {{SETTING}}.
   We measured {{METRICS}} with {{TOOLS}}. We bought it ourselves / {{BRAND}} lent it to us (see disclosure).
   What we did not test: {{LIMITS}}.
   ```
2. Replace manufacturer images with your own photos or video of the actual item where you can.
3. Include drawbacks and who should not buy. Pages that only praise read like ads.
4. If you have not used the thing, do not write as if you have. Write a clearly labelled roundup of others' findings and cite them.

**Confirm** Each sampled page now has the box, original media, and at least one stated downside.

**Source** https://developers.google.com/search/docs/specialty/ecommerce/write-high-quality-reviews ; https://developers.google.com/search/docs/fundamentals/creating-helpful-content

### T1.13 Cite sources for facts that matter

**Test** (copy-paste)

macOS/Linux:
```bash
curl -sL "{{URL}}" | grep -Eo 'href="https?://[^"]+"' | grep -v "{{DOMAIN}}" | sort -u | head -40
```
Windows PowerShell:
```powershell
curl.exe -sL "{{URL}}" | Select-String -Pattern 'href="https?://[^"]+"' -AllMatches | ForEach-Object { $_.Matches.Value } | Where-Object { $_ -notmatch '{{DOMAIN}}' } | Sort-Object -Unique | Select-Object -First 40
```

**Pass if** statistics, medical, legal, financial and scientific claims link to the primary source (study, law, official statistics, manufacturer spec), not to another blog that repeats it.

**Impact** High

**Fix**
1. Go through the page claim by claim. For each number or rule, add the original source in-line, close to the claim.
2. Prefer primary sources: government agencies, standards bodies, peer-reviewed papers, original datasets, official documentation.
3. Add a short "Sources" list at the end with title, publisher and date checked:
   ```text
   Sources (checked {{YYYY-MM-DD}}):
   - {{TITLE}}, {{PUBLISHER}}, {{URL}}
   ```
4. Remove claims you cannot source or test yourself.
5. Clear facts with sources are also easier for AI assistants to quote and attribute (rule of thumb).

**Confirm** Re-run the test: the external links list contains primary sources and the count of unsourced numbers on the page is zero.

**Source** https://developers.google.com/search/docs/fundamentals/creating-helpful-content ; Search Quality Rater Guidelines: https://guidelines.raterhub.com/searchqualityevaluatorguidelines.pdf

### T1.14 Research the site's and authors' reputation

**Test** (copy-paste) Run these searches in Google and Bing (replace placeholders) and read the first two pages of results:
```text
"{{BRAND}}" reviews -site:{{DOMAIN}}
"{{BRAND}}" complaints OR scam OR lawsuit
"{{AUTHOR_FULL_NAME}}" {{TOPIC}}
"{{DOMAIN}}" -site:{{DOMAIN}}
```
Also check relevant independent review sites, consumer-protection bodies, news coverage and professional registers for the authors' licences.

**Pass if** independent sources describe the business and its authors as legitimate, and any serious complaint has a visible, fair response.

**Impact** Medium

**Fix**
1. Record findings in the audit: source, date, what it says, positive or negative.
2. Fix real problems first (refunds, service, wrong information), then reply publicly and politely where the platform allows.
3. Make sure licence numbers and memberships claimed on the site match public registers. Remove anything that does not.
4. Earn independent mentions honestly: publish original data, help journalists with real expertise, join real professional bodies. Do not buy reviews, mentions or awards.

**Confirm** Re-run the searches each quarter; log changes in the project notes.

**Source** Search Quality Rater Guidelines (reputation research): https://guidelines.raterhub.com/searchqualityevaluatorguidelines.pdf

### T1.15 Show accurate dates, and only change them for real updates

**Test** (copy-paste)

macOS/Linux:
```bash
curl -sL "{{URL}}" | grep -Eo '"date(Published|Modified)":\s*"[^"]+"|<time[^>]*datetime="[^"]+"' | sort -u
```
Windows PowerShell:
```powershell
curl.exe -sL "{{URL}}" | Select-String -Pattern '"date(Published|Modified)":\s*"[^"]+"|<time[^>]*datetime="[^"]+"' -AllMatches | ForEach-Object { $_.Matches.Value } | Sort-Object -Unique
```

**Pass if** the visible date and the structured-data dates agree, include a time zone in markup, and the "Updated" date only moves when the content changed meaningfully.

**Impact** Medium

**Fix**
1. Show a visible, labelled date near the title: "Published {{DATE}}" and, if different, "Updated {{DATE}}".
2. Add matching ISO 8601 dates in Article markup:
   ```json
   "datePublished": "{{YYYY-MM-DD}}T{{HH:MM}}:00{{+HH:MM}}",
   "dateModified": "{{YYYY-MM-DD}}T{{HH:MM}}:00{{+HH:MM}}"
   ```
3. Remove other confusing dates from the main content area (for example, "related post" dates right next to the title).
4. Turn off any plugin that rewrites dates on every save or every day. Changing a date without substantial changes is something Google's helpful content guidance tells you not to do.
5. For a big update, add a one-line change note: "Updated {{DATE}}: {{WHAT_CHANGED}}".

**Confirm** Re-run the test: dates match; Rich Results Test shows the dates with no warnings.

**Source** https://developers.google.com/search/docs/appearance/publication-dates ; https://developers.google.com/search/docs/fundamentals/creating-helpful-content

### T1.16 Publish an editorial policy you actually follow

**Test** (copy-paste)
```bash
curl -s -o /dev/null -w "%{http_code}\n" -L "https://{{DOMAIN}}/editorial-policy"
```
```powershell
curl.exe -s -o NUL -w "%{http_code}" -L "https://{{DOMAIN}}/editorial-policy"
```
Then check that it is linked from the About page and the footer.

**Pass if** a policy page exists, is linked, and describes how content is created, checked, funded, and updated, including any use of AI.

**Impact** Medium

**Fix**
1. Create `/editorial-policy` from this outline:
   ```text
   # How we create content at {{BRAND}}
   1. Who writes: {{STAFF / FREELANCERS / CONTRIBUTORS}}, all named with author pages.
   2. Who reviews: {{EDITOR_ROLE}} edits every piece; {{QUALIFIED_REVIEWERS}} review {{YMYL_TOPICS}}.
   3. How we research: primary sources first, {{TESTING_METHOD}}, interviews with {{WHO}}.
   4. Use of AI and automation: {{EXACT_DESCRIPTION, e.g. "we use AI to suggest outlines; people write, check and approve every page"}}.
   5. Independence: advertisers and affiliate partners do not see or approve content before it is published.
   6. How we make money: {{REVENUE_SOURCES}}. See {{DISCLOSURE_PAGE_URL}}.
   7. Keeping content current: we review {{TOPIC_GROUP}} every {{INTERVAL}}.
   8. Corrections: see {{CORRECTIONS_URL}}.
   9. Contact the editor: {{EDITOR_EMAIL}}.
   ```
2. Only write what the team really does. A policy that is not followed is worse than none.
3. Link it from About, footer, and the author box.

**Confirm** The URL returns 200, is linked, and a random article shows signs of the process (byline, reviewer, sources).

**Source** https://developers.google.com/search/docs/fundamentals/creating-helpful-content ("How" and "Why" sections)

### T1.17 Fix mistakes in the open

**Test** (copy-paste) Look for a corrections page or section and for correction notes on updated articles:

macOS/Linux:
```bash
curl -sL "https://{{DOMAIN}}/editorial-policy" | grep -Eio 'correction[s]?|report an error|fact-check' | sort | uniq -c
```
Windows PowerShell:
```powershell
curl.exe -sL "https://{{DOMAIN}}/editorial-policy" | Select-String -Pattern 'corrections?|report an error|fact-check' -AllMatches | ForEach-Object { $_.Matches.Value } | Group-Object
```

**Pass if** readers can report an error, and corrected pages carry a dated note saying what changed.

**Impact** Medium

**Fix**
1. Add a corrections section to the editorial policy:
   ```text
   Corrections: if you find a mistake, email {{CORRECTIONS_EMAIL}} or use {{FORM_URL}}. We check every report within {{DAYS}} working days.
   When we fix a factual error we add a note at the end of the page with the date and what changed. We do not silently change facts.
   ```
2. Use this note on pages:
   ```html
   <p class="correction"><strong>Correction, <time datetime="{{YYYY-MM-DD}}">{{HUMAN_DATE}}</time>:</strong> An earlier version said {{OLD_CLAIM}}. The correct figure is {{NEW_CLAIM}}, per {{SOURCE}}.</p>
   ```
3. Add a "Report an error" link in the article footer.

**Confirm** Send a test report and check the stated response time is met.

**Source** Search Quality Rater Guidelines (trust and accuracy): https://guidelines.raterhub.com/searchqualityevaluatorguidelines.pdf

### T1.18 Follow Google's review-snippet rules

**Test** (copy-paste)

macOS/Linux:
```bash
curl -sL "https://{{DOMAIN}}/" | grep -Eo '"@type":\s*"(AggregateRating|Review|LocalBusiness|Organization)"' | sort | uniq -c
```
Windows PowerShell:
```powershell
curl.exe -sL "https://{{DOMAIN}}/" | Select-String -Pattern '"@type":\s*"(AggregateRating|Review|LocalBusiness|Organization)"' -AllMatches | ForEach-Object { $_.Matches.Value } | Group-Object
```

**Pass if** rating markup appears only for reviews visible on the same page, about a specific item (product, recipe, book and similar), and not as self-serving star ratings for your own business on your own site.

**Impact** Medium

**Fix**
1. Remove `AggregateRating` or `Review` markup that describes your own `LocalBusiness` or `Organization` on your own site, and any reviews copied from other sites. Google does not show stars for these self-serving reviews.
2. Keep rating markup only where the ratings are shown to the user on that page and come from real users or a real editorial review.
3. Make the marked-up numbers exactly match what is visible.

**Confirm** Rich Results Test shows no review warnings; Search Console > Enhancements > Review snippets shows no invalid items.

**Source** https://developers.google.com/search/docs/appearance/structured-data/review-snippet ; https://developers.google.com/search/docs/appearance/structured-data/sd-policies

## Owner-friendly explanations

- **Why does Google care who I am?** People are more careful with advice from strangers. Search engines and AI assistants try to behave like a careful reader, so a site that shows real people, real contact details and real credentials is easier to trust and easier to recommend.
- **Is E-E-A-T a score I can raise?** No. It is a way Google's human raters describe quality. There is no single E-E-A-T number. The plays make the trust your business already has visible, and fix things that would make a careful reader doubt you.
- **What is YMYL?** "Your Money or Your Life": topics where bad information could hurt someone's health, money, safety or rights. These pages need more proof: qualified authors, expert review, sources and dates.
- **Do I really need disclosures on every page?** If you earn money from a link or a free product, yes, near the recommendation. A footer link alone does not meet the FTC's "hard to miss" standard.
- **Can I ask customers for reviews?** Yes, ask everyone and accept what they write. Do not pay for good reviews, hide bad ones, or write them yourself.
- **We use AI to write. Is that banned?** No. What Google acts against is mass-producing pages to game search, by any method. Keep a human responsible for every page, check facts, add real experience, and say how you work in your editorial policy.
- **Why should the date not change every week?** Because readers and search engines use it to judge freshness. A date that moves without real changes is misleading.

## Sources (checked 2026-12-12)

- Google Search Central, Creating helpful, reliable, people-first content: https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- Google Search Central blog, Our latest update to the quality rater guidelines: E-A-T gets an extra E for Experience (Dec 2022): https://developers.google.com/search/blog/2022/12/google-raters-guidelines-e-e-a-t
- Search Quality Rater Guidelines (current PDF): https://guidelines.raterhub.com/searchqualityevaluatorguidelines.pdf
- Google Search Central, Spam policies for Google web search (scaled content abuse, expired domain abuse, site reputation policy, thin affiliation): https://developers.google.com/search/docs/essentials/spam-policies
- Google Search Central, Guidance on using generative AI content: https://developers.google.com/search/docs/fundamentals/using-gen-ai-content
- Google Search Central, A guide to Google Search ranking systems: https://developers.google.com/search/docs/appearance/ranking-systems-guide
- Google Search Central, Influence the byline dates in Google Search: https://developers.google.com/search/docs/appearance/publication-dates
- Google Search Central, Article structured data: https://developers.google.com/search/docs/appearance/structured-data/article
- Google Search Central, ProfilePage structured data: https://developers.google.com/search/docs/appearance/structured-data/profile-page
- Google Search Central, Review snippet structured data: https://developers.google.com/search/docs/appearance/structured-data/review-snippet
- Google Search Central, Write high quality reviews: https://developers.google.com/search/docs/specialty/ecommerce/write-high-quality-reviews
- Google Search Central, Qualify your outbound links (rel="sponsored"): https://developers.google.com/search/docs/crawling-indexing/qualify-outbound-links
- FTC, FTC's Endorsement Guides: What People Are Asking: https://www.ftc.gov/business-guidance/resources/ftcs-endorsement-guides
- FTC, Endorsements, Influencers, and Reviews: https://www.ftc.gov/business-guidance/advertising-marketing/endorsements-influencers-reviews
- FTC, The Consumer Reviews and Testimonials Rule: Questions and Answers: https://www.ftc.gov/business-guidance/resources/consumer-reviews-testimonials-rule-questions-answers
- schema.org, reviewedBy: https://schema.org/reviewedBy
