# Playbook 01: Crawl and Index

**Pillar:** Findable

**Why this matters:** A search engine or AI assistant can only show a page it was allowed to fetch, could read, and chose to keep in its index. If any of those three steps fails, the best content on the site is invisible, so these checks come before anything about keywords or copy.

How to use: replace `{{SITE}}` with the origin (for example `https://example.com`) and `{{URL}}` with one full page address, run the plays in order (the first five catch most site-wide failures), and record Pass, Fail or Not applicable. In PowerShell type `curl.exe`, never `curl`, which is an alias for a different command.

## Plays

### F1.1 Site is not blocked in robots.txt

**Test** (copy-paste), macOS/Linux:
```bash
curl -s -o /dev/null -w "%{http_code}\n" {{SITE}}/robots.txt
curl -s {{SITE}}/robots.txt
```
Windows PowerShell:
```powershell
curl.exe -s -o NUL -w "%{http_code}`n" {{SITE}}/robots.txt
curl.exe -s {{SITE}}/robots.txt
```
Look for a group that applies to `*`, `Googlebot` or `Bingbot` and contains `Disallow: /` on its own.

**Pass if** robots.txt returns 200 (or 404 when you deliberately want no rules) and no group that applies to Googlebot or Bingbot disallows `/` or the folders that hold your real pages.

**Impact** Critical

**Fix**

1. Remove the blanket rule. A safe default for most sites is:
   ```text
   User-agent: *
   Allow: /
   Sitemap: https://example.com/sitemap.xml
   ```
2. Next.js App Router: create `app/robots.ts`.
   ```ts
   import type { MetadataRoute } from 'next'
   export default function robots(): MetadataRoute.Robots {
     return { rules: { userAgent: '*', allow: '/' }, sitemap: 'https://example.com/sitemap.xml' }
   }
   ```
3. WordPress: go to Settings, Reading and untick "Discourage search engines from indexing this site". From the command line: `wp option update blog_public 1`.
4. Static hosting or nginx: edit the `robots.txt` file in the web root. If a plugin, CDN rule or framework also writes one, keep only one source of truth.

**Confirm** Fetch `{{SITE}}/robots.txt` again, then open Google Search Console, Settings, robots.txt report, and check that the latest fetched version is the fixed one. In Bing Webmaster Tools use the robots.txt tester.

**Source** https://developers.google.com/search/docs/crawling-indexing/robots/intro , https://www.rfc-editor.org/rfc/rfc9309.html , https://nextjs.org/docs/app/api-reference/file-conventions/metadata/robots

### F1.2 No stray noindex in HTML or headers

**Test** (copy-paste), macOS/Linux:
```bash
curl -sI {{URL}} | grep -i "x-robots-tag"
curl -s {{URL}} | grep -io '<meta[^>]*name="\(robots\|googlebot\|bingbot\)"[^>]*>'
```
Windows PowerShell:
```powershell
curl.exe -sI {{URL}} | Select-String -Pattern "x-robots-tag"
curl.exe -s {{URL}} | Select-String -Pattern '<meta[^>]*name="(robots|googlebot|bingbot)"[^>]*>' -AllMatches | ForEach-Object { $_.Matches.Value }
```

**Pass if** no page you want in search shows `noindex` (or `none`) in a robots meta tag or in an `X-Robots-Tag` header.

**Impact** Critical

**Fix**

1. Find where the tag comes from: a theme setting, an SEO plugin, a layout file, or a server or CDN header rule.
2. Next.js App Router: in `app/layout.tsx` or the page's `metadata`, make sure indexing is allowed only in production.
   ```ts
   import type { Metadata } from 'next'
   const isProd = process.env.{{PRODUCTION_FLAG}} === 'true'
   export const metadata: Metadata = { robots: isProd ? { index: true, follow: true } : { index: false, follow: false } }
   ```
3. WordPress: check Settings, Reading (see F1.1), then the SEO plugin's per-post and per-post-type "show in search results" settings. In code, look for filters on `wp_robots`.
4. nginx: remove `add_header X-Robots-Tag` from production server blocks. Cloudflare: check Rules, Transform Rules, "Modify response header" for an `X-Robots-Tag` rule.
5. Remember: a page blocked in robots.txt cannot have its noindex read. If you want a page removed, allow crawling and use noindex, not a robots.txt block.

**Confirm** Re-run the test. In Search Console, URL Inspection, "Test live URL" should report indexing allowed. Then request indexing.

**Source** https://developers.google.com/search/docs/crawling-indexing/block-indexing , https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag , https://www.bing.com/webmasters/help/robots-meta-tags-and-attributes-that-bing-supports-5198d240

### F1.3 Staging and preview sites are not indexable

**Test** (copy-paste)

Search engines: type `site:{{STAGING_HOST}}` into Google and Bing. Then check the host directly.

macOS/Linux:
```bash
curl -sI https://{{STAGING_HOST}}/ | grep -iE "^(HTTP|x-robots-tag|www-authenticate)"
```
Windows PowerShell:
```powershell
curl.exe -sI https://{{STAGING_HOST}}/ | Select-String -Pattern "^(HTTP|x-robots-tag|www-authenticate)"
```

**Pass if** every staging, preview and test host either asks for a login (401) or sends `X-Robots-Tag: noindex`, and no staging pages show up in `site:` searches.

**Impact** High

**Fix**

1. Best option: put staging behind authentication. It keeps out both crawlers and the public.
2. nginx (staging server block only):
   ```nginx
   location / {
       auth_basic "Staging";
       auth_basic_user_file /etc/nginx/.htpasswd;
       add_header X-Robots-Tag "noindex, nofollow" always;
   }
   ```
3. Cloudflare: protect the staging hostname with Cloudflare Access, or add a Transform Rule that sets `X-Robots-Tag: noindex` when the hostname equals `{{STAGING_HOST}}`.
4. Next.js App Router: in `next.config.ts`, return the header for non-production builds only:
   `async headers() { return isProd ? [] : [{ source: '/:path*', headers: [{ key: 'X-Robots-Tag', value: 'noindex' }] }] }`
5. WordPress staging copies: set `blog_public` to 0 on staging only, and make sure your deploy process does not copy that option to production.
6. Do not rely on robots.txt alone: a disallowed URL can still be indexed without its content if other sites link to it. If staging pages are already indexed, keep the login or noindex in place and use the Search Console Removals tool for a quick temporary hide.

**Confirm** `site:{{STAGING_HOST}}` returns nothing after recrawl, and the header test shows 401 or noindex.

**Source** https://developers.google.com/search/docs/crawling-indexing/block-indexing , https://developers.google.com/search/docs/crawling-indexing/control-what-you-share , https://nginx.org/en/docs/http/ngx_http_auth_basic_module.html

### F1.4 Status codes tell the truth (real 404s, no soft 404s)

**Test** (copy-paste), macOS/Linux:
```bash
curl -s -o /dev/null -w "%{http_code}\n" {{URL}}
curl -s -o /dev/null -w "%{http_code}\n" {{SITE}}/this-page-should-not-exist-12345
```
Windows PowerShell:
```powershell
curl.exe -s -o NUL -w "%{http_code}`n" {{URL}}
curl.exe -s -o NUL -w "%{http_code}`n" {{SITE}}/this-page-should-not-exist-12345
```

**Pass if** real pages return 200 and the made-up address returns 404 or 410 (not 200, and not a redirect to the home page).

**Impact** High

**Fix**

1. Next.js App Router: when data is missing, call `notFound()` so the response is a real 404, and add `app/not-found.tsx` for a helpful message.
   ```ts
   import { notFound } from 'next/navigation'
   export default async function Page({ params }: { params: Promise<{ slug: string }> }) {
     const item = await getItem((await params).slug)
     if (!item) notFound()
     return <article>{item.title}</article>
   }
   ```
2. WordPress: core returns 404 for unknown URLs. If it does not, look for a plugin that redirects all 404s to the home page and turn that feature off.
3. nginx: never use a catch-all `try_files ... /index.html` for a site that is not a single-page app. For a single-page app, have the server return 404 for unknown routes, or add a `noindex` robots meta tag on the client-side "not found" view.
4. Return 503 (with a `Retry-After` header) during planned maintenance, not 200 or 404. Empty category or search-results pages that say "nothing found" should return 404 or carry noindex.

**Confirm** Search Console, Pages report: the "Soft 404" count falls over the following weeks. URL Inspection of a fixed URL shows the right status.

**Source** https://developers.google.com/crawling/docs/troubleshooting/http-status-codes , https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics , https://nextjs.org/docs/app/api-reference/functions/not-found

### F1.5 Redirects are permanent, short and go to the final address

**Test** (copy-paste), macOS/Linux:
```bash
for u in "http://example.com/" "http://www.example.com/" "https://www.example.com/"; do
  echo "== $u"; curl -sIL -o /dev/null -w "%{http_code} %{num_redirects} %{url_effective}\n" "$u"
  curl -sIL "$u" | grep -iE "^(HTTP|location)"
