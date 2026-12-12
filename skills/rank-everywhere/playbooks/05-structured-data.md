# 05 Structured data: label your pages in a language machines read

**Pillar:** Understandable

**Why this matters:** Structured data is a small block of code that tells search engines exactly what a page is: a product with a price, an article by a named author, a business at an address. Google uses it to understand pages and to show richer results such as product prices, ratings and event dates, but only for the types it still supports and only when the code matches what visitors see.

How to use this file: run each play's **Test** on the page you are auditing. Replace `https://example.com/page` with the real address. The macOS/Linux commands need `curl` and `python3`. The Windows commands use PowerShell with `curl.exe` (the real curl). Every template uses `{{PLACEHOLDERS}}`: replace each one with real facts from the page or the owner. Never invent a rating, price, address, date or review. If a value is unknown, delete that property rather than guess. Note: `curl` sees only the HTML the server sends. If the site adds structured data with JavaScript, use the Rich Results Test or Search Console URL Inspection, which render the page.

## Plays

### U2.1 Markup tells the truth and follows the guidelines

**Test** (copy-paste)
1. Open the page in a browser.
2. Run the extraction command from U2.2 and read every value in the JSON-LD.
3. For each value (name, price, rating, review count, author, date, address, event date), find the same fact on the visible page.
4. In Search Console, open **Security & Manual actions** > **Manual actions**.

**Pass if** every marked-up fact is visible to visitors on that same page and is accurate, and there is no structured data manual action.

**Impact** Critical

**Fix**
1. Remove markup for anything a visitor cannot see on the page (hidden reviews, prices that differ from the page, made-up ratings).
2. Make the page and the markup use the same source of data, so a price change updates both.
3. Mark up the page's main item, not every item mentioned in passing. Do not mark up content that is not what the page is about, for example Event markup for a coupon or Product markup on a category page.
4. If you received a manual action, fix every affected page, then click **Request review** in the Manual actions report and explain what you changed.

**Confirm** Manual actions report shows "No issues detected". Re-run U2.2 and compare values to the page once more.

**Source** https://developers.google.com/search/docs/appearance/structured-data/sd-policies

### U2.2 JSON-LD is present and is valid JSON

