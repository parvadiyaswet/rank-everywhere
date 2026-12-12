# Playbook 02: Speed and Access

**Pillar:** Findable

**Why this matters:** Slow, jumpy or hard-to-use pages lose visitors before they read a word, and Google's ranking systems reward pages that give real people a good experience. Making pages fast and usable for everyone, including people using screen readers or keyboards, also makes them easier for search engines and AI tools to read.

How to use: replace `{{SITE}}` with the origin (for example `https://example.com`), `{{URL}}` with one page address and `{{URL_ENCODED}}` with the same address URL-encoded (`https%3A%2F%2Fexample.com%2F`). `{{API_KEY}}` is a Google Cloud API key with the PageSpeed Insights and Chrome UX Report APIs enabled; the owner creates it and it never goes into public files. In PowerShell type `curl.exe`, never `curl`. Field data (real visitors) decides pass or fail; lab data (one test run) helps find the cause.

The three Core Web Vitals and their "good" limits, measured at the 75th percentile of real page loads, separately for mobile and desktop:

| Metric | What it measures | Good | Needs improvement | Poor |
|---|---|---|---|---|
| LCP, Largest Contentful Paint | Loading: when the main content appears | 2.5 s or less | up to 4.0 s | over 4.0 s |
| INP, Interaction to Next Paint | Responsiveness: delay after a tap, click or key | 200 ms or less | up to 500 ms | over 500 ms |
| CLS, Cumulative Layout Shift | Visual stability: how much the page jumps | 0.1 or less | up to 0.25 | over 0.25 |

## Plays

### F2.1 Read real-user Core Web Vitals (field data)

**Test** (copy-paste)

Chrome UX Report API, mobile, whole origin:
macOS/Linux:
```bash
curl -s -X POST "https://chromeuxreport.googleapis.com/v1/records:queryRecord?key={{API_KEY}}" \
  -H "Content-Type: application/json" \
  -d '{"origin":"https://example.com","formFactor":"PHONE","metrics":["largest_contentful_paint","interaction_to_next_paint","cumulative_layout_shift"]}' \
  | grep -A3 '"percentiles"'
```
Windows PowerShell:
```powershell
@'
{"origin":"https://example.com","formFactor":"PHONE","metrics":["largest_contentful_paint","interaction_to_next_paint","cumulative_layout_shift"]}
'@ | Out-File -Encoding ascii crux.json
curl.exe -s -X POST "https://chromeuxreport.googleapis.com/v1/records:queryRecord?key={{API_KEY}}" -H "Content-Type: application/json" --data "@crux.json"
```
For one page, replace `"origin":"https://example.com"` with `"url":"https://example.com/page"`. Use `"formFactor":"DESKTOP"` for desktop. A 404 response with "chrome ux report data not found" means not enough real-user data; use PageSpeed Insights lab data and Search Console instead.

**Pass if** the p75 values are LCP 2500 ms or less, INP 200 ms or less and CLS 0.1 or less on PHONE (and on DESKTOP).

**Impact** High

**Fix**

1. Note which metric fails and on which form factor. Mobile is usually worse; fix mobile first.
2. Go to the play for that metric: LCP (F2.3 to F2.6), CLS (F2.7, F2.8), INP (F2.10, F2.11).
3. Group the slow pages by template (home, product, article) in Search Console's Core Web Vitals report; fixing one template fixes all its pages.

**Confirm** CrUX data is a rolling 28-day window, so expect the numbers to move over about four weeks. Search Console's Core Web Vitals report has a "Validate fix" button that tracks the 28 days for you.

**Source** https://web.dev/articles/vitals , https://developer.chrome.com/docs/crux/api , https://developers.google.com/search/docs/appearance/core-web-vitals

### F2.2 Run PageSpeed Insights and Lighthouse for a diagnosis

**Test** (copy-paste)

PageSpeed Insights API (the enum values are uppercase):
macOS/Linux:
```bash
curl -s "https://pagespeedonline.googleapis.com/pagespeedonline/v5/runPagespeed?url={{URL_ENCODED}}&strategy=MOBILE&category=PERFORMANCE&category=ACCESSIBILITY&category=SEO&key={{API_KEY}}" -o psi.json
grep -o '"overall_category": *"[A-Z_]*"' psi.json
```
Windows PowerShell:
```powershell
curl.exe -s "https://pagespeedonline.googleapis.com/pagespeedonline/v5/runPagespeed?url={{URL_ENCODED}}&strategy=MOBILE&category=PERFORMANCE&category=ACCESSIBILITY&category=SEO&key={{API_KEY}}" -o psi.json
$psi = Get-Content psi.json -Raw | ConvertFrom-Json
$psi.loadingExperience.overall_category
$psi.lighthouseResult.categories.performance.score
```
Valid values: `strategy` is `MOBILE` or `DESKTOP` (default `DESKTOP`); `category` is `PERFORMANCE`, `ACCESSIBILITY`, `BEST_PRACTICES` or `SEO` and may repeat.

Lighthouse CLI, identical on macOS/Linux and in PowerShell (needs Node.js and Chrome; mobile emulation is the default):
```bash
npx lighthouse {{URL}} --only-categories=performance,accessibility,seo --output=json --output=html --output-path=./lighthouse --chrome-flags="--headless=new"
```

