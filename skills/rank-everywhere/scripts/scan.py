#!/usr/bin/env python3
"""rank-everywhere scanner: one-page evidence collector for search and AI visibility.

Standard library only (Python 3.8+). Fetches a page, its robots.txt, sitemap and
llms.txt, and reports facts an agent needs for an audit. It never guesses:
anything it could not measure is reported as null with a reason.

Usage:
  python scan.py https://example.com/
  python scan.py https://example.com/pricing --format markdown
  python scan.py https://example.com/ --bot-check      # also fetch as AI bots (your own sites only)
  python scan.py https://example.com/ --path /blog/    # robots check for a path

MIT License. Part of https://github.com/parvadiyaswet/rank-everywhere
"""

import argparse
import gzip
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib
from html.parser import HTMLParser

VERSION = "1.0.3"
TIMEOUT = 25
MAX_BYTES = 6 * 1024 * 1024
BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0 Safari/537.36 rank-everywhere/" + VERSION)

# Robots.txt product tokens checked, with what each operator documents it for.
# Re-check operator docs before relying on purposes; they change.
BOTS = [
    ("Googlebot", "Google Search (also AI Overviews and AI Mode)"),
    ("Google-Extended", "Gemini training and grounding outside Search (no own crawler)"),
    ("Bingbot", "Bing Search and Copilot answers"),
    ("OAI-SearchBot", "ChatGPT search results"),
    ("ChatGPT-User", "ChatGPT fetches a page a user asked about"),
    ("GPTBot", "OpenAI model training"),
    ("Claude-SearchBot", "Claude search results"),
    ("Claude-User", "Claude fetches a page a user asked about"),
    ("ClaudeBot", "Anthropic model training"),
    ("PerplexityBot", "Perplexity search results"),
    ("Perplexity-User", "Perplexity user-requested fetches"),
    ("Applebot", "Apple search (Siri, Spotlight, Safari)"),
    ("Applebot-Extended", "Apple model training (no own crawler)"),
    ("CCBot", "Common Crawl dataset (widely used for training)"),
    ("meta-externalagent", "Meta model training"),
    ("meta-webindexer", "Meta AI search citations"),
]

# User-agent strings used only with --bot-check to see whether a CDN or firewall
# treats these bots differently. Servers may verify real bots by IP, so a pass
# here is a good sign, not proof.
BOT_UAS = {
    "Googlebot": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    "OAI-SearchBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot",
    "GPTBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; GPTBot/1.1; +https://openai.com/gptbot",
    "ClaudeBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ClaudeBot/1.0; +claudebot@anthropic.com)",
    "PerplexityBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)",
    "Bingbot": "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)",
}

QUESTION_WORDS = ("how", "what", "why", "when", "where", "which", "who", "is", "are",
                  "can", "do", "does", "should", "will")


# ---------------------------------------------------------------- fetching

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _decode_body(raw, encoding_header):
    enc = (encoding_header or "").lower()
    try:
        # decompressobj tolerates a body cut off at MAX_BYTES and returns what it could read
        if "gzip" in enc:
            return zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(raw)
        if "deflate" in enc:
            return zlib.decompressobj().decompress(raw)
    except Exception:
        pass
    return raw


_SSL = {"ctx": None, "certifi": False}


def _ssl_context():
    if _SSL["ctx"] is None:
        _SSL["ctx"] = ssl.create_default_context()
    return _SSL["ctx"]


def _switch_to_certifi():
    """Python's own root store can lag behind new CAs (for example Let's Encrypt's
    2025+ roots, which GitHub Pages uses). If the optional certifi package is
    installed, retry with its bundle. Returns True if the context changed."""
    if _SSL["certifi"]:
        return False
    try:
        import certifi
    except ImportError:
        return False
    _SSL["ctx"] = ssl.create_default_context(cafile=certifi.where())
    _SSL["certifi"] = True
    return True