**Test** (copy-paste)
macOS/Linux:
```bash
curl -sL https://example.com/page | python3 -c '
import sys, re, json
h = sys.stdin.read()
blocks = re.findall(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", h, re.S | re.I)
print("JSON-LD blocks found:", len(blocks))
for i, b in enumerate(blocks):
    try:
        d = json.loads(b)
        items = d if isinstance(d, list) else d.get("@graph", [d])
        print(i, "OK", [x.get("@type") for x in items])
    except Exception as e:
        print(i, "INVALID JSON:", e)
'
```
Windows PowerShell:
```powershell
$h = (curl.exe -sL https://example.com/page) -join "`n"
$ms = [regex]::Matches($h, '(?is)<script[^>]*application/ld\+json[^>]*>(.*?)</script>')
"JSON-LD blocks found: " + $ms.Count
foreach ($m in $ms) {
  try { $j = $m.Groups[1].Value | ConvertFrom-Json; if ($j.'@graph') { $j = $j.'@graph' }; "OK: " + (($j | ForEach-Object { $_.'@type' }) -join ', ') }
  catch { "INVALID JSON: " + $_.Exception.Message }
}
```

**Pass if** at least one block is found on pages that should have markup, every block prints OK, and the types listed fit the page.

**Impact** High

**Fix**
1. Use JSON-LD. Google supports JSON-LD, Microdata and RDFa, and recommends JSON-LD because it is the easiest to add and maintain.
2. Put it in a `<script type="application/ld+json">` tag in the `<head>` or `<body>`. Plain HTML example, pasted just before `</head>`:
```html
<script type="application/ld+json">
{ "@context": "https://schema.org", "@type": "Organization", "@id": "{{HOME_URL}}#organization", "name": "{{ORGANIZATION_NAME}}", "url": "{{HOME_URL}}", "logo": "{{LOGO_IMAGE_URL}}" }
</script>
```
   Never put the text `</script>` inside the JSON; write any `<` in a value as `\u003c`. Edit in a code editor, not a word processor.
3. Common JSON errors: a trailing comma after the last item, curly quotes instead of straight `"` quotes, unescaped `"` inside text, and comments (JSON allows none).
4. Always include `"@context": "https://schema.org"` and an `@type`.
5. Do not output the same type twice from two tools (for example a theme and a plugin both adding Organization). Keep one source.

**Confirm** Re-run the test. Then paste the URL into the Rich Results Test (U2.3).

**Source** https://developers.google.com/search/docs/appearance/structured-data/intro-structured-data

### U2.3 Validate with both official tools and watch Search Console

**Test** (copy-paste)
1. Open https://search.google.com/test/rich-results, paste the page URL, and run the test. Note "valid items", "items with warnings" and errors.
2. Open https://validator.schema.org/, paste the same URL, and run it. This checks schema.org vocabulary for every type, including types Google does not show as rich results.
3. In Search Console, open **Shopping** or **Enhancements** in the left menu and look at each structured data report (for example Products, Merchant listings, Breadcrumbs, Videos, Events, Review snippets).

**Pass if** the Rich Results Test shows the expected rich result type with no errors, the Schema Markup Validator shows no errors, and the Search Console reports show no invalid items for that type.

**Impact** High

**Fix**
1. Fix every **error** first: errors make the item ineligible for the rich result.
2. Then fix **warnings** for recommended properties when you have the real data. Missing recommended properties do not block eligibility.
3. If the Rich Results Test sees the markup but `curl` does not, the markup is added by JavaScript. That works for Google, but server-side output is more reliable, and Google notes that JavaScript-added product markup can make shopping crawls less frequent and less reliable.
4. After fixing a group of pages, click **Validate fix** in the matching Search Console report.

**Confirm** Re-run both tools. Search Console's validation moves to "Passed" after Google recrawls the pages.

**Source** https://developers.google.com/search/docs/appearance/structured-data and https://validator.schema.org/ and https://support.google.com/webmasters/answer/7552505

### U2.4 Use types Google still shows, and drop expectations for retired ones

**Test** (copy-paste)
Run U2.2 and list the `@type` values. Compare them with this status list, checked against Google's search gallery and updates log on 2026-12-12:

| Markup | Status in Google Search |
|---|---|
| Article, Breadcrumb, Carousel, Course list, Discussion forum, Education Q&A, Employer aggregate rating, Event, Image metadata, Job posting, Local business, Math solver, Movie, Organization, Product, Profile page, Q&A, Recipe, Review snippet, Software app, Speakable, Subscription and paywalled content, Vacation rental, Video | Listed in the search gallery |
| Dataset | Used for Google Dataset Search only (clarified 2025-11-05) |
| BreadcrumbList | Breadcrumbs show in desktop results only (docs updated 2025-01-22) |
| HowTo | Rich result removed from mobile in August 2023 and from desktop on 2023-09-13 |
| FAQPage | Limited to well-known government and health sites in August 2023; stopped appearing in Google Search on 2026-05-07; documentation since removed |
| Sitelinks search box (WebSite `potentialAction` SearchAction) | Stopped showing on 2024-11-21 worldwide; docs removed 2024-11-29 |
| Course info, Estimated salary, Learning video, Special announcement, Vehicle listing | Phase-out announced 2025-06-12; docs removed 2025-09-09 |
| Book actions, ClaimReview | Phase-out from Search results announced 2025-06-12 |
| Practice problem | Docs removed 2026-01-06 |

**Pass if** the page's main markup is a type from the first rows, and nobody on the team expects a visible rich result from a retired type.

**Impact** High

**Fix**
1. Put your effort into types in the search gallery that fit the page (Product, Article, LocalBusiness, Event, Video, Breadcrumb, Review snippet, and so on).
2. Retired markup does no harm and Google says there is no need to rush to remove it. Remove it when you next edit the template if it adds maintenance work. Keep `WebSite` markup itself, because site names still use it (U2.6).
3. Keep FAQ or HowTo content on the page if it helps readers; only the special search display is gone. Recheck the updates log before promising any rich result to a client: https://developers.google.com/search/updates

**Confirm** Re-run U2.2. The Rich Results Test should list detected rich result types that match your plan.

**Source** https://developers.google.com/search/docs/appearance/structured-data/search-gallery and https://developers.google.com/search/updates and https://developers.google.com/search/blog/2023/08/howto-faq-changes and https://developers.google.com/search/blog/2024/10/sitelinks-search-box

### U2.5 Product markup for pages that sell (merchant listings)

**Test** (copy-paste)
Run U2.2 on a product page, then run the Rich Results Test. Look for "Merchant listings" (pages where you can buy) or "Product snippets" (review pages that do not sell).

**Pass if** a buyable product page shows a valid Merchant listing item with `name`, `image`, and an `Offer` with `price` above zero and `priceCurrency`.

**Impact** High (for shops)

**Fix**
1. Required for merchant listings: `Product.name`, `Product.image`, `Product.offers` as an `Offer` with `price` (greater than zero) and `priceCurrency` (three-letter ISO 4217 code).
2. Add recommended properties you really have: `brand`, a GTIN or `sku`/`mpn`, `availability`, `itemCondition`, `url`, `shippingDetails`, `hasMerchantReturnPolicy`.
3. Shipping and return policies can be set once at the Organization level (U2.7); offer-level values override them.
4. Template (one product, one offer):
```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "@id": "{{PRODUCT_URL}}#product",
  "name": "{{PRODUCT_NAME}}",
  "image": ["{{IMAGE_URL_1X1}}", "{{IMAGE_URL_4X3}}", "{{IMAGE_URL_16X9}}"],
  "description": "{{PRODUCT_DESCRIPTION}}",
  "sku": "{{SKU}}",
  "gtin13": "{{GTIN13}}",
  "brand": { "@type": "Brand", "name": "{{BRAND_NAME}}" },
  "offers": {
    "@type": "Offer",
    "url": "{{PRODUCT_URL}}",
    "price": "{{PRICE_NUMBER_ONLY}}",
    "priceCurrency": "{{ISO_4217_CURRENCY}}",
    "availability": "https://schema.org/{{InStock_OR_OutOfStock_OR_PreOrder}}",
    "itemCondition": "https://schema.org/{{NewCondition_OR_UsedCondition_OR_RefurbishedCondition}}",
    "seller": { "@id": "{{HOME_URL}}#organization" }
  }
}
```
5. Use the product snippet variant (no buy button, `Offer` or `AggregateOffer` allowed, price may be zero) on editorial review pages that do not sell.
6. Render the markup in the server HTML when you can (see U2.3, step 3).

**Confirm** Rich Results Test shows a valid "Merchant listings" item. Search Console > **Shopping** > **Merchant listings** report shows the page as valid after recrawl.

**Source** https://developers.google.com/search/docs/appearance/structured-data/merchant-listing and https://developers.google.com/search/docs/appearance/structured-data/product-snippet

### U2.6 WebSite on the home page (site name)

**Test** (copy-paste)
Run U2.2 on the home page (`https://example.com/`). Look for a block with `"@type": "WebSite"`.

