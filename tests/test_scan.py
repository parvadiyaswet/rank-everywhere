"""Offline tests for scan.py. Run: python -m unittest discover -s tests"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "rank-everywhere", "scripts"))
import scan  # noqa: E402

ROBOTS = """
# comment
User-agent: *
Allow: /
Disallow: /private/

User-agent: GPTBot
User-agent: ClaudeBot
Disallow: /

User-agent: OAI-SearchBot
Disallow: /drafts/
Allow: /drafts/public$

Sitemap: https://example.com/sitemap.xml
"""


class RobotsTests(unittest.TestCase):
    def setUp(self):
        self.groups, self.sitemaps = scan.parse_robots(ROBOTS)

    def verdict(self, bot, path):
        return scan.robots_verdict(self.groups, bot, path)["allowed"]

    def test_sitemap_found(self):
        self.assertEqual(self.sitemaps, ["https://example.com/sitemap.xml"])

    def test_star_group_applies_to_unnamed_bot(self):
        self.assertTrue(self.verdict("Googlebot", "/"))
        self.assertFalse(self.verdict("Googlebot", "/private/page"))

    def test_grouped_user_agents_share_rules(self):
        self.assertFalse(self.verdict("GPTBot", "/"))
        self.assertFalse(self.verdict("ClaudeBot", "/blog/"))

    def test_named_group_replaces_star_group(self):
        # OAI-SearchBot has its own group, so the * group's /private/ rule does not apply.
        self.assertTrue(self.verdict("OAI-SearchBot", "/private/page"))
        self.assertFalse(self.verdict("OAI-SearchBot", "/drafts/x"))

    def test_longest_match_and_end_anchor(self):
        self.assertTrue(self.verdict("OAI-SearchBot", "/drafts/public"))
        self.assertFalse(self.verdict("OAI-SearchBot", "/drafts/public/more"))

    def test_token_match_is_case_insensitive(self):
        self.assertFalse(self.verdict("gptbot", "/"))

    def test_empty_disallow_allows(self):
        groups, _ = scan.parse_robots("User-agent: *\nDisallow:\n")
        self.assertTrue(scan.robots_verdict(groups, "Googlebot", "/x")["allowed"])

    def test_wildcard(self):
        groups, _ = scan.parse_robots("User-agent: *\nDisallow: /*.pdf$\n")
        self.assertFalse(scan.robots_verdict(groups, "Bingbot", "/files/a.pdf")["allowed"])
        self.assertTrue(scan.robots_verdict(groups, "Bingbot", "/files/a.pdf?x=1")["allowed"])


class ParserTests(unittest.TestCase):
    HTML = """<!doctype html><html lang="en"><head>
    <title>Example title</title>
    <meta name="description" content="Short description.">
    <meta name="robots" content="index, follow">
    <link rel="canonical" href="/page">
    <script type="application/ld+json">{"@context":"https://schema.org","@graph":[
      {"@type":"Organization","sameAs":["https://x.com/example"]},
      {"@type":["Article","NewsArticle"],"dateModified":"2026-12-01"}]}</script>
    <script>var hidden = "not counted";</script>
    </head><body>
    <h1>Main heading</h1>
    <p>This first paragraph answers the main question directly in one clear sentence for readers.</p>
    <h2>How much does it cost?</h2><h2>Pricing table</h2>
    <img src="a.png" alt="A"><img src="b.png">
    <a href="/about">About</a><a href="https://other.org" rel="sponsored">Partner</a>
    </body></html>"""

    def setUp(self):
        self.p = scan.PageParser()
        self.p.feed(self.HTML)

    def test_basics(self):
        self.assertEqual(self.p.title, "Example title")
        self.assertEqual(self.p.meta["description"], "Short description.")
        self.assertEqual(self.p.html_lang, "en")
        self.assertEqual(self.p.links_rel["canonical"], "/page")

    def test_headings_and_images(self):
        self.assertIn(("h1", "Main heading"), self.p.headings)
        self.assertEqual(self.p.images, 2)
        self.assertEqual(self.p.images_no_alt, 1)

    def test_scripts_not_in_text(self):
        self.assertNotIn("not counted", " ".join(self.p.text_parts))

    def test_jsonld_types(self):
        import json
        types = []
        scan.collect_types(json.loads(self.p.jsonld[0]), types)
        self.assertEqual(sorted(types), ["Article", "NewsArticle", "Organization"])

    def test_host_normalization(self):
        self.assertEqual(scan._host("WWW.Example.com:443"), "example.com")
        self.assertEqual(scan._host("web.example.com"), "web.example.com")




class ErrorReportTests(unittest.TestCase):
    def test_markdown_explains_fetch_error(self):
        r = scan.scan("https://unreachable.invalid/")
        md = scan.to_markdown(r)
        self.assertIn("Could not fetch the page", md)
        self.assertIn("did not resolve", md)

    def test_hint_for_certificate(self):
        self.assertIn("certificate", scan.fetch_hint("[SSL: CERTIFICATE_VERIFY_FAILED]"))


class NoindexTests(unittest.TestCase):
    def test_value_none_is_not_noindex(self):
        self.assertFalse(scan.is_noindex("index, follow, max-image-preview:none"))

    def test_plain_and_prefixed_noindex(self):
        self.assertTrue(scan.is_noindex("noindex, follow"))
        self.assertTrue(scan.is_noindex(None, "googlebot: noindex"))
        self.assertTrue(scan.is_noindex("none"))
        self.assertFalse(scan.is_noindex("index, follow", None))


class DecodeTests(unittest.TestCase):
    def test_truncated_gzip_still_decodes(self):
        import gzip
        body = ("<p>" + "word " * 5000 + "</p>").encode()
        cut = gzip.compress(body)[:-40]
        out = scan._decode_body(cut, "gzip")
        self.assertTrue(out.startswith(b"<p>word"))

class CertifiFallbackTests(unittest.TestCase):
    def test_switch_happens_once(self):
        saved = dict(scan._SSL)
        try:
            scan._SSL.update({"ctx": None, "certifi": False})
            try:
                import certifi  # noqa: F401
                has = True
            except ImportError:
                has = False
            self.assertEqual(scan._switch_to_certifi(), has)
            self.assertFalse(scan._switch_to_certifi())
        finally:
            scan._SSL.clear()
            scan._SSL.update(saved)

    def test_hint_mentions_certifi(self):
        self.assertIn("certifi", scan.fetch_hint("CERTIFICATE_VERIFY_FAILED"))


if __name__ == "__main__":
    unittest.main()