def fetch(url, ua=BROWSER_UA, follow=True, max_hops=10):
    """Fetch url, following redirects by hand so the chain can be reported."""
    opener = urllib.request.build_opener(NoRedirect, urllib.request.HTTPSHandler(context=_ssl_context()))
    chain = []
    current = url
    start = time.time()
    for _ in range(max_hops + 1):
        req = urllib.request.Request(current, headers={
            "User-Agent": ua,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Encoding": "gzip, deflate",
        })
        t0 = time.time()
        try:
            resp = opener.open(req, timeout=TIMEOUT)
            status, headers = resp.status, resp.headers
            raw = resp.read(MAX_BYTES)
        except urllib.error.HTTPError as e:
            status, headers = e.code, e.headers
            try:
                raw = e.read(MAX_BYTES)
            except Exception:
                raw = b""
        except Exception as e:  # DNS, TLS, timeout
            if "CERTIFICATE_VERIFY_FAILED" in str(e) and _switch_to_certifi():
                return fetch(url, ua=ua, follow=follow, max_hops=max_hops)
            return {"url": url, "final_url": current, "status": None, "error": str(e),
                    "redirects": chain, "headers": {}, "body": "", "ttfb_ms": None}
        ttfb = int((time.time() - t0) * 1000)
        if status in (301, 302, 303, 307, 308) and follow and headers.get("Location"):
            nxt = urllib.parse.urljoin(current, headers.get("Location"))
            chain.append({"from": current, "status": status, "to": nxt})
            current = nxt
            continue
        body = _decode_body(raw, headers.get("Content-Encoding"))
        charset = headers.get_content_charset() or "utf-8"
        try:
            text = body.decode(charset, errors="replace")
        except LookupError:
            text = body.decode("utf-8", errors="replace")
        meta_cs = re.search(r'<meta[^>]+charset=["\']?([\w-]+)', text[:3000], re.I)
        if meta_cs and not headers.get_content_charset():
            try:
                text = body.decode(meta_cs.group(1), errors="replace")
            except LookupError:
                pass
        return {"url": url, "final_url": current, "status": status, "error": None,
                "redirects": chain, "headers": {k.lower(): v for k, v in headers.items()},
                "body": text, "ttfb_ms": ttfb, "total_ms": int((time.time() - start) * 1000),
                "bytes": len(body)}
    return {"url": url, "final_url": current, "status": None, "error": "too many redirects",
            "redirects": chain, "headers": {}, "body": "", "ttfb_ms": None}


# ---------------------------------------------------------------- HTML parsing