**Pass if** the home page has `WebSite` markup whose `name` is the site's real, consistently used name and whose `url` is the home page.

**Impact** Medium

**Fix**
1. Add this to the home page only:
```json
{
  "@context": "https://schema.org",
  "@type": "WebSite",
  "@id": "{{HOME_URL}}#website",
  "name": "{{SITE_NAME}}",
  "alternateName": "{{SHORTER_OR_ACRONYM_NAME}}",
  "url": "{{HOME_URL}}",
  "publisher": { "@id": "{{HOME_URL}}#organization" }
}
```
2. Use the same name in the home page title, logo text and Organization markup.
3. Delete `alternateName` if there is no real alternate name. A `potentialAction` SearchAction is no longer needed (U2.4).

**Confirm** Rich Results Test or Schema Markup Validator shows the WebSite item. Over the following weeks, search for the brand and check the site name shown above the result.

**Source** https://developers.google.com/search/docs/appearance/site-names

### U2.7 Organization on the home page

**Test** (copy-paste)
Run U2.2 on the home page and look for `"@type": "Organization"` or a more specific subtype such as `OnlineStore`, `NewsMediaOrganization` or a `LocalBusiness` type.

**Pass if** one Organization item describes the business with at least its real name, URL and logo, and its `sameAs` links point to profiles the business really owns.

**Impact** High