**Pass if** `loadingExperience.overall_category` is `FAST` (when field data exists), and the lab report lists no failing audit you have not reviewed.

**Impact** Medium (it is the diagnostic step; the fixes carry the impact)

**Fix**

1. Run each test three times and use the middle result; lab scores vary between runs (rule of thumb).
2. In the report, read the LCP element, the LCP breakdown (time to first byte, load delay, load time, render delay) and the list of long main-thread tasks. These point to the plays below.
3. The lab test cannot measure INP because nobody clicks; use Total Blocking Time as the lab stand-in and field data for real INP. Test the templates that matter most: home page, a top landing page, a product or service page and an article.

**Confirm** After fixes, re-run and compare the same metrics, not just the overall score.

**Source** https://developers.google.com/speed/docs/insights/v5/get-started , https://developers.google.com/speed/docs/insights/rest/v5/pagespeedapi/runpagespeed , https://developer.chrome.com/docs/lighthouse/overview

### F2.3 The LCP image loads first, not lazily

**Test** (copy-paste)

Find the LCP element in the PageSpeed or Lighthouse report (F2.2). Then check how it is written in the HTML:
macOS/Linux:
```bash
curl -s {{URL}} | grep -io '<img[^>]*{{LCP_IMAGE_FILENAME}}[^>]*>'
curl -s {{URL}} | grep -io '<link[^>]*rel="preload"[^>]*as="image"[^>]*>'
```
Windows PowerShell:
```powershell
(curl.exe -s {{URL}} | Select-String -Pattern '<img[^>]*{{LCP_IMAGE_FILENAME}}[^>]*>').Matches.Value
(curl.exe -s {{URL}} | Select-String -Pattern '<link[^>]*rel="preload"[^>]*as="image"[^>]*>').Matches.Value
```

**Pass if** the LCP image is an `<img>` present in the server HTML, has no `loading="lazy"`, and has `fetchpriority="high"` (or a matching preload).

**Impact** High

**Fix**

1. Static HTML:
   ```html
   <img src="/hero-1200.avif" width="1200" height="630" alt="{{DESCRIBE_THE_IMAGE}}" fetchpriority="high">
   ```
2. Next.js App Router (Next.js 16 and later; the older `priority` prop is deprecated in favour of `preload`):
   ```tsx
   import Image from 'next/image'
   <Image src="/hero.jpg" width={1200} height={630} alt="{{DESCRIBE_THE_IMAGE}}"
          loading="eager" fetchPriority="high" />
   ```
   Add `preload` when the image is not discoverable early in the HTML (for example a CSS-driven hero). On Next.js 15 and older, use `priority`.
3. WordPress: since 6.3 core adds `fetchpriority="high"` to the image it guesses is the hero and skips lazy-loading for it. If your theme outputs the hero through custom code or as a CSS background, add the attributes yourself through `wp_get_attachment_image()`:
   ```php
   echo wp_get_attachment_image( $image_id, 'full', false, array( 'fetchpriority' => 'high', 'loading' => 'eager' ) );
   ```
4. Avoid hero images set with CSS `background-image` or injected by JavaScript or a slider script; the browser finds them late. Only one or two images per page should get high priority.

**Confirm** In the Lighthouse report, the LCP breakdown's "load delay" drops. In Chrome DevTools, Network panel, the hero image shows "High" priority and starts early.

**Source** https://web.dev/articles/optimize-lcp , https://web.dev/articles/fetch-priority , https://web.dev/articles/lcp-lazy-loading , https://nextjs.org/docs/app/api-reference/components/image

### F2.4 The server answers fast (time to first byte) and HTML is cached