done
```
Windows PowerShell:
```powershell
foreach ($u in "http://example.com/","http://www.example.com/","https://www.example.com/") {
  "== $u"; curl.exe -sIL -o NUL -w "%{http_code} %{num_redirects} %{url_effective}`n" $u
  curl.exe -sIL $u | Select-String -Pattern "^(HTTP|location)"
}
```

**Pass if** every variant reaches the one preferred address in a single 301 or 308 hop, ending in 200.

**Impact** High

**Fix**

1. Pick one preferred host (with or without `www`) and HTTPS. Use 301 or 308 for moves that are permanent, 302 or 307 only for truly temporary ones.
2. nginx:
   ```nginx
   server { listen 80; server_name example.com www.example.com; return 301 https://example.com$request_uri; }
   server { listen 443 ssl; server_name www.example.com; # plus ssl_certificate lines
            return 301 https://example.com$request_uri; }
   ```
3. Next.js App Router, in `next.config.ts` (`permanent: true` sends 308):
   ```ts
   const nextConfig = { async redirects() { return [{ source: '/old-page', destination: '/new-page', permanent: true }] } }
   export default nextConfig
   ```
   Inside a server component or action, use `permanentRedirect('/new-page')` from `next/navigation`.
4. Cloudflare: Rules, Redirect Rules (single or bulk), status 301.
5. WordPress: change the address in Settings, General only if both "WordPress Address" and "Site Address" use the final host. For moved posts, WordPress core already redirects many changed slugs; for others use a redirect plugin or server rules.
6. Collapse chains so each old rule points straight to the final URL. Google generally follows up to 10 hops, but every hop wastes time (rule of thumb: aim for one). Update internal links, canonicals and the sitemap to the final URL so redirects are only a safety net.

**Confirm** Re-run the test: `num_redirects` is 0 or 1 for every variant. After a site move, use the Change of Address tool in Search Console and the Site Move tool in Bing Webmaster Tools.

**Source** https://developers.google.com/search/docs/crawling-indexing/301-redirects , https://developers.google.com/crawling/docs/troubleshooting/http-status-codes , https://nextjs.org/docs/app/api-reference/config/next-config-js/redirects , https://developers.cloudflare.com/rules/url-forwarding/

### F1.6 HTTPS everywhere, with a valid certificate

**Test** (copy-paste), macOS/Linux:
```bash
curl -sI https://example.com/ | grep -iE "^(HTTP|strict-transport-security)"
curl -s https://example.com/ | grep -o 'http://[^"'"'"' ]*' | sort -u | head -20
```
Windows PowerShell:
```powershell
curl.exe -sI https://example.com/ | Select-String -Pattern "^(HTTP|strict-transport-security)"
(curl.exe -s https://example.com/ | Select-String -Pattern 'http://[^"'' ]*' -AllMatches).Matches.Value | Sort-Object -Unique | Select-Object -First 20
```

**Pass if** the HTTPS page returns 200 with no certificate error, HTTP redirects to HTTPS (F1.5), and the page loads no scripts, styles or images over plain `http://`.

**Impact** High

**Fix**

1. Install a certificate that covers every hostname you serve (Let's Encrypt, your host's free certificate, or Cloudflare's edge certificate), and redirect all HTTP to HTTPS (F1.5).
2. Replace `http://` asset links with `https://` or relative paths. WordPress: update the two address fields in Settings, General to `https://`, then search and replace old URLs in content with `wp search-replace 'http://example.com' 'https://example.com' --dry-run` (remove `--dry-run` once the preview looks right, after a backup).
3. Add HSTS once HTTPS works everywhere. nginx: `add_header Strict-Transport-Security "max-age=31536000" always;` Start with a shorter max-age while testing; only add `includeSubDomains` when every subdomain supports HTTPS.
4. Cloudflare: SSL/TLS, set the mode to Full (strict), and turn on "Always Use HTTPS".

**Confirm** Chrome DevTools, Console shows no mixed-content warnings. Search Console's HTTPS report (under Experience) lists the pages as HTTPS.

**Source** https://web.dev/articles/enable-https , https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Strict-Transport-Security , https://developer.mozilla.org/en-US/docs/Web/Security/Mixed_content , https://developers.cloudflare.com/ssl/edge-certificates/additional-options/always-use-https/

### F1.7 Each page has one correct canonical

**Test** (copy-paste), macOS/Linux:
```bash
curl -s {{URL}} | grep -io '<link[^>]*rel="canonical"[^>]*>'
curl -sI {{URL}} | grep -i "^link:"
```
Windows PowerShell:
```powershell
(curl.exe -s {{URL}} | Select-String -Pattern '<link[^>]*rel="canonical"[^>]*>' -AllMatches).Matches.Value
curl.exe -sI {{URL}} | Select-String -Pattern "^link:"
```

**Pass if** there is exactly one canonical, it is an absolute HTTPS URL, it points to a page that returns 200 and is not noindexed, and on normal pages it points to the page itself.

**Impact** High

**Fix**

1. Common mistakes to remove: every page pointing to the home page, canonicals pointing to `http://` or to staging, two different canonicals (one from the theme, one from a plugin), and canonicals to redirected URLs.
2. Next.js App Router:
   ```ts
   // app/layout.tsx
   export const metadata = { metadataBase: new URL('https://example.com') }
   // app/blog/[slug]/page.tsx
   export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
     const { slug } = await params
     return { alternates: { canonical: `/blog/${slug}` } }
   }
   ```
3. WordPress: core prints a self-canonical on single posts and pages (`rel_canonical`). If an SEO plugin also prints one, make sure only one remains.
4. Static HTML: `<link rel="canonical" href="https://example.com/page/">` inside `<head>`.
5. For PDFs and other non-HTML files, send an HTTP header: `Link: <https://example.com/file.pdf>; rel="canonical"`. Keep the sitemap, internal links and hreflang on the same canonical URL.
6. Variants with tracking parameters (`?utm_source=`), a different trailing slash or different letter case must redirect to the main URL or carry its canonical. Next.js redirects the non-preferred slash style based on its `trailingSlash` setting; WordPress follows its permalink setting. For filter and sort URLs on shops, follow Google's faceted navigation guidance.

**Confirm** Search Console URL Inspection shows "User-declared canonical" and "Google-selected canonical" as the same URL.

**Source** https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls , https://developers.google.com/crawling/docs/faceted-navigation , https://nextjs.org/docs/app/api-reference/functions/generate-metadata

### F1.8 An XML sitemap exists, is valid and is listed in robots.txt

**Test** (copy-paste), macOS/Linux:
```bash
curl -s {{SITE}}/robots.txt | grep -i "^sitemap:"
curl -s -o /dev/null -w "%{http_code} %{content_type}\n" {{SITE}}/sitemap.xml
curl -s {{SITE}}/sitemap.xml | grep -c "<loc>"
```
Windows PowerShell:
```powershell
curl.exe -s {{SITE}}/robots.txt | Select-String -Pattern "^sitemap:"
curl.exe -s -o NUL -w "%{http_code} %{content_type}`n" {{SITE}}/sitemap.xml
(curl.exe -s {{SITE}}/sitemap.xml | Select-String -Pattern "<loc>" -AllMatches).Matches.Count
```
WordPress sites usually serve `/wp-sitemap.xml` (core) or a plugin's index instead.

**Pass if** the sitemap returns 200 with an XML content type, uses absolute canonical HTTPS URLs only, stays within 50,000 URLs and 50 MB uncompressed per file (use a sitemap index beyond that), and is referenced from robots.txt.

**Impact** High

**Fix**

1. Next.js App Router: `app/sitemap.ts`.
   ```ts
   import type { MetadataRoute } from 'next'
   export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
     const posts = await getAllPosts() // your data source
     return [
       { url: 'https://example.com/', lastModified: new Date('{{LAST_UPDATED_ISO}}') },
       ...posts.map((p) => ({ url: `https://example.com/blog/${p.slug}`, lastModified: p.updatedAt })),
     ]
   }
   ```
2. WordPress: core sitemaps live at `/wp-sitemap.xml` (since 5.5). If an SEO plugin provides its own, it normally disables core's; submit only the one that is live.
3. Static sites: generate the file at build time in the standard format (`<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">` with one `<url><loc>...</loc><lastmod>{{YYYY-MM-DD}}</lastmod></url>` per page) and upload it to the web root.
4. Only include URLs that return 200, are canonical and are indexable. Set `lastmod` only when the main content really changed. Google uses it when it is consistently accurate and ignores `priority` and `changefreq`.
5. Add `Sitemap: https://example.com/sitemap.xml` to robots.txt and submit it in Search Console and Bing Webmaster Tools.

**Confirm** Search Console, Sitemaps shows "Success" and a discovered URL count close to your real page count. Bing Webmaster Tools, Sitemaps shows the same.

**Source** https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap , https://nextjs.org/docs/app/api-reference/file-conventions/metadata/sitemap , https://developer.wordpress.org/reference/functions/wp_sitemaps_get_server/

### F1.9 robots.txt groups follow the standard

**Test** (copy-paste)

Read the whole file and check each group by hand.

macOS/Linux:
```bash
curl -s {{SITE}}/robots.txt | grep -inE "^(user-agent|allow|disallow|sitemap|crawl-delay|noindex|host):"
curl -s {{SITE}}/robots.txt | wc -c
```
Windows PowerShell:
```powershell
curl.exe -s {{SITE}}/robots.txt | Select-String -Pattern "^(user-agent|allow|disallow|sitemap|crawl-delay|noindex|host):"
(curl.exe -s {{SITE}}/robots.txt | Measure-Object -Character).Characters
```

**Pass if** every crawler you name gets the complete set of rules you intend for it, the file is well under 500 KiB, and it relies on no unsupported lines such as `noindex`.

**Impact** Medium

**Fix**

1. Know the matching rule from RFC 9309: a crawler obeys only the group whose `User-agent` line matches it most specifically. It does not also read the `*` group. So if you add a `User-agent: Googlebot` group, copy into it every rule from `*` that should still apply to Googlebot.
2. Inside a group, the rule with the longest matching path wins. If an `Allow` and a `Disallow` match with equal length, Google uses the less restrictive one (`Allow`).
3. `*` matches any run of characters and `$` anchors the end of the path: `Disallow: /*.pdf$`. Group order does not matter; two groups for the same crawler are merged.
4. Google ignores `crawl-delay` and `noindex` in robots.txt. Bing documents support for `crawl-delay`; for Google, slow crawling with server responses (503 or 429) or the crawl settings in Search Console.
5. Never block the CSS, JavaScript or image files your pages need (see F1.11).
6. Example of a correct multi-group file:
   ```text
   User-agent: *
   Disallow: /cart/
   Disallow: /search

   User-agent: Googlebot-Image
   Disallow: /cart/
   Disallow: /search
   Disallow: /private-images/

   Sitemap: https://example.com/sitemap.xml
   ```

**Confirm** Search Console robots.txt report shows no errors or warnings. Test single URLs with URL Inspection ("Crawl allowed? Yes").

**Source** https://www.rfc-editor.org/rfc/rfc9309.html , https://developers.google.com/search/docs/crawling-indexing/robots/robots_txt , https://www.bing.com/webmasters/help/webmaster-guidelines-30fba23a

### F1.10 AI crawlers are allowed or blocked on purpose

**Test** (copy-paste), macOS/Linux:
```bash
curl -s {{SITE}}/robots.txt | grep -inE "user-agent: *(Google-Extended|GPTBot|OAI-SearchBot|ChatGPT-User|ClaudeBot|PerplexityBot|Applebot-Extended|CCBot|Bytespider|meta-externalagent|Amazonbot|__usage)"
```
Windows PowerShell:
```powershell
curl.exe -s {{SITE}}/robots.txt | Select-String -Pattern "user-agent: *(Google-Extended|GPTBot|OAI-SearchBot|ChatGPT-User|ClaudeBot|PerplexityBot|Applebot-Extended|CCBot|Bytespider|meta-externalagent|Amazonbot|__usage)"
```
Also check your CDN: on Cloudflare, look at the AI crawler / bot settings and whether "managed robots.txt" is adding lines you did not write.

**Pass if** the owner can say, for each AI crawler listed, whether it is allowed and why, and nothing blocks the crawlers that power answers the owner wants to appear in.

**Impact** High

**Fix**

1. Separate the three jobs a crawler can do: building a search index, fetching pages live to answer a user's question, and collecting training data. Blocking training does not have to mean blocking answers. Cloudflare's own bot categories use this same split (search, agent or AI input, and training).
2. Google: Google Search and AI Overviews use normal `Googlebot`. The `Google-Extended` token is a control token only; Google states it does not affect inclusion or ranking in Google Search. Blocking `Googlebot` removes you from Search.
3. Bing and Copilot: `Bingbot` crawls for Bing and Copilot. Microsoft announced in October 2026 new AI preferences that take effect on 2027-02-01; Bing stops reading `noarchive` and `nocache` as AI preferences after 2027-03-01 (see Q1.13 in `06-ai-search.md`):
   ```text
   User-Agent: __usage_ai-training
   Disallow: /
   ```
   Per page: `<meta name="Bingbot" content="ai-grounding:disallow">` or the header `X-Robots-Tag: Bingbot: ai-grounding:disallow`. Only use these if the owner wants out; the default is allow. Read the Bing post before using them, because the dates and values are new.
4. Other vendors publish their own tokens (for example `GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Applebot-Extended`). Check each vendor's current documentation for what each token does before writing rules; tokens change.
5. Example that keeps Search and opts out through Google's separate AI control token: add a group `User-agent: Google-Extended` with `Disallow: /` below the normal `User-agent: *` group. In Next.js `app/robots.ts`: `rules: [{ userAgent: '*', allow: '/' }, { userAgent: 'Google-Extended', disallow: '/' }]`.
6. Cloudflare: if the dashboard blocks AI crawlers, its managed robots.txt prepends its own lines and its firewall may block requests outright. Make the dashboard match the owner's decision. robots.txt is a request, not a lock; private pages need a login.

**Confirm** Fetch robots.txt again and read the final file as served (CDN additions included). Check server or CDN logs for the crawler names to see that allowed crawlers get 200 responses.

**Source** https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers , https://developers.google.com/crawling/docs/google-extended , https://blogs.bing.com/search/2026/10/your-content-your-choice-clearer-preferences-for-training-and-grounding/ , https://developers.cloudflare.com/bots/additional-configurations/managed-robots-txt/ , https://developers.cloudflare.com/bots/concepts/bot/

### F1.11 Main content is in the HTML, and CSS/JS are crawlable

**Test** (copy-paste)

Pick a sentence from the middle of the page's main text and an important internal link.

macOS/Linux:
```bash
curl -s {{URL}} | grep -c "{{SENTENCE_FROM_PAGE}}"
curl -s {{URL}} | grep -c 'href="/{{IMPORTANT_PATH}}'
```
Windows PowerShell:
```powershell
(curl.exe -s {{URL}} | Select-String -Pattern "{{SENTENCE_FROM_PAGE}}" -SimpleMatch).Count
(curl.exe -s {{URL}} | Select-String -Pattern 'href="/{{IMPORTANT_PATH}}' -SimpleMatch).Count
```

**Pass if** both counts are 1 or more, meaning the text and links arrive in the server's HTML, not only after JavaScript runs. If they do not, Search Console's URL Inspection "View crawled page" must at least show them in the rendered HTML.

**Impact** High

**Fix**

1. Google renders JavaScript, but rendering can be delayed, and pages that fail to render lose content. Many AI crawlers fetch raw HTML and may not run JavaScript at all (rule of thumb). Serving content in HTML is the safe choice.
2. Next.js App Router: keep pages as Server Components (the default). Fetch data on the server; do not load the main text in a `useEffect`. Use static generation or server rendering for public pages.
3. WordPress: editor content is already in the HTML; watch for page builders or blocks that load text client-side. Single-page apps: add prerendering or server-side rendering for public routes.
4. Do not block `/_next/`, `/wp-content/`, `/wp-includes/`, `/assets/` or similar in robots.txt; Google needs them to render.
5. Give each view its own URL using the History API, not `#` fragments. Set the title, meta description, canonical and robots tags in the server HTML, not later with JavaScript.

**Confirm** URL Inspection, "Test live URL", "View tested page": the HTML tab contains the text and links, and the "More info" tab shows no blocked page resources that matter.

**Source** https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics , https://developers.google.com/search/docs/crawling-indexing/javascript/fix-search-javascript , https://nextjs.org/docs/app/getting-started/server-and-client-components

### F1.12 Mobile version has the same content as desktop

**Test** (copy-paste), macOS/Linux:
```bash
UA_M="Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
UA_D="Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
curl -s -A "$UA_M" {{URL}} | wc -c
curl -s -A "$UA_D" {{URL}} | wc -c
curl -s -A "$UA_M" {{URL}} | grep -io '<meta[^>]*name="viewport"[^>]*>'
```
Windows PowerShell:
```powershell
$UA_M = "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
$UA_D = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
(curl.exe -s -A $UA_M {{URL}} | Measure-Object -Character).Characters
(curl.exe -s -A $UA_D {{URL}} | Measure-Object -Character).Characters
(curl.exe -s -A $UA_M {{URL}} | Select-String -Pattern '<meta[^>]*name="viewport"[^>]*>').Matches.Value
```

**Pass if** both sizes are close, the mobile HTML has the same main text, headings, structured data, images with alt text, and meta tags, and a viewport meta tag is present.

**Impact** High

**Fix**

1. Google indexes the mobile version of pages. Anything only in the desktop version may not count.
2. Use responsive design (one HTML, CSS adapts) rather than a separate mobile site. Hiding text in tabs or accordions is fine, but do not remove it from the mobile HTML.
3. Add `<meta name="viewport" content="width=device-width, initial-scale=1">`. Next.js App Router adds a default viewport tag; customise it with `export const viewport` if needed.
4. If you run a separate `m.` site, make sure it has the same content and structured data, and link the two with `rel="alternate"` and `rel="canonical"` as Google describes.
5. Do not lazy-load primary content in a way that needs a scroll or click to appear.

**Confirm** URL Inspection reports the page was crawled by "Googlebot smartphone" and the rendered screenshot shows the full content.

**Source** https://developers.google.com/search/docs/crawling-indexing/mobile/mobile-sites-mobile-first-indexing , https://developer.mozilla.org/en-US/docs/Web/HTML/Viewport_meta_tag , https://nextjs.org/docs/app/api-reference/functions/generate-viewport

### F1.13 Important pages are linked from other pages (no orphans)

**Test** (copy-paste)

This script lists sitemap URLs that are not linked from the home page or from any other sitemap page. For big sites, run it on a sample or use a crawler.

macOS/Linux:
```bash
SITE="https://example.com"
curl -s "$SITE/sitemap.xml" | grep -oE "<loc>[^<]+</loc>" | sed -E 's#</?loc>##g' > sitemap_urls.txt
: > linked.txt
while read -r u; do
  curl -s "$u" | grep -oE 'href="[^"#?]+' | sed -E 's#^href="##' | sed -E "s#^/#$SITE/#" >> linked.txt
done < sitemap_urls.txt
sort -u linked.txt -o linked.txt
grep -vxFf linked.txt sitemap_urls.txt
```
Windows PowerShell:
```powershell
$SITE = "https://example.com"
$urls = ([regex]::Matches((curl.exe -s "$SITE/sitemap.xml") -join "", "<loc>([^<]+)</loc>")) | ForEach-Object { $_.Groups[1].Value }
$linked = foreach ($u in $urls) {
  ([regex]::Matches((curl.exe -s $u) -join "", 'href="([^"#?]+)')) | ForEach-Object { $h = $_.Groups[1].Value; if ($h.StartsWith("/")) { "$SITE$h" } else { $h } }
}
$linked = $linked | Sort-Object -Unique
$urls | Where-Object { $linked -notcontains $_ }
```
If the sitemap is an index file, run the script on each child sitemap.

**Pass if** the script prints nothing (or only pages that are deliberately standalone, such as campaign landing pages), and key pages are reachable within a few clicks of the home page (rule of thumb: three or fewer).

**Impact** Medium

**Fix**

1. Link each orphan from at least one relevant page with descriptive anchor text: a category page, a related article, the navigation or the footer.
2. Add "related posts" or breadcrumb links. WordPress themes usually support breadcrumbs; in Next.js render them in the layout.
3. If an orphan page is outdated, update and link it, redirect it to the best current page (301), or remove it (404 or 410) and take it out of the sitemap. The script compares exact strings, so normalise trailing slashes and `www` if you get false alarms.
4. Links must be real `<a href="/path">` elements. Search engines do not follow `<span onClick>` or `router.push()` navigation, `href="#"` or `javascript:` links. In Next.js use `<Link href="/pricing">Pricing</Link>` from `next/link`, which renders a real `<a href>`. Find offenders with `grep -rnE "router\.push|window\.location|<(div|span)[^>]*onclick" ./app ./src`.
5. Write anchor text that says where the link goes ("See pricing plans", not "click here"); for image links the image `alt` becomes the anchor text.

**Confirm** Re-run the script. In Search Console, the Links report, "Internal links" should list the page with at least one linking page.

**Source** https://developers.google.com/search/docs/crawling-indexing/links-crawlable , https://developers.google.com/search/docs/fundamentals/seo-starter-guide , https://nextjs.org/docs/app/api-reference/components/link

### F1.14 hreflang is complete and reciprocal (multi-language sites only)

**Test** (copy-paste), macOS/Linux:
```bash
curl -s {{URL}} | grep -io '<link[^>]*hreflang[^>]*>'
```
Windows PowerShell:
```powershell
(curl.exe -s {{URL}} | Select-String -Pattern '<link[^>]*hreflang[^>]*>' -AllMatches).Matches.Value
```
Repeat on each language version listed.

**Pass if** each language version lists every version including itself, every listed URL lists the others back, codes are valid (ISO 639-1 language, optional ISO 3166-1 Alpha 2 region, such as `en`, `en-GB`, `es-MX`), URLs are absolute canonical URLs returning 200, and an `x-default` exists if you have a language picker or fallback page.

**Impact** Medium (High if the site serves several countries)

**Fix**

1. Common errors: `en-UK` (should be `en-GB`), missing return links, pointing to redirected or noindexed URLs, and a canonical pointing to another language.
2. Next.js App Router:
   ```ts
   export const metadata = { alternates: {
     canonical: 'https://example.com/en/page',
     languages: { 'en-US': 'https://example.com/en/page', 'es-MX': 'https://example.com/es/page',
                  'x-default': 'https://example.com/en/page' },
   } }
   ```
3. Static HTML, inside `<head>` on every version:
   ```html
   <link rel="alternate" hreflang="en-US" href="https://example.com/en/page" />
   <link rel="alternate" hreflang="es-MX" href="https://example.com/es/page" />
   <link rel="alternate" hreflang="x-default" href="https://example.com/en/page" />
   ```
4. WordPress: use a multilingual plugin that outputs hreflang, then run the test to confirm what it prints. Large sites can put hreflang in the XML sitemap instead (`xhtml:link` elements) rather than in each page.
5. Do not automatically redirect visitors by IP or browser language; crawlers may never see the other versions. Offer a language switcher instead.

**Confirm** Run the test on each version and compare. Each version is indexed with its own canonical in URL Inspection.

**Source** https://developers.google.com/search/docs/specialty/international/localized-versions , https://developers.google.com/search/docs/specialty/international/managing-multi-regional-sites , https://nextjs.org/docs/app/api-reference/functions/generate-metadata

### F1.15 Search engines are told about new and changed pages

**Test** (copy-paste)

Look in Google Search Console and Bing Webmaster Tools: is the site verified in both? Is a sitemap submitted in both? Then check whether IndexNow is set up:
macOS/Linux:
```bash
curl -s -o /dev/null -w "%{http_code}\n" {{SITE}}/{{INDEXNOW_KEY}}.txt
```
Windows PowerShell:
```powershell
curl.exe -s -o NUL -w "%{http_code}`n" {{SITE}}/{{INDEXNOW_KEY}}.txt
```

**Pass if** the site is verified in both tools with a sitemap submitted, and (recommended for Bing and other IndexNow engines) a key file returns 200 and changed URLs are submitted when they are published.

**Impact** Medium

**Fix**

1. Verify the site in Google Search Console (a Domain property covers all hosts and protocols) and in Bing Webmaster Tools (it can import from Search Console). Submit the sitemap in both (F1.8).
2. IndexNow: create a key (8 to 128 characters: letters, numbers, dashes), save it as `{{INDEXNOW_KEY}}.txt` in the web root containing only the key, then ping when a URL changes:
   ```bash
   curl -s "https://api.indexnow.org/indexnow?url=https%3A%2F%2Fexample.com%2Fnew-page&key={{INDEXNOW_KEY}}"
   ```
   ```powershell
   curl.exe -s "https://api.indexnow.org/indexnow?url=https%3A%2F%2Fexample.com%2Fnew-page&key={{INDEXNOW_KEY}}"
   ```
3. Cloudflare can send IndexNow pings for you through Crawler Hints (Caching, Configuration).
4. Google does not use IndexNow. For Google, keep the sitemap's `lastmod` accurate and use URL Inspection, "Request indexing" for a few urgent pages.

**Confirm** Bing Webmaster Tools, IndexNow report shows received URLs. Search Console, Sitemaps shows a recent "Last read" date.

**Source** https://www.bing.com/indexnow/getstarted , https://developers.cloudflare.com/cache/advanced-configuration/crawler-hints/ , https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl

### F1.16 Server stays healthy for crawlers (no 5xx, no blocking of real bots)

**Test** (copy-paste), macOS/Linux:
```bash
for i in 1 2 3 4 5; do curl -s -o /dev/null -w "%{http_code} %{time_total}s\n" -A "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)" {{URL}}; done
```
Windows PowerShell:
```powershell
1..5 | ForEach-Object { curl.exe -s -o NUL -w "%{http_code} %{time_total}s`n" -A "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)" {{URL}} }
```
Then open Search Console, Settings, Crawl stats and look at "By response" and "Host status".

**Pass if** Crawl stats show no host problems in the last 90 days, 5xx responses are near zero, and robots.txt never returns 5xx.

**Impact** High

**Fix**

1. A robots.txt that returns 5xx or 429 makes Google pause crawling the whole site and, if it persists, fall back to an old cached copy. Serve robots.txt as a plain static file.
2. If a firewall or bot rule challenges or blocks Googlebot or Bingbot, allow verified search crawlers. On Cloudflare, verified bots are a known category in WAF and bot settings; do not block it.
3. Verify a "Googlebot" in your logs is real with a reverse DNS lookup (`host {{IP}}` should end in `googlebot.com` or `google.com`, and the forward lookup should return the same IP), or compare against Google's published IP ranges.
4. Use 503 or 429 to slow crawlers temporarily during overload, not 403 or 404. Fix slow responses with playbook 02, F2.4.

**Confirm** Crawl stats "Host status" turns green, and the 5xx count in logs drops.

**Source** https://developers.google.com/crawling/docs/troubleshooting/http-status-codes , https://developers.google.com/search/docs/crawling-indexing/robots/robots_txt , https://developers.google.com/search/docs/crawling-indexing/verifying-googlebot , https://developers.google.com/search/docs/crawling-indexing/reduce-crawl-rate

## Owner-friendly explanations

| Term | What it means for your business |
|---|---|
| Crawling | Search engines sending a program to read your pages, like a visitor who reads every page very quickly. |
| Indexing | The search engine saving your page in its library so it can show it in results. |
| robots.txt | A short public text file that tells search programs which parts of your site they may read. |
| noindex | A hidden tag that says "do not show this page in search results". |
| XML sitemap | A list of your important page addresses that you hand to search engines. |
| Status code | A three-digit number your server sends with each page: 200 means fine, 404 means not found, 301 means moved. |
| Soft 404 | A page that says "not found" to people but tells search engines everything is fine, which confuses them. |
| Redirect (301/308) | A permanent forwarding address from an old page to a new one. |
| Canonical | A tag that tells search engines which address is the "main" one when several show the same content. |
| HTTPS | The padlock: your site's connection is encrypted and browsers trust it. |
| JavaScript rendering | Pages that build their text in the browser; search tools may see them late or not at all. |
| Mobile-first indexing | Google judges your site by what it sees on a phone, so the phone version must be complete. |
| hreflang | Tags that tell search engines which language or country each version of a page is for. |
| Orphan page | A page that no other page on your site links to, so visitors and search engines rarely find it. |
| Staging site | A private test copy of your site that should never appear in search. |
| AI crawler | A program from an AI company that reads web pages for answers or training. |
| Google-Extended | A robots.txt name that controls use of your content for some Google AI models without affecting Google Search. |
| IndexNow | A quick way to tell Bing and some other search engines that a page was added or changed. |
| Search Console / Bing Webmaster Tools | Free dashboards from Google and Microsoft that show how they see your site. |

## Sources (checked 2026-12-12)

- RFC 9309, Robots Exclusion Protocol: https://www.rfc-editor.org/rfc/rfc9309.html
- Google robots.txt specification and introduction: https://developers.google.com/search/docs/crawling-indexing/robots/robots_txt , https://developers.google.com/search/docs/crawling-indexing/robots/intro
- Google crawlers and the Google-Extended token: https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers , https://developers.google.com/crawling/docs/google-extended
- Google HTTP status codes and redirects: https://developers.google.com/crawling/docs/troubleshooting/http-status-codes , https://developers.google.com/search/docs/crawling-indexing/301-redirects
- Google noindex, robots meta tag and canonicals: https://developers.google.com/search/docs/crawling-indexing/block-indexing , https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag , https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls
- Google sitemaps, JavaScript SEO, crawlable links: https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap , https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics , https://developers.google.com/search/docs/crawling-indexing/links-crawlable
- Google mobile-first indexing, hreflang, verifying Googlebot: https://developers.google.com/search/docs/crawling-indexing/mobile/mobile-sites-mobile-first-indexing , https://developers.google.com/search/docs/specialty/international/localized-versions , https://developers.google.com/search/docs/crawling-indexing/verifying-googlebot
- web.dev, Enabling HTTPS: https://web.dev/articles/enable-https ; MDN, Strict-Transport-Security: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Strict-Transport-Security
- Bing robots meta tags and webmaster guidelines: https://www.bing.com/webmasters/help/robots-meta-tags-and-attributes-that-bing-supports-5198d240 , https://www.bing.com/webmasters/help/webmaster-guidelines-30fba23a
- Bing AI training and grounding preferences (October 2026): https://blogs.bing.com/search/2026/10/your-content-your-choice-clearer-preferences-for-training-and-grounding/
- Bing IndexNow: https://www.bing.com/indexnow/getstarted
- Cloudflare managed robots.txt and AI bot categories: https://developers.cloudflare.com/bots/additional-configurations/managed-robots-txt/ , https://developers.cloudflare.com/bots/concepts/bot/
- Next.js metadata files and redirects: https://nextjs.org/docs/app/api-reference/file-conventions/metadata/robots , https://nextjs.org/docs/app/api-reference/config/next-config-js/redirects
- WordPress sitemaps reference: https://developer.wordpress.org/reference/functions/wp_sitemaps_get_server/
- nginx auth_basic module: https://nginx.org/en/docs/http/ngx_http_auth_basic_module.html