**Fix**
1. Add this to the home page (or one About page), filled only with true facts:
```json
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "@id": "{{HOME_URL}}#organization",
  "name": "{{LEGAL_OR_TRADING_NAME}}",
  "url": "{{HOME_URL}}",
  "logo": "{{LOGO_IMAGE_URL}}",
  "telephone": "{{PHONE_WITH_COUNTRY_CODE}}",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "{{STREET}}",
    "addressLocality": "{{CITY}}",
    "addressRegion": "{{REGION}}",
    "postalCode": "{{POSTCODE}}",
    "addressCountry": "{{ISO_COUNTRY_CODE}}"
  },
  "sameAs": ["{{OFFICIAL_PROFILE_URL_1}}", "{{OFFICIAL_PROFILE_URL_2}}"]
}
```
2. Use a crawlable logo image. Delete any property you cannot fill truthfully (for example `address` for an online-only business). Google lists no required Organization properties.

**Confirm** Schema Markup Validator shows one Organization with no errors. Rich Results Test lists "Organization" as detected.

**Source** https://developers.google.com/search/docs/appearance/structured-data/organization

### U2.8 Review snippets: real reviews only, no self-serving stars

**Test** (copy-paste)
1. Run U2.2 and look for `aggregateRating` or `review`.
2. Check what the rating is about (`itemReviewed` or the parent item) and who wrote the reviews.

**Pass if** ratings are about a product, recipe, book, course, event, software or similar item; they come from real users and are visible on the page; and a business is not marking up reviews of itself.

**Impact** High

**Fix**
1. Remove `aggregateRating` and `review` from your own `Organization` or `LocalBusiness` markup on your own site. Google treats reviews a business controls about itself as self-serving and does not show stars for them, including reviews copied in from a widget such as Google or Facebook reviews.
2. Keep ratings on items you sell or review, such as a `Product`, when those reviews come from real customers and are shown on the page.
3. Never include fake reviews or incentivized reviews without a clear disclosure.
4. Use one way to say what is reviewed: either nest the rating inside the item, or use `itemReviewed`, not both.
5. Template (nested inside the Product from U2.5; values must come from your real review data):
```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "{{PRODUCT_NAME}}",
  "aggregateRating": {
    "@type": "AggregateRating",
    "ratingValue": "{{AVERAGE_RATING}}",
    "bestRating": "{{BEST_POSSIBLE_RATING}}",
    "ratingCount": "{{NUMBER_OF_RATINGS}}"
  },
  "review": [{
    "@type": "Review",
    "author": { "@type": "Person", "name": "{{REVIEWER_NAME}}" },
    "reviewBody": "{{REVIEW_TEXT_AS_SHOWN_ON_PAGE}}",
    "reviewRating": { "@type": "Rating", "ratingValue": "{{RATING}}", "bestRating": "{{BEST_POSSIBLE_RATING}}" }
  }]
}
```

**Confirm** Rich Results Test shows "Review snippets" valid on product pages, and no rating on the home page Organization.

**Source** https://developers.google.com/search/docs/appearance/structured-data/review-snippet

### U2.9 Article markup with a real author

**Test** (copy-paste)
Run U2.2 on a blog post or news article. Check for `Article`, `BlogPosting` or `NewsArticle`, and look at `author`, `datePublished`, `dateModified`, `headline` and `image`.

**Pass if** the Article names every author shown on the page as a `Person` (or `Organization`) with a `url` to their author page, and the dates match the visible dates.

**Impact** High (for publishers)

**Fix**
1. Template:
```json
{
  "@context": "https://schema.org",
  "@type": "BlogPosting",
  "@id": "{{ARTICLE_URL}}#article",
  "mainEntityOfPage": "{{ARTICLE_URL}}",
  "headline": "{{ARTICLE_TITLE}}",
  "image": ["{{IMAGE_URL_1X1}}", "{{IMAGE_URL_4X3}}", "{{IMAGE_URL_16X9}}"],
  "datePublished": "{{PUBLISHED_ISO8601_WITH_TIMEZONE}}",
  "dateModified": "{{MODIFIED_ISO8601_WITH_TIMEZONE}}",
  "author": [{
    "@type": "Person",
    "@id": "{{AUTHOR_PAGE_URL}}#person",
    "name": "{{AUTHOR_NAME}}",
    "url": "{{AUTHOR_PAGE_URL}}"
  }],
  "publisher": { "@id": "{{HOME_URL}}#organization" }
}
```
2. Put only the person's name in `author.name`: no "By", no job title, no publisher name. Use `jobTitle` for job titles.
3. List each author as a separate object in the `author` array; do not put two names in one string.
4. Use `Person` for people and `Organization` for organizations. Write dates in ISO 8601 with a timezone, for example `2026-12-12T09:00:00+00:00`, and keep them equal to the visible dates (see playbook 03, U1.16).