**Test** (copy-paste), macOS/Linux:
```bash
for i in 1 2 3; do curl -s -o /dev/null -w "ttfb=%{time_starttransfer}s total=%{time_total}s\n" {{URL}}; done
curl -sI {{URL}} | grep -iE "^(cache-control|age|cf-cache-status|x-cache|server-timing)"
```
Windows PowerShell:
```powershell
1..3 | ForEach-Object { curl.exe -s -o NUL -w "ttfb=%{time_starttransfer}s total=%{time_total}s`n" {{URL}} }
curl.exe -sI {{URL}} | Select-String -Pattern "^(cache-control|age|cf-cache-status|x-cache|server-timing)"
```

**Pass if** time to first byte is about 0.8 s or less for most real visitors (web.dev's guidance for a good TTFB), and public pages that are the same for everyone are served from a cache.

**Impact** High

**Fix**

1. Cache public HTML at the edge. Cloudflare: by default HTML is not cached; add a Cache Rule for public paths with "Eligible for cache" and an Edge TTL, and bypass it for logged-in users, carts and admin paths.
2. nginx in front of an app (microcaching example):
   ```nginx
   proxy_cache_path /var/cache/nginx keys_zone=pages:10m max_size=1g inactive=10m;  # http block
   location / {                                                                       # server block
       proxy_cache pages; proxy_cache_valid 200 1m; proxy_cache_use_stale updating error timeout;
       proxy_pass http://127.0.0.1:{{APP_PORT}};
   }
   ```
3. Next.js App Router: prerender public pages and refresh them on a schedule instead of rendering on every request, for example `export const revalidate = 3600` (seconds) in `app/blog/[slug]/page.tsx`.
4. WordPress: turn on a page cache (your host's cache or a caching plugin) and a persistent object cache if the host offers one. Remove slow plugins; Query Monitor shows slow database queries.
5. Use a CDN so visitors far from the server get a nearby copy, and avoid redirect hops before the page (see playbook 01, F1.5); each hop adds to TTFB.

**Confirm** Re-run the test: TTFB falls and cache headers show a hit (`cf-cache-status: HIT`, `x-cache: HIT` or a rising `age`). PageSpeed Insights field data shows TTFB improving over the next weeks.

**Source** https://web.dev/articles/ttfb , https://web.dev/articles/optimize-ttfb , https://developers.cloudflare.com/cache/how-to/cache-rules/ , https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_cache , https://nextjs.org/docs/app/guides/incremental-static-regeneration

### F2.5 Images are the right size and a modern format

**Test** (copy-paste), macOS/Linux:
```bash
curl -s {{URL}} | grep -oE '<img[^>]+>' | grep -vE 'srcset=' | head -20
curl -sI -H "Accept: image/avif,image/webp,*/*" {{SITE}}/{{IMAGE_PATH}} | grep -iE "^(content-type|content-length)"
```
Windows PowerShell:
```powershell
(curl.exe -s {{URL}} | Select-String -Pattern '<img[^>]+>' -AllMatches).Matches.Value | Where-Object { $_ -notmatch 'srcset=' } | Select-Object -First 20
curl.exe -sI -H "Accept: image/avif,image/webp,*/*" {{SITE}}/{{IMAGE_PATH}} | Select-String -Pattern "^(content-type|content-length)"
```

**Pass if** large content images use `srcset` and `sizes` (or a framework component that does), are served as AVIF or WebP where supported, and Lighthouse shows no "improve image delivery" savings worth more than a few dozen kilobytes.

**Impact** High

**Fix**

1. Static HTML:
   ```html
   <img src="/photo-800.webp"
        srcset="/photo-400.webp 400w, /photo-800.webp 800w, /photo-1600.webp 1600w"
        sizes="(max-width: 768px) 100vw, 800px"
        width="800" height="533" alt="{{DESCRIBE_THE_IMAGE}}" loading="lazy" decoding="async">
   ```
2. Next.js: use `next/image` with an accurate `sizes` prop. To serve AVIF as well as WebP, set `images: { formats: ['image/avif', 'image/webp'] }` in `next.config.ts`.
3. WordPress: core generates several sizes and adds `srcset` and `sizes` automatically for images inserted through the editor, and supports uploading WebP and AVIF. Upload images no larger than needed (rule of thumb: 2000 px wide is plenty for most full-width images).
4. Cloudflare: Images or Polish can convert formats at the edge on plans that include them. Add `loading="lazy"` to images below the first screen, never to the LCP image (F2.3).

**Confirm** Lighthouse image audits show no large savings. DevTools Network panel shows `image/avif` or `image/webp` responses with sizes close to the displayed size.

**Source** https://web.dev/learn/images , https://web.dev/articles/browser-level-image-lazy-loading , https://developer.mozilla.org/en-US/docs/Web/HTML/Guides/Responsive_images , https://nextjs.org/docs/app/api-reference/components/image

### F2.6 CSS and JavaScript do not block the first paint

**Test** (copy-paste), macOS/Linux:
```bash
curl -s {{URL}} | sed -n '/<head/,/<\/head>/p' | grep -oE '<script[^>]*src=[^>]*>' | grep -vE 'defer|async|type="module"'
curl -s {{URL}} | sed -n '/<head/,/<\/head>/p' | grep -oE '<link[^>]*rel="stylesheet"[^>]*>' | wc -l
```
Windows PowerShell:
```powershell
$html = (curl.exe -s {{URL}}) -join "`n"; $head = ($html -split '</head>')[0]
([regex]::Matches($head, '<script[^>]*src=[^>]*>')).Value | Where-Object { $_ -notmatch 'defer|async|type="module"' }
([regex]::Matches($head, '<link[^>]*rel="stylesheet"[^>]*>')).Count
```

**Pass if** the first command prints nothing (no plain blocking scripts in the head) and the head loads only a small number of stylesheets (rule of thumb: one to three).

**Impact** Medium

**Fix**

1. Add `defer` to scripts that do not need to run before the page shows: `<script src="/app.js" defer></script>`.
2. Load analytics, chat widgets and tag managers after the page is usable. Next.js: `import Script from 'next/script'` and use `strategy="afterInteractive"` or `strategy="lazyOnload"`.
3. WordPress 6.3 and later: register scripts with a loading strategy:
   ```php
   wp_enqueue_script( 'my-script', get_theme_file_uri( 'js/site.js' ), array(), '1.0', array( 'strategy' => 'defer', 'in_footer' => true ) );
   ```
4. Remove unused CSS and JavaScript (Chrome DevTools, Coverage panel shows how much is unused). Combine many small stylesheets into one, and keep critical styles small.

**Confirm** Lighthouse "render-blocking requests" insight shows no or minimal savings; First Contentful Paint and LCP improve.

**Source** https://developer.chrome.com/docs/lighthouse/performance/render-blocking-resources , https://developer.chrome.com/docs/devtools/coverage , https://nextjs.org/docs/app/api-reference/components/script , https://developer.wordpress.org/reference/functions/wp_enqueue_script/

### F2.7 Images, videos, ads and embeds have reserved space

**Test** (copy-paste), macOS/Linux:
```bash
curl -s {{URL}} | grep -oE '<(img|iframe|video)[^>]*>' | grep -vE 'width=|style="[^"]*aspect-ratio' | head -20
```
Windows PowerShell:
```powershell
(curl.exe -s {{URL}} | Select-String -Pattern '<(img|iframe|video)[^>]*>' -AllMatches).Matches.Value | Where-Object { $_ -notmatch 'width=|aspect-ratio' } | Select-Object -First 20
```
In Chrome DevTools, open Performance, record a page load and look at the "Layout shifts" track to see which elements move.

**Pass if** every image, video and iframe has `width` and `height` (or a CSS `aspect-ratio`), and field CLS at p75 is 0.1 or less.

**Impact** High

**Fix**

1. Add the real pixel `width` and `height` attributes to `<img>` and `<video>`; the browser uses them to reserve space even when CSS makes the image responsive (`img { max-width: 100%; height: auto; }`).
2. For embeds and ad slots, reserve a box:
   ```css
   .video-embed { aspect-ratio: 16 / 9; width: 100%; }
   .ad-slot-top { min-height: 250px; }
   ```
3. Do not insert banners, cookie bars or "sign up" boxes above existing content after load. Put them in reserved space or overlay them (fixed position).
4. Next.js: `next/image` requires `width` and `height` or `fill` inside a sized parent, so use it for all content images. WordPress: images inserted through the block editor get width and height; check theme template images and custom blocks.
5. Animate with `transform` and `opacity`, not with `top`, `left`, `width` or `height`.

**Confirm** Lighthouse CLS drops close to 0 and the Layout shifts track is empty or nearly empty. Field CLS improves over 28 days.

**Source** https://web.dev/articles/cls , https://web.dev/articles/optimize-cls , https://developer.mozilla.org/en-US/docs/Web/CSS/aspect-ratio

### F2.8 Web fonts load without hiding or shifting text

**Test** (copy-paste), macOS/Linux:
```bash
curl -s {{URL}} | grep -oE '<link[^>]*(fonts.googleapis|\.woff2|rel="preload"[^>]*as="font")[^>]*>'
curl -s {{SITE}}/{{CSS_PATH}} | grep -oE 'font-display: *[a-z]+' | sort | uniq -c
```
Windows PowerShell:
```powershell
(curl.exe -s {{URL}} | Select-String -Pattern '<link[^>]*(fonts.googleapis|\.woff2|rel="preload"[^>]*as="font")[^>]*>' -AllMatches).Matches.Value
(curl.exe -s {{SITE}}/{{CSS_PATH}} | Select-String -Pattern 'font-display: *[a-z]+' -AllMatches).Matches.Value | Group-Object | Select-Object Count,Name
```

**Pass if** fonts are WOFF2, every `@font-face` has `font-display: swap` or `optional`, only the one or two fonts used above the fold are preloaded, and text is visible while fonts load.

**Impact** Medium

**Fix**

1. Next.js App Router: use `next/font`, which self-hosts the files, removes the extra connection to a font provider, and sets fallback sizing to reduce layout shift.
   ```ts
   // app/layout.tsx
   import { Inter } from 'next/font/google'
   const inter = Inter({ subsets: ['latin'], display: 'swap' })
   // then: <html lang="en" className={inter.className}>
   ```
2. Static HTML and WordPress themes: self-host WOFF2 files and declare them:
   ```css
   @font-face { font-family: "Brand Sans"; src: url("/fonts/brand-sans.woff2") format("woff2"); font-display: swap; }
   ```
   ```html
   <link rel="preload" href="/fonts/brand-sans.woff2" as="font" type="font/woff2" crossorigin>
   ```
3. Use fewer families and weights; a variable font can replace several files. Reduce the jump when the font swaps by tuning the fallback with `size-adjust`, `ascent-override` and `descent-override` in a fallback `@font-face`.

**Confirm** In DevTools, Network panel filtered to "Font", fonts start early and are WOFF2. Text is visible during load with throttling on. CLS from font swaps disappears from the Layout shifts track.

**Source** https://web.dev/learn/performance/optimize-web-fonts , https://developer.mozilla.org/en-US/docs/Web/CSS/@font-face/font-display , https://nextjs.org/docs/app/getting-started/fonts

### F2.9 Static files are cached for a long time and compressed

**Test** (copy-paste), macOS/Linux:
```bash
curl -sI -H "Accept-Encoding: br, gzip" {{SITE}}/{{HASHED_JS_OR_CSS_PATH}} | grep -iE "^(cache-control|content-encoding|etag|last-modified)"
```
Windows PowerShell:
```powershell
curl.exe -sI -H "Accept-Encoding: br, gzip" {{SITE}}/{{HASHED_JS_OR_CSS_PATH}} | Select-String -Pattern "^(cache-control|content-encoding|etag|last-modified)"
```

**Pass if** versioned files (names containing a hash, like `app.3f9a1c.js`) send `Cache-Control: public, max-age=31536000, immutable`, and text files (HTML, CSS, JS, SVG, JSON) come back with `content-encoding: br` or `gzip`.

**Impact** Medium

**Fix**

1. nginx:
   ```nginx
   gzip on;
   gzip_types text/css application/javascript application/json image/svg+xml;
   location ~* \.(?:css|js|woff2|avif|webp|png|jpg|svg)$ {
       add_header Cache-Control "public, max-age=31536000, immutable";
   }
   ```
   Use the long cache only when file names change with each build. For files without a hash, use a shorter `max-age` (for example one day) so updates show up.
2. Next.js sets long-lived immutable caching on its hashed `/_next/static/` files by default; do not override it. WordPress: assets carry a `?ver=` query string. Let your cache plugin or host set long cache lifetimes for `wp-content` assets, and make sure the CDN treats different `ver` values as different files.
3. Cloudflare compresses text responses with Brotli or gzip at the edge. Set Browser Cache TTL to "Respect existing headers" so your origin headers win.

**Confirm** Re-run the test. On a second page view, DevTools Network panel shows files served "(memory cache)" or "(disk cache)".

**Source** https://web.dev/articles/http-cache , https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Cache-Control , https://nginx.org/en/docs/http/ngx_http_gzip_module.html , https://developers.cloudflare.com/speed/optimization/content/compression/

### F2.10 Clicks and taps respond quickly (INP)

**Test** (copy-paste)

Field INP comes from F2.1. To find the cause, look in the code and run a lab trace:
macOS/Linux:
```bash
npx lighthouse {{URL}} --only-categories=performance --output=json --output-path=./lh.json --chrome-flags="--headless=new"
grep -o '"total-blocking-time"[^}]*"numericValue": *[0-9.]*' lh.json
```
Windows PowerShell:
```powershell
npx lighthouse {{URL}} --only-categories=performance --output=json --output-path=./lh.json --chrome-flags="--headless=new"
(Get-Content lh.json -Raw | ConvertFrom-Json).audits.'total-blocking-time'.numericValue
```
Then in Chrome DevTools, Performance panel, record while clicking the main buttons, menus and form fields; look for long tasks (over 50 ms) after each click.

**Pass if** field INP at p75 is 200 ms or less, and the lab Total Blocking Time is low (Lighthouse treats 200 ms or less on mobile as good).

**Impact** High

**Fix**

1. Break up long JavaScript work so the browser can paint between pieces:
   ```js
   async function processInChunks(items) {
     for (const item of items) {
       doWork(item)
       if (globalThis.scheduler?.yield) await scheduler.yield()
       else await new Promise((r) => setTimeout(r, 0))
     }
   }
   ```
2. In click handlers, update what the user sees first, then do slower work (saving, analytics) afterwards.
3. Load fewer third-party scripts: remove tags nobody uses and delay chat widgets until the visitor interacts. Keep the page's DOM reasonably small; huge DOMs make every update slower.
4. React and Next.js: keep heavy components as Server Components so less JavaScript ships to the browser; use `useTransition` for non-urgent updates; avoid re-rendering whole lists on each keystroke.
5. WordPress: remove plugins that inject large scripts on every page; load block scripts only on pages that use the block.

**Confirm** DevTools Performance trace shows short tasks after interactions. Field INP improves over the next 28 days.

**Source** https://web.dev/articles/inp , https://web.dev/articles/optimize-inp , https://web.dev/articles/optimize-long-tasks , https://developer.chrome.com/docs/lighthouse/performance/lighthouse-total-blocking-time

### F2.11 Back and forward navigation is instant (bfcache)

**Test** (copy-paste)

Chrome DevTools, Application panel, Background services, Back/forward cache, "Test back/forward cache". Also check headers and code:
macOS/Linux:
```bash
curl -sI {{URL}} | grep -i "^cache-control"
grep -rn "addEventListener(['\"]unload['\"]\|window.onunload" ./src ./app ./wp-content/themes 2>/dev/null | head
```
Windows PowerShell:
```powershell
curl.exe -sI {{URL}} | Select-String -Pattern "^cache-control"
Get-ChildItem -Recurse -Include *.js,*.ts,*.tsx,*.php -Path .\src,.\app,.\wp-content\themes -ErrorAction SilentlyContinue | Select-String -Pattern "addEventListener\(['""]unload['""]|window\.onunload" | Select-Object -First 10
```

**Pass if** the DevTools test says the page was restored from the back/forward cache, or every listed blocker is one you cannot change (such as a third-party script you must keep).

**Impact** Medium

**Fix**

1. Remove `unload` event listeners; use `pagehide` instead.
2. Do not send `Cache-Control: no-store` on public pages that do not contain private data; it can prevent the page from being kept in the back/forward cache.
3. Close open connections (such as WebSockets) on `pagehide` and reopen on `pageshow`.

**Confirm** Re-run the DevTools test; the result says "Successfully served from back/forward cache".

**Source** https://web.dev/articles/bfcache , https://developer.chrome.com/docs/devtools/application/back-forward-cache

### F2.12 Every meaningful image has useful alt text

**Test** (copy-paste), macOS/Linux:
```bash
curl -s {{URL}} | grep -oE '<img[^>]*>' | grep -vE 'alt=' | head -20
curl -s {{URL}} | grep -oE '<img[^>]*alt="(image|photo|picture|img|[^"]*\.(jpg|png|webp))"[^>]*>' | head
```
Windows PowerShell:
```powershell
(curl.exe -s {{URL}} | Select-String -Pattern '<img[^>]*>' -AllMatches).Matches.Value | Where-Object { $_ -notmatch 'alt=' } | Select-Object -First 20
(curl.exe -s {{URL}} | Select-String -Pattern '<img[^>]*alt="(image|photo|picture|img|[^"]*\.(jpg|png|webp))"[^>]*>' -AllMatches).Matches.Value
```

**Pass if** every `<img>` has an `alt` attribute: a short description for meaningful images, and `alt=""` for purely decorative ones. No alt text is a file name or a word like "image".

**Impact** High

**Fix**

1. Describe what the image shows and why it is there, in one short sentence. For a linked image, describe where the link goes. Use `alt=""` for decoration so screen readers skip it.
2. WordPress: fill in "Alternative text" in the block editor or Media Library. Next.js: `alt` is a required prop on `next/image`; never pass a placeholder.
3. Put text in real HTML, not inside images.

**Confirm** Re-run the test; both commands print nothing. Lighthouse Accessibility shows no "Image elements do not have [alt] attributes" failure.

**Source** https://www.w3.org/WAI/WCAG22/Understanding/non-text-content.html , https://www.w3.org/WAI/tutorials/images/ , https://developers.google.com/search/docs/appearance/google-images

### F2.13 Text has enough colour contrast

**Test** (copy-paste), macOS/Linux:
```bash
npx lighthouse {{URL}} --only-categories=accessibility --output=json --output-path=./a11y.json --chrome-flags="--headless=new"
grep -o '"color-contrast"[^}]*"score": *[0-9.]*' a11y.json
```
Windows PowerShell:
```powershell
npx lighthouse {{URL}} --only-categories=accessibility --output=json --output-path=./a11y.json --chrome-flags="--headless=new"
(Get-Content a11y.json -Raw | ConvertFrom-Json).audits.'color-contrast'.score
```
For single colours, Chrome DevTools shows the contrast ratio when you inspect an element and click its colour swatch.

**Pass if** normal text has a contrast ratio of at least 4.5:1, large text (about 24 px regular or 18.66 px bold and up) at least 3:1, and icons, input borders and focus indicators at least 3:1 against their background.

**Impact** Medium

**Fix**

1. Darken light grey text and placeholders; check text on photos and gradients at their lightest point.
2. Define accessible colours once in CSS variables so every component uses them:
   ```css
   :root { --text: #1f1f1f; --text-muted: #555555; --link: #0b57d0; }
   ```
3. Check hover, focus, disabled and dark-mode states too.

**Confirm** The `color-contrast` audit scores 1 and DevTools shows a check mark next to AA for the elements you changed.

**Source** https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html , https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html , https://developer.chrome.com/docs/devtools/accessibility/contrast

### F2.14 Page language, headings, form labels and buttons are announced correctly

**Test** (copy-paste), macOS/Linux:
```bash
curl -s {{URL}} | grep -oE '<html[^>]*>'
curl -s {{URL}} | grep -oE '<h[1-6][^>]*>' | sed -E 's/<(h[1-6]).*/\1/' | tr '\n' ' '; echo
curl -s {{URL}} | grep -oE '<(input|select|textarea)[^>]*>' | grep -vE 'type="(hidden|submit)"' | grep -vE 'aria-label|aria-labelledby|id=' | head
curl -s {{URL}} | grep -oE '<button[^>]*>\s*<(svg|img)' | head
```
Windows PowerShell:
```powershell
$h = (curl.exe -s {{URL}}) -join "`n"
([regex]::Match($h, '<html[^>]*>')).Value
(([regex]::Matches($h, '<(h[1-6])[^>]*>')) | ForEach-Object { $_.Groups[1].Value }) -join " "
([regex]::Matches($h, '<(input|select|textarea)[^>]*>')).Value | Where-Object { $_ -notmatch 'type="(hidden|submit)"|aria-label|aria-labelledby|id=' }
([regex]::Matches($h, '<button[^>]*>\s*<(svg|img)')).Value
```

**Pass if** `<html>` has a correct `lang` (for example `lang="en"`), there is one `h1` and headings do not skip levels for styling reasons, every form field has a visible `<label for>` (or an accessible name), and icon-only buttons have an `aria-label`.

**Impact** Medium

**Fix**

1. Set the language: static HTML `<html lang="en">`; Next.js in `app/layout.tsx` on the `<html>` element; WordPress themes should print `<html <?php language_attributes(); ?>>`.
2. Use headings to outline the page, not for font size. Style with CSS instead.
3. Label fields:
   ```html
   <label for="email">Email address</label>
   <input id="email" name="email" type="email" autocomplete="email">
   ```
   Placeholder text is not a label.
4. Name icon buttons: `<button aria-label="Open menu"><svg aria-hidden="true">...</svg></button>`. Use native elements (`<button>`, `<a href>`, `<nav>`, `<main>`) before ARIA roles.

**Confirm** Lighthouse Accessibility shows no failures for `html-has-lang`, `label`, `button-name`, `link-name` or `heading-order`. Test with a screen reader (VoiceOver on macOS, Narrator or NVDA on Windows): each field and button is announced with its purpose.

**Source** https://www.w3.org/WAI/WCAG22/Understanding/language-of-page.html , https://www.w3.org/WAI/WCAG22/Understanding/info-and-relationships.html , https://www.w3.org/WAI/WCAG22/Understanding/labels-or-instructions.html , https://www.w3.org/WAI/WCAG22/Understanding/name-role-value.html , https://developer.mozilla.org/en-US/docs/Web/HTML/Element/label

### F2.15 Everything works with a keyboard and focus is visible

**Test** (copy-paste)

Manual test: load the page, click the address bar, then press Tab repeatedly through the whole page. Also search the CSS:
macOS/Linux:
```bash
grep -rnE "outline: *(none|0)" --include=*.css --include=*.scss --include=*.tsx . | grep -v node_modules | head
```
Windows PowerShell:
```powershell
Get-ChildItem -Recurse -Include *.css,*.scss,*.tsx -ErrorAction SilentlyContinue | Where-Object { $_.FullName -notmatch 'node_modules' } | Select-String -Pattern "outline: *(none|0)" | Select-Object -First 10
```

**Pass if** every link, button, menu and form control can be reached and used with Tab, Shift+Tab, Enter, Space and Escape, the focused item always has a clearly visible outline, and the focused item is never completely hidden behind a sticky header, cookie bar or chat widget.

**Impact** Medium

**Fix**

1. Never remove focus outlines without a replacement. A clear style for keyboard users:
   ```css
   :focus-visible { outline: 3px solid #0b57d0; outline-offset: 2px; }
   ```
2. Stop sticky headers from covering focused items:
   ```css
   html { scroll-padding-top: 80px; } /* match your header height */
   ```
3. Make custom menus and dialogs keyboard friendly: open with Enter or Space, close with Escape, return focus to the button that opened them (the native `<dialog>` element handles much of this). Add a "Skip to main content" link as the first focusable item.

**Confirm** Repeat the Tab walk-through: nothing is skipped, trapped or hidden, and focus is always visible.

**Source** https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html , https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html , https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html , https://developer.mozilla.org/en-US/docs/Web/CSS/:focus-visible

### F2.16 Tap targets are big enough and zoom is allowed

**Test** (copy-paste), macOS/Linux:
```bash
curl -s {{URL}} | grep -io '<meta[^>]*name="viewport"[^>]*>'
```
Windows PowerShell:
```powershell
(curl.exe -s {{URL}} | Select-String -Pattern '<meta[^>]*name="viewport"[^>]*>').Matches.Value
```
Then, in Chrome DevTools device mode at 320 px wide, and with the browser zoomed to 200%, use the page normally.

**Pass if** the viewport tag does not contain `user-scalable=no` or `maximum-scale=1`; buttons and links are at least 24 by 24 CSS pixels (or have enough space around them); and at 320 px wide or 200% zoom, content reflows without sideways scrolling or cut-off text.

**Impact** Medium

**Fix**

1. Use `<meta name="viewport" content="width=device-width, initial-scale=1">` and nothing that blocks zoom.
2. Give small controls more room:
   ```css
   .icon-button { min-width: 44px; min-height: 44px; }
   ```
   24 px is the WCAG 2.2 AA minimum; 44 px or more is more comfortable on phones (rule of thumb).
3. Use relative units (`rem`) for font sizes and flexible layouts (flexbox, grid, `max-width: 100%`) so text can grow. Space out inline links in dense footers and menus.

**Confirm** Lighthouse Accessibility shows no `meta-viewport` or `target-size` failures, and the 320 px and 200% zoom checks pass by eye.

**Source** https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html , https://www.w3.org/WAI/WCAG22/Understanding/reflow.html , https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html , https://developer.mozilla.org/en-US/docs/Web/HTML/Viewport_meta_tag

### F2.17 Forms and logins do not trap people

**Test** (copy-paste)

Look in the code of sign-up, contact, checkout and login forms:
macOS/Linux:
```bash
grep -rnE "onpaste *= *\"?return false|onPaste=\{[^}]*preventDefault|autocomplete=\"off\"" --include=*.html --include=*.tsx --include=*.php . | grep -v node_modules | head
```
Windows PowerShell:
```powershell
Get-ChildItem -Recurse -Include *.html,*.tsx,*.php -ErrorAction SilentlyContinue | Where-Object { $_.FullName -notmatch 'node_modules' } | Select-String -Pattern 'onpaste *= *"?return false|onPaste=\{[^}]*preventDefault|autocomplete="off"' | Select-Object -First 10
```
Then fill each form with a mistake on purpose and see what happens.

**Pass if** errors are described in text next to the field (not only by colour), people are not asked to re-type information they already gave in the same process, and login does not depend on solving a puzzle or memorising something without an alternative (password managers and paste must work).

**Impact** Medium

**Fix**

1. Show the error in words and link it to the field:
   ```html
   <input id="phone" aria-describedby="phone-error" aria-invalid="true">
   <p id="phone-error">Please enter a phone number with area code.</p>
   ```
2. Allow paste and autofill in password and code fields; use `autocomplete="current-password"`, `"new-password"`, `"one-time-code"`, `"email"`, `"tel"`.
3. Pre-fill information the visitor already entered earlier in a multi-step form, or offer "same as billing address". Keep help (phone, email or chat link) in the same place on every page.

**Confirm** Complete each form with only a keyboard and with a password manager; errors are read out by a screen reader.

**Source** https://www.w3.org/WAI/WCAG22/Understanding/error-identification.html , https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html , https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html , https://www.w3.org/WAI/WCAG22/Understanding/consistent-help.html , https://developer.mozilla.org/en-US/docs/Web/HTML/Attributes/autocomplete

## Owner-friendly explanations

| Term | What it means for your business |
|---|---|
| Core Web Vitals | Google's three measurements of whether real visitors find your pages quick, responsive and steady. |
| LCP (Largest Contentful Paint) | How long until the main picture or headline appears; aim for 2.5 seconds or less. |
| INP (Interaction to Next Paint) | How quickly the page reacts when someone taps or clicks; aim for 0.2 seconds or less. |
| CLS (Cumulative Layout Shift) | How much the page jumps around while loading; aim for 0.1 or less. |
| 75th percentile (p75) | The score that three out of four visits meet or beat, so most visitors get at least this experience. |
| Field data | Measurements from real visitors using Chrome over the last 28 days. |
| CrUX | The Chrome User Experience Report, Google's public collection of real-visitor speed data. |
| PageSpeed Insights | A free Google tool that shows both real-visitor data and a lab test for any page. |
| Lighthouse | The testing engine behind PageSpeed Insights that developers can also run themselves. |
| TTFB (time to first byte) | How long your server takes to start answering; slow hosting makes everything else slow. |
| CDN | A network of servers around the world that keeps copies of your site close to visitors. |
| Lazy loading | Waiting to load images until the visitor scrolls near them; good for lower images, bad for the main one. |
| Render-blocking | Files the browser must finish before it can show anything, which delays the first view. |
| Back/forward cache | A browser feature that makes the Back button instant if the page allows it. |
| WCAG 2.2 AA | The widely used accessibility standard that sets the minimum bar for people with disabilities. |
| Alt text | A short written description of an image for people who cannot see it, and for search engines. |
| Contrast ratio | How much text stands out from its background; too low and many people cannot read it. |
| Focus indicator | The outline that shows keyboard users where they are on the page. |

## Sources (checked 2026-12-12)

- web.dev, Web Vitals thresholds and metric guides: https://web.dev/articles/vitals , https://web.dev/articles/optimize-lcp , https://web.dev/articles/optimize-inp , https://web.dev/articles/optimize-cls
- web.dev, TTFB, Fetch Priority, long tasks: https://web.dev/articles/ttfb , https://web.dev/articles/fetch-priority , https://web.dev/articles/optimize-long-tasks
- web.dev, HTTP cache, back/forward cache, web fonts: https://web.dev/articles/http-cache , https://web.dev/articles/bfcache , https://web.dev/learn/performance/optimize-web-fonts
- Google Search Central, Core Web Vitals and page experience: https://developers.google.com/search/docs/appearance/core-web-vitals , https://developers.google.com/search/docs/appearance/page-experience
- Google, PageSpeed Insights API v5 (enum values `MOBILE`, `DESKTOP`, `PERFORMANCE`, `ACCESSIBILITY`, `BEST_PRACTICES`, `SEO`): https://developers.google.com/speed/docs/insights/rest/v5/pagespeedapi/runpagespeed
- Chrome for Developers, CrUX API and Lighthouse: https://developer.chrome.com/docs/crux/api , https://developer.chrome.com/docs/lighthouse/overview
- W3C, WCAG 2.2 Understanding documents and images tutorial: https://www.w3.org/WAI/WCAG22/Understanding/ , https://www.w3.org/WAI/tutorials/images/
- MDN, responsive images, font-display, Cache-Control, :focus-visible, autocomplete: https://developer.mozilla.org/
- Next.js, Image (Next.js 16: `preload` replaces deprecated `priority`), Script, Fonts: https://nextjs.org/docs/app/api-reference/components/image
- WordPress developer reference: https://developer.wordpress.org/reference/functions/wp_enqueue_script/
- Cloudflare, Cache Rules and compression: https://developers.cloudflare.com/cache/how-to/cache-rules/ , https://developers.cloudflare.com/speed/optimization/content/compression/
- nginx, proxy cache and gzip modules: https://nginx.org/en/docs/http/ngx_http_proxy_module.html , https://nginx.org/en/docs/http/ngx_http_gzip_module.html