class PageParser(HTMLParser):
    SKIP = {"script", "style", "noscript", "template", "svg"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = None
        self._in_title = False
        self.meta = {}
        self.links_rel = {}
        self.html_lang = None
        self.headings = []
        self._heading = None
        self.text_parts = []
        self._skip_depth = 0
        self.images = 0
        self.images_no_alt = 0
        self.anchors = []
        self.jsonld = []
        self._in_jsonld = False
        self._jsonld_buf = []
        self.times = []
        self.paragraphs = []
        self._in_p = False
        self._p_buf = []
        self.hreflang = []
        self.h1_seen_at = None

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html":
            self.html_lang = a.get("lang")
        elif tag == "title" and self.title is None:
            self._in_title = True
            self._title_buf = []
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if key and "content" in a:
                self.meta.setdefault(key, a["content"])
        elif tag == "link":
            rel = a.get("rel", "").lower()
            if rel == "alternate" and a.get("hreflang"):
                self.hreflang.append({"hreflang": a["hreflang"], "href": a.get("href")})
            elif rel:
                self.links_rel.setdefault(rel, a.get("href"))
        elif tag in ("h1", "h2", "h3"):
            self._heading = [tag, []]
        elif tag == "img":
            self.images += 1
            if "alt" not in a:
                self.images_no_alt += 1
        elif tag == "a" and a.get("href"):
            self.anchors.append({"href": a["href"], "rel": a.get("rel", "")})
        elif tag == "script" and "ld+json" in a.get("type", "").lower():
            self._in_jsonld = True
            self._jsonld_buf = []
        elif tag == "time":
            self.times.append(a.get("datetime", ""))
        elif tag == "p":
            self._in_p = True
            self._p_buf = []
        if tag in self.SKIP:
            self._skip_depth += 1

    def handle_endtag(self, tag):
        if tag == "title" and self._in_title:
            self._in_title = False
            self.title = "".join(self._title_buf).strip()
        elif tag in ("h1", "h2", "h3") and self._heading and self._heading[0] == tag:
            self.headings.append((tag, " ".join("".join(self._heading[1]).split())))
            if tag == "h1" and self.h1_seen_at is None:
                self.h1_seen_at = len(self.paragraphs)
            self._heading = None
        elif tag == "script" and self._in_jsonld:
            self._in_jsonld = False
            self.jsonld.append("".join(self._jsonld_buf))
        elif tag == "p" and self._in_p:
            self._in_p = False
            txt = " ".join("".join(self._p_buf).split())
            if txt:
                self.paragraphs.append(txt)
        if tag in self.SKIP and self._skip_depth:
            self._skip_depth -= 1

    def handle_data(self, data):
        if self._in_jsonld:
            self._jsonld_buf.append(data)
            return
        if self._in_title:
            self._title_buf.append(data)
        if self._skip_depth:
            return
        if self._heading is not None:
            self._heading[1].append(data)
        if self._in_p:
            self._p_buf.append(data)
        self.text_parts.append(data)


def collect_types(node, out):
    if isinstance(node, dict):
        t = node.get("@type")
        if isinstance(t, list):
            out.extend(str(x) for x in t)
        elif t:
            out.append(str(t))
        for v in node.values():
            collect_types(v, out)
    elif isinstance(node, list):
        for v in node:
            collect_types(v, out)


def find_key(node, key, out):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == key:
                out.append(v)
            find_key(v, key, out)
    elif isinstance(node, list):
        for v in node:
            find_key(v, key, out)


# ---------------------------------------------------------------- robots.txt (RFC 9309)

def parse_robots(text):
    groups, current, last_was_agent = [], None, False
    sitemaps = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        field, value = line.split(":", 1)
        field, value = field.strip().lower(), value.strip()
        if field == "user-agent":
            if not last_was_agent:
                current = {"agents": [], "rules": []}
                groups.append(current)
            current["agents"].append(value.lower())
            last_was_agent = True
        elif field in ("allow", "disallow"):
            last_was_agent = False
            if current is not None:
                current["rules"].append((field, value))
        elif field == "sitemap":
            sitemaps.append(value)
        else:
            last_was_agent = False
    return groups, sitemaps


def _rule_regex(path):
    anchored = path.endswith("$")
    if anchored:
        path = path[:-1]
    pattern = "".join(".*" if ch == "*" else re.escape(ch) for ch in path)
    return re.compile("^" + pattern + ("$" if anchored else ""))


def robots_verdict(groups, agent, path):
    token = agent.lower()
    matched = [g for g in groups if token in g["agents"]]
    which = token
    if not matched:
        matched = [g for g in groups if "*" in g["agents"]]
        which = "*"
    if not matched:
        return {"allowed": True, "group": None, "rule": None}
    rules = [r for g in matched for r in g["rules"]]
    best = None
    for kind, value in rules:
        if value == "":
            continue  # empty Disallow means allow all
        if _rule_regex(value).match(path):
            length = len(value)
            if best is None or length > best[0] or (length == best[0] and kind == "allow"):
                best = (length, kind, value)
    allowed = True if best is None else best[1] == "allow"
    return {"allowed": allowed, "group": which,
            "rule": None if best is None else "%s: %s" % (best[1].capitalize(), best[2])}


# ---------------------------------------------------------------- main scan

VALUE_DIRECTIVES = ("max-snippet", "max-image-preview", "max-video-preview", "unavailable_after")


def is_noindex(*values):
    """True if any robots meta or X-Robots-Tag value contains noindex or none as a directive."""
    for value in values:
        for part in (value or "").split(","):
            part = part.strip().lower()
            if ":" in part:
                prefix, rest = part.split(":", 1)
                if prefix.strip() not in VALUE_DIRECTIVES:
                    part = rest.strip()  # "googlebot: noindex" -> "noindex"
            if part in ("noindex", "none"):
                return True
    return False


def _host(netloc):
    host = netloc.lower().split(":", 1)[0]
    return host[4:] if host.startswith("www.") else host


def scan(url, check_path=None, bot_check=False):
    report = {"tool": "rank-everywhere scan.py", "version": VERSION,
              "scanned_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "input_url": url}
    page = fetch(url)
    report["fetch"] = {k: page.get(k) for k in ("final_url", "status", "error", "redirects", "ttfb_ms", "total_ms", "bytes")}
    h = page.get("headers", {})
    report["headers"] = {k: h.get(k) for k in ("content-type", "x-robots-tag", "cache-control",
                                                "strict-transport-security", "content-security-policy",
                                                "last-modified", "server", "link")}
    final = page.get("final_url") or url
    parsed = urllib.parse.urlsplit(final)
    origin = "%s://%s" % (parsed.scheme, parsed.netloc)

    p = PageParser()
    if page.get("body"):
        try:
            p.feed(page["body"])
        except Exception as e:
            report["parse_error"] = str(e)
    words = " ".join(" ".join(p.text_parts).split()).split()

    canonical = p.links_rel.get("canonical")
    canonical_abs = urllib.parse.urljoin(final, canonical) if canonical else None
    robots_meta = ", ".join(v for k, v in p.meta.items() if k in ("robots", "googlebot")) or None
    noindex = is_noindex(robots_meta, h.get("x-robots-tag"))

    internal = external = nofollow = 0
    for a in p.anchors:
        href = a["href"].strip()
        if href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        absu = urllib.parse.urlsplit(urllib.parse.urljoin(final, href))
        if _host(absu.netloc) == _host(parsed.netloc):
            internal += 1
        else:
            external += 1
        if "nofollow" in a["rel"] or "sponsored" in a["rel"] or "ugc" in a["rel"]:
            nofollow += 1

    jsonld_blocks, types, invalid = [], [], 0
    for raw in p.jsonld:
        try:
            data = json.loads(raw)
            jsonld_blocks.append(data)
            collect_types(data, types)
        except ValueError:
            invalid += 1
    date_pub, date_mod, authors, same_as = [], [], [], []
    for b in jsonld_blocks:
        find_key(b, "datePublished", date_pub)
        find_key(b, "dateModified", date_mod)
        find_key(b, "author", authors)
        find_key(b, "sameAs", same_as)

    h1s = [t for tag, t in p.headings if tag == "h1"]
    subheads = [t for tag, t in p.headings if tag in ("h2", "h3")]
    q_heads = [t for t in subheads if t.endswith("?") or t.lower().split(" ", 1)[0] in QUESTION_WORDS]
    after_h1 = p.paragraphs[p.h1_seen_at:] if p.h1_seen_at is not None else p.paragraphs
    first_para = next((x for x in after_h1 if len(x.split()) >= 20), None) or \
        next((x for x in p.paragraphs if len(x.split()) >= 20), None)

    report["page"] = {
        "title": p.title, "title_chars": len(p.title) if p.title else 0,
        "meta_description": p.meta.get("description"),
        "meta_description_chars": len(p.meta.get("description") or ""),
        "robots_meta": robots_meta, "noindex": noindex,
        "canonical": canonical_abs,
        "canonical_is_self": (canonical_abs or "").rstrip("/") == final.rstrip("/") if canonical_abs else None,
        "lang": p.html_lang, "viewport": "viewport" in p.meta,
        "h1": h1s, "h1_count": len(h1s),
        "subheadings": subheads[:40], "question_subheadings": len(q_heads),
        "word_count_without_js": len(words),
        "first_paragraph": first_para[:400] if first_para else None,
        "first_paragraph_words": len(first_para.split()) if first_para else 0,
        "images": p.images, "images_missing_alt": p.images_no_alt,
        "links_internal": internal, "links_external": external, "links_qualified_rel": nofollow,
        "hreflang": p.hreflang[:50],
        "open_graph": sorted(k for k in p.meta if k.startswith("og:")),
        "time_elements": [t for t in p.times if t][:10],
    }
    report["structured_data"] = {
        "jsonld_blocks": len(p.jsonld), "jsonld_invalid": invalid,
        "types": sorted(set(types)), "date_published": date_pub[:5], "date_modified": date_mod[:5],
        "authors": authors[:5], "same_as": same_as[:20],
    }

    # robots.txt
    rb = fetch(origin + "/robots.txt")
    robots = {"url": origin + "/robots.txt", "status": rb.get("status"), "error": rb.get("error")}
    groups, sitemaps = ([], [])
    if rb.get("status") == 200:
        groups, sitemaps = parse_robots(rb.get("body", ""))
        robots["bytes"] = rb.get("bytes")
    elif rb.get("status") and 400 <= rb["status"] < 500:
        robots["note"] = "4xx robots.txt: crawlers treat the site as having no restrictions"
    elif rb.get("status") and rb["status"] >= 500:
        robots["note"] = "5xx robots.txt: Google pauses crawling, then falls back to a cached copy"
    path = check_path or (parsed.path or "/")
    robots["checked_path"] = path
    robots["sitemaps_declared"] = sitemaps
    robots["bots"] = []
    for name, purpose in BOTS:
        v = robots_verdict(groups, name, path) if groups else {"allowed": True, "group": None, "rule": None}
        robots["bots"].append({"bot": name, "purpose": purpose, **v})
    report["robots_txt"] = robots

    # sitemap
    sm_url = sitemaps[0] if sitemaps else origin + "/sitemap.xml"
    sm = fetch(sm_url)
    sm_info = {"url": sm_url, "status": sm.get("status")}
    if sm.get("status") == 200:
        body = sm.get("body", "")
        sm_info["is_index"] = "<sitemapindex" in body
        sm_info["loc_count"] = len(re.findall(r"<loc>", body))
        sm_info["has_lastmod"] = "<lastmod>" in body
    report["sitemap"] = sm_info

    # llms.txt (optional; not used by Google Search)
    ll = fetch(origin + "/llms.txt", follow=True)
    report["llms_txt"] = {"status": ll.get("status"),
                          "present": ll.get("status") == 200 and not ll.get("body", "").lstrip().startswith("<")}

    # 404 handling
    probe = fetch(origin + "/rank-everywhere-404-probe-%d" % int(time.time()))
    report["not_found_probe"] = {"status": probe.get("status"),
                                 "soft_404_risk": probe.get("status") == 200}

    if bot_check:
        results = []
        for bot, ua in BOT_UAS.items():
            r = fetch(final, ua=ua)
            results.append({"bot": bot, "status": r.get("status"), "error": r.get("error"),
                            "bytes": r.get("bytes"),
                            "same_as_browser": r.get("status") == page.get("status")})
        report["bot_fetch"] = {"note": "User-agent test only. Real bots may be verified by IP.",
                               "results": results}

    report["not_measured"] = [
        "Core Web Vitals and Lighthouse (use PageSpeed Insights API or Lighthouse CLI)",
        "JavaScript-rendered content (this scan reads raw HTML only)",
        "Off-site mentions and AI answer citations",
        "Search Console and analytics data",
    ]
    return report


def fetch_hint(error):
    e = (error or "").lower()
    if "certificate" in e or "ssl" in e:
        return ("TLS certificate check failed. If the site opens fine in a browser, this computer's Python "
                "is probably missing newer root certificates. Run 'python -m pip install --upgrade certifi' "
                "(the scanner uses certifi automatically when it is installed); on macOS you can also run "
                "'Install Certificates.command'. If browsers also warn, the site's certificate is broken.")
    if "getaddrinfo" in e or "name or service" in e or "nodename" in e:
        return "The domain name did not resolve. Check the spelling and the DNS records."
    if "timed out" in e or "timeout" in e:
        return "The server did not answer in time. Try again, or check whether a firewall blocks scripts."
    if "refused" in e:
        return "The server refused the connection. Check that the site is up on that port."
    if "redirect" in e:
        return "The URL redirects in a loop or through too many hops. Check the redirect rules."
    return "Check that the URL opens in a browser, then try again."


def to_markdown(r):
    pg, sd, rb, f = r["page"], r["structured_data"], r["robots_txt"], r["fetch"]
    yes = lambda b: "yes" if b else "no"
    out = ["# rank-everywhere scan", "",
           "- URL: %s -> %s (status %s, %s redirect(s), TTFB %s ms)" % (
               r["input_url"], f.get("final_url"), f.get("status"), len(f.get("redirects") or []), f.get("ttfb_ms")),
           "- Scanned: %s" % r["scanned_at"], ""]
    if f.get("error"):
        out += ["> **Could not fetch the page:** %s" % f["error"], ">",
                "> %s" % fetch_hint(f["error"]),
                "> Everything below is empty because of this, not because the page lacks it.", ""]
    out += ["## Indexing", "",
           "- noindex: %s | robots meta: %s | X-Robots-Tag: %s" % (yes(pg["noindex"]), pg["robots_meta"], r["headers"].get("x-robots-tag")),
           "- canonical: %s (self: %s)" % (pg["canonical"], pg["canonical_is_self"]),
           "- 404 probe status: %s (soft-404 risk: %s)" % (r["not_found_probe"]["status"], yes(r["not_found_probe"]["soft_404_risk"])),
           "- HSTS: %s" % yes(r["headers"].get("strict-transport-security")), "",
           "## Page", "",
           "- Title (%d chars): %s" % (pg["title_chars"], pg["title"]),
           "- Meta description (%d chars): %s" % (pg["meta_description_chars"], pg["meta_description"]),
           "- H1 (%d): %s" % (pg["h1_count"], " | ".join(pg["h1"])),
           "- Words readable without JavaScript: %d" % pg["word_count_without_js"],
           "- First paragraph (%d words): %s" % (pg["first_paragraph_words"], pg["first_paragraph"]),
           "- Question-style subheadings: %d of %d" % (pg["question_subheadings"], len(pg["subheadings"])),
           "- Images: %d, missing alt: %d" % (pg["images"], pg["images_missing_alt"]),
           "- Links: %d internal, %d external" % (pg["links_internal"], pg["links_external"]), "",
           "## Structured data", "",
           "- JSON-LD blocks: %d (invalid: %d)" % (sd["jsonld_blocks"], sd["jsonld_invalid"]),
           "- Types: %s" % (", ".join(sd["types"]) or "none"),
           "- dateModified: %s | sameAs links: %d" % (sd["date_modified"][0] if sd["date_modified"] else "none", len(sd["same_as"])), "",
           "## Robots.txt for %s (status %s)" % (rb["checked_path"], rb["status"]), "",
           "| Bot | Allowed | Matched group | Rule | Purpose |", "|---|---|---|---|---|"]
    for b in rb["bots"]:
        out.append("| %s | %s | %s | %s | %s |" % (b["bot"], yes(b["allowed"]), b["group"] or "-", b["rule"] or "-", b["purpose"]))
    sm = r["sitemap"]
    out += ["", "## Sitemap and llms.txt", "",
            "- Sitemap %s: status %s, %s <loc> entries%s" % (sm["url"], sm["status"], sm.get("loc_count", "?"),
                                                             " (index file)" if sm.get("is_index") else ""),
            "- llms.txt present: %s (optional; Google Search does not use it)" % yes(r["llms_txt"]["present"])]
    if "bot_fetch" in r:
        out += ["", "## Fetch as bots (user-agent test)", "", "| Bot | Status | Same as browser |", "|---|---|---|"]
        for b in r["bot_fetch"]["results"]:
            out.append("| %s | %s | %s |" % (b["bot"], b["status"] or b["error"], yes(b["same_as_browser"])))
    out += ["", "## Not measured by this scan", ""] + ["- " + x for x in r["not_measured"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Collect search and AI visibility evidence for one URL.")
    ap.add_argument("url")
    ap.add_argument("--format", choices=["json", "markdown"], default="json")
    ap.add_argument("--path", help="path to test in robots.txt (default: the URL's path)")
    ap.add_argument("--bot-check", action="store_true", help="also fetch the page with search and AI bot user-agents (use on your own sites only)")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    url = args.url if re.match(r"^https?://", args.url) else "https://" + args.url
    result = scan(url, check_path=args.path, bot_check=args.bot_check)
    if args.format == "markdown":
        sys.stdout.write(to_markdown(result) + "\n")
    else:
        json.dump(result, sys.stdout, indent=2, ensure_ascii=False, default=str)
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