**Confirm** Rich Results Test shows a valid "Articles" item. Check the dates and author names in the detected item.

**Source** https://developers.google.com/search/docs/appearance/structured-data/article

### U2.10 LocalBusiness for places people visit

**Test** (copy-paste)
Run U2.2 on the home, contact or location page. Look for `LocalBusiness` or a specific subtype such as `Restaurant`, `Dentist`, `AutoRepair` or `Store`.

**Pass if** each physical location has one LocalBusiness item with a correct `name` and full `address` that match the visible page and the business's other listings.

**Impact** High (for local businesses)

**Fix**
1. Required: `name` and `address`. Recommended: `telephone`, `url`, `geo`, `openingHoursSpecification`, `priceRange`, and `menu` or `servesCuisine` for food places.
2. Use the most specific subtype from schema.org that fits.
3. Template:
```json
{
  "@context": "https://schema.org",
  "@type": "{{SPECIFIC_LOCALBUSINESS_SUBTYPE}}",
  "@id": "{{LOCATION_PAGE_URL}}#localbusiness",
  "name": "{{BUSINESS_NAME}}",
  "url": "{{LOCATION_PAGE_URL}}",
  "telephone": "{{PHONE_WITH_COUNTRY_CODE}}",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "{{STREET}}",
    "addressLocality": "{{CITY}}",
    "addressRegion": "{{REGION}}",
    "postalCode": "{{POSTCODE}}",
    "addressCountry": "{{ISO_COUNTRY_CODE}}"
  },
  "geo": { "@type": "GeoCoordinates", "latitude": "{{LATITUDE}}", "longitude": "{{LONGITUDE}}" },
  "openingHoursSpecification": [{
    "@type": "OpeningHoursSpecification",
    "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
    "opens": "{{OPENS_HH:MM}}",
    "closes": "{{CLOSES_HH:MM}}"
  }],
  "parentOrganization": { "@id": "{{HOME_URL}}#organization" }
}
```
4. For several branches, give each branch its own page and its own LocalBusiness item. Do not add `aggregateRating` about yourself (see U2.8).
5. Keep the name, address and phone identical to the Google Business Profile.

**Confirm** Rich Results Test shows "Local business" detected with no errors.

**Source** https://developers.google.com/search/docs/appearance/structured-data/local-business

### U2.11 BreadcrumbList

**Test** (copy-paste)
Run U2.2 on a page two or more levels deep (for example a product inside a category). Look for `BreadcrumbList`.

**Pass if** the BreadcrumbList matches the visible breadcrumb trail on the page, positions start at 1 and increase by one, and each item (except optionally the last) has a working URL.

**Impact** Medium

**Fix**
1. Show a visible breadcrumb trail on the page first, then mark it up.
2. Template for a three-level trail (positions are numbers, not placeholders):
```json
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "{{LEVEL_1_NAME}}", "item": "{{LEVEL_1_URL}}" },
    { "@type": "ListItem", "position": 2, "name": "{{LEVEL_2_NAME}}", "item": "{{LEVEL_2_URL}}" },
    { "@type": "ListItem", "position": 3, "name": "{{CURRENT_PAGE_NAME}}" }
  ]
}
```
3. Use a path a person would follow (Home > Tables > Oak tables), not the raw URL folders if they differ. Expect the breadcrumb display on desktop only. Since January 2025 Google shows breadcrumbs in desktop results, not mobile.

**Confirm** Rich Results Test shows "Breadcrumbs" valid. Search Console > **Enhancements** > **Breadcrumbs** has no invalid items.

**Source** https://developers.google.com/search/docs/appearance/structured-data/breadcrumb

### U2.12 VideoObject for pages built around a video

**Test** (copy-paste)
Run U2.2 on a page whose main content is a video. Look for `VideoObject` with `name`, `thumbnailUrl` and `uploadDate`.

**Pass if** each important video has a VideoObject with the three required properties, the thumbnail URL loads, and the video is visible on the page.

**Impact** Medium

**Fix**
1. Required: `name`, `thumbnailUrl`, `uploadDate`. Recommended: `description`, `duration`, `contentUrl` (preferred) or `embedUrl`, `creator`, `expires`, `hasPart` for key moments, `regionsAllowed` or `ineligibleRegion`.
2. If you add a `creator` (or `author`), give it a `name`.
3. Template:
```json
{
  "@context": "https://schema.org",
  "@type": "VideoObject",
  "@id": "{{PAGE_URL}}#video",
  "name": "{{VIDEO_TITLE}}",
  "description": "{{VIDEO_DESCRIPTION}}",
  "thumbnailUrl": ["{{THUMBNAIL_URL}}"],
  "uploadDate": "{{UPLOAD_ISO8601_WITH_TIMEZONE}}",
  "duration": "{{ISO8601_DURATION_LIKE_PT4M30S}}",
  "contentUrl": "{{VIDEO_FILE_URL}}",
  "embedUrl": "{{PLAYER_URL}}",
  "creator": { "@type": "Person", "name": "{{CREATOR_NAME}}", "url": "{{CREATOR_PAGE_URL}}" }
}
```
4. Delete `contentUrl` or `embedUrl` if you do not have that value; one of the two is enough. Put the video on its own watch page if it is the main content, so Google can see it as the page's main video.

**Confirm** Rich Results Test shows "Videos" valid. Search Console > **Indexing** > **Video pages** lists the page as having an indexed video after recrawl.

**Source** https://developers.google.com/search/docs/appearance/structured-data/video and https://developers.google.com/search/docs/appearance/video

### U2.13 Event markup for in-person events

**Test** (copy-paste)
Run U2.2 on an event page. Look for `Event` (or a subtype like `MusicEvent`) with `name`, `startDate`, and `location` with an `address`.

**Pass if** the event takes place at a physical location, the markup has `name`, `startDate` and `location.address`, and the date and venue match the page.

**Impact** Medium (for event organizers and venues)

**Fix**
1. Only mark up events with a real-world location. Google's Event docs say virtual events with no real-world part are not supported, and online event properties were removed from the docs in June 2025.
2. Required: `name`, `startDate` (ISO 8601), `location` as a `Place` with `address`. Recommended: `location.name`, `endDate`, `eventStatus`, `image`, `description`, `offers`, `organizer`, `performer`.
3. Template:
```json
{
  "@context": "https://schema.org",
  "@type": "Event",
  "name": "{{EVENT_NAME}}",
  "startDate": "{{START_ISO8601_WITH_TIMEZONE}}",
  "endDate": "{{END_ISO8601_WITH_TIMEZONE}}",
  "eventStatus": "https://schema.org/{{EventScheduled_OR_EventPostponed_OR_EventCancelled_OR_EventRescheduled}}",
  "location": {
    "@type": "Place",
    "name": "{{VENUE_NAME}}",
    "address": {
      "@type": "PostalAddress",
      "streetAddress": "{{STREET}}",
      "addressLocality": "{{CITY}}",
      "postalCode": "{{POSTCODE}}",
      "addressCountry": "{{ISO_COUNTRY_CODE}}"
    }
  },
  "offers": {
    "@type": "Offer",
    "url": "{{TICKET_URL}}",
    "price": "{{PRICE_NUMBER_ONLY}}",
    "priceCurrency": "{{ISO_4217_CURRENCY}}",
    "availability": "https://schema.org/{{InStock_OR_SoldOut_OR_PreOrder}}"
  },
  "organizer": { "@type": "Organization", "name": "{{ORGANIZER_NAME}}", "url": "{{ORGANIZER_URL}}" }
}
```
4. When an event is cancelled or moved, update `eventStatus` (and `previousStartDate` for a reschedule) instead of deleting the page. One Event item per event date; do not mark up a long-running promotion as an event.

**Confirm** Rich Results Test shows "Events" valid. Search Console > **Enhancements** > **Events** has no invalid items.

**Source** https://developers.google.com/search/docs/appearance/structured-data/event

### U2.14 Connect items with @id and sameAs

**Test** (copy-paste)
Run U2.2 on the home page and on one inner page. Check whether the Organization, WebSite, Article author and Product seller refer to each other with the same `@id` values, and whether `sameAs` lists official profiles.

**Pass if** each real thing (the business, the site, each author) has one stable `@id` used everywhere it is mentioned, and `sameAs` contains only profiles that truly belong to it.

**Impact** Medium

**Fix**
1. Give each entity one permanent `@id`, built from a URL you control plus a fragment, for example `https://example.com/#organization` or `https://example.com/authors/sam-lee/#person`. An `@id` is a label, not a page that must exist.
2. Reference it elsewhere with `{ "@id": "..." }` instead of repeating all the details. Keep `@id` values the same across every page and deploy.
3. Combine items on one page with `@graph`:
```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": "{{HOME_URL}}#organization",
      "name": "{{ORGANIZATION_NAME}}",
      "url": "{{HOME_URL}}",
      "logo": "{{LOGO_IMAGE_URL}}",
      "sameAs": ["{{OFFICIAL_PROFILE_URL_1}}", "{{OFFICIAL_PROFILE_URL_2}}"]
    },
    {
      "@type": "WebSite",
      "@id": "{{HOME_URL}}#website",
      "name": "{{SITE_NAME}}",
      "url": "{{HOME_URL}}",
      "publisher": { "@id": "{{HOME_URL}}#organization" }
    }
  ]
}
```
4. In `sameAs`, list only accounts the owner controls or official reference pages about the entity (for example its official social profiles or a Wikipedia article about it). Confirm each link with the owner.

**Confirm** Schema Markup Validator shows the items with matching `@id` values and no errors.

**Source** https://schema.org/docs/datamodel.html and https://developers.google.com/search/docs/appearance/structured-data/organization and https://www.w3.org/TR/json-ld11/#node-identifiers

### U2.15 Add JSON-LD in Next.js App Router (escape "<")

**Test** (copy-paste)
Search the code:

macOS/Linux:
```bash
grep -rn "application/ld+json" app src 2>/dev/null
```
Windows PowerShell:
```powershell
Get-ChildItem -Recurse -Include *.tsx,*.jsx,*.ts,*.js -Path app,src -ErrorAction SilentlyContinue | Select-String -Pattern 'application/ld\+json'
```
Then run U2.2 against the deployed page.

**Pass if** JSON-LD is rendered with a plain `<script type="application/ld+json">` in a server component, the `<` character is escaped, and the block shows up in `curl` output.

**Impact** Medium

**Fix**
1. Render the script in `page.tsx` or `layout.tsx`, as the Next.js docs recommend. Use a native `<script>`, not `next/script`, because JSON-LD is data, not code to run.
2. Escape `<` as `\u003c` so text from your database cannot close the script tag (a cross-site scripting risk):
```tsx
// app/products/[id]/page.tsx
export default async function Page({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params
  const product = await getProduct(id) // your own data function

  const jsonLd = {
    '@context': 'https://schema.org',
    '@type': 'Product',
    name: product.name,
    image: product.images,
    description: product.description,
    offers: { '@type': 'Offer', price: product.price, priceCurrency: product.currency },
  }

  return (
    <section>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd).replace(/</g, '\\u003c') }}
      />
      {/* visible page content showing the same name, price and images */}
    </section>
  )
}
```
3. Build the object from the same data the page shows, so they never disagree (U2.1).
4. Optional: type it with the `schema-dts` package to catch property-name mistakes.

**Confirm** `curl` the deployed URL and run U2.2; the block should print OK. Then run the Rich Results Test.

**Source** https://nextjs.org/docs/app/guides/json-ld

### U2.16 Add JSON-LD in WordPress

**Test** (copy-paste)
1. Run U2.2 on a WordPress post and count blocks of the same `@type`.
2. In the WordPress admin, check **Plugins** for an SEO plugin that already outputs structured data, and check the theme for built-in markup.

**Pass if** there is one source of each type (no duplicate Organization or Article blocks), and the values match the page.

**Impact** Medium

**Fix**
1. If an SEO plugin already outputs schema, set it up there (site name, organization or person, logo, social profiles) instead of adding a second copy.
2. For a custom type, add a small site plugin. Create `wp-content/plugins/site-jsonld/site-jsonld.php`:
```php
<?php
/**
 * Plugin Name: Site JSON-LD
 */
add_action('wp_head', function () {
    if (!is_front_page()) { return; }
    $data = [
        '@context' => 'https://schema.org',
        '@type'    => 'Organization',
        '@id'      => home_url('/#organization'),
        'name'     => get_bloginfo('name'),
        'url'      => home_url('/'),
        'logo'     => '{{LOGO_IMAGE_URL}}',
    ];
    echo '<script type="application/ld+json">' . wp_json_encode($data, JSON_UNESCAPED_SLASHES | JSON_HEX_TAG) . "</script>\n";
});
```
3. Replace `{{LOGO_IMAGE_URL}}` with the real logo URL, then activate the plugin in **Plugins**.
4. `JSON_HEX_TAG` turns `<` and `>` into `\u003C` and `\u003E`, so text cannot break out of the script tag. Use a plugin rather than editing the theme's `functions.php`, so a theme update does not wipe it.

**Confirm** Clear any page cache, run U2.2, and run the Rich Results Test on the home page.

**Source** https://developer.wordpress.org/reference/hooks/wp_head/ and https://developer.wordpress.org/reference/functions/wp_json_encode/ and https://www.php.net/manual/en/json.constants.php

## Owner-friendly explanations

- **Structured data:** hidden labels in your page's code that tell search engines facts like "this is a product, it costs 45 dollars".
- **Schema.org:** the shared dictionary of labels (Product, Event, Organization) that search engines agreed to use.
- **JSON-LD:** the format Google recommends for writing those labels, a tidy block of code separate from the visible page.
- **Rich result:** a search result with extras, like star ratings, prices, dates or a thumbnail.
- **Merchant listing:** Google's term for a product result from a page where you can buy the item.
- **Self-serving review:** a business marking up reviews of itself on its own site; Google does not show stars for these.
- **@id:** a permanent name tag for one thing (your business, an author) so every page refers to the same thing.
- **sameAs:** a list of your official profiles elsewhere, so search engines can tell which accounts are really yours.
- **BreadcrumbList:** the "Home > Category > Page" trail, described in code.
- **Retired or deprecated feature:** a special result Google no longer shows; the code does no harm but brings no extra display.
- **Rich Results Test:** Google's free tool that checks which special results a page can get.
- **Schema Markup Validator:** a free checker for any schema.org code, including types Google does not show specially.
- **Manual action:** a penalty a Google reviewer applies when rules are broken, shown in Search Console.
- **Escaping "<":** writing the less-than sign in a safe coded form so the label block cannot be used to inject harmful code.

## Sources (checked 2026-12-12)

- Intro to structured data and general guidelines: https://developers.google.com/search/docs/appearance/structured-data/intro-structured-data , https://developers.google.com/search/docs/appearance/structured-data/sd-policies
- Search gallery (supported features): https://developers.google.com/search/docs/appearance/structured-data/search-gallery
- Google Search Central updates log (deprecations and dates): https://developers.google.com/search/updates
- Changes to HowTo and FAQ rich results (Aug 2023, updated Sept 2023): https://developers.google.com/search/blog/2023/08/howto-faq-changes
- Farewell, sitelinks search box (Oct 2024): https://developers.google.com/search/blog/2024/10/sitelinks-search-box
- Merchant listing and product snippet docs: https://developers.google.com/search/docs/appearance/structured-data/merchant-listing , https://developers.google.com/search/docs/appearance/structured-data/product-snippet
- Site names: https://developers.google.com/search/docs/appearance/site-names
- Organization: https://developers.google.com/search/docs/appearance/structured-data/organization
- Review snippet: https://developers.google.com/search/docs/appearance/structured-data/review-snippet
- Article: https://developers.google.com/search/docs/appearance/structured-data/article
- Local business: https://developers.google.com/search/docs/appearance/structured-data/local-business
- Breadcrumb: https://developers.google.com/search/docs/appearance/structured-data/breadcrumb
- Video: https://developers.google.com/search/docs/appearance/structured-data/video
- Event: https://developers.google.com/search/docs/appearance/structured-data/event
- Rich Results Test and Search Console rich result reports: https://search.google.com/test/rich-results , https://support.google.com/webmasters/answer/7552505
- Schema Markup Validator and schema.org data model: https://validator.schema.org/ , https://schema.org/docs/datamodel.html
- JSON-LD 1.1 node identifiers (W3C): https://www.w3.org/TR/json-ld11/#node-identifiers
- Next.js JSON-LD guide: https://nextjs.org/docs/app/guides/json-ld
- WordPress wp_head and wp_json_encode, PHP JSON_HEX_TAG: https://developer.wordpress.org/reference/hooks/wp_head/ , https://developer.wordpress.org/reference/functions/wp_json_encode/ , https://www.php.net/manual/en/json.constants.php
