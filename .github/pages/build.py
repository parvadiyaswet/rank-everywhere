"""Build a one-page website from README.md for GitHub Pages, with proper SEO tags.

Reads .github/pages/site.json for title, description and URLs. Output: _site/.
"""
import html
import datetime
import json
import pathlib
import re
import shutil

import markdown

root = pathlib.Path(__file__).resolve().parents[2]
cfg = json.loads((root / ".github/pages/site.json").read_text(encoding="utf-8"))
out = root / "_site"
out.mkdir(exist_ok=True)

md = (root / "README.md").read_text(encoding="utf-8")
body = markdown.markdown(md, extensions=["tables", "fenced_code", "toc"])

repo = cfg["repo_url"].rstrip("/")


def fix_link(m):
    attr, url = m.group(1), m.group(2)
    if re.match(r"^(https?:|mailto:|#)", url):
        return m.group(0)
    kind = "tree" if url.endswith("/") else "blob"
    return '%s="%s/%s/main/%s"' % (attr, repo, kind, url.lstrip("./"))


body = re.sub(r'(href|src)="([^"]+)"', fix_link, body)

image = cfg["site_url"].rstrip("/") + "/social-preview.png"
ld = {
    "@context": "https://schema.org",
    "@type": "SoftwareSourceCode",
    "name": cfg["name"],
    "description": cfg["description"],
    "codeRepository": repo,
    "programmingLanguage": cfg.get("language", "Markdown"),
    "license": "https://opensource.org/licenses/MIT",
    "author": {"@type": "Person", "name": cfg["author"], "url": cfg["author_url"]},
    "keywords": ", ".join(cfg["keywords"]),
    "dateModified": datetime.date.today().isoformat(),
}
ld_json = json.dumps(ld).replace("<", "\\u003c")
e = html.escape
page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(cfg["title"])}</title>
<meta name="description" content="{e(cfg["description"])}">
<meta name="keywords" content="{e(", ".join(cfg["keywords"]))}">
<link rel="canonical" href="{e(cfg["site_url"])}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(cfg["title"])}">
<meta property="og:description" content="{e(cfg["description"])}">
<meta property="og:url" content="{e(cfg["site_url"])}">
<meta property="og:image" content="{e(image)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(cfg["title"])}">
<meta name="twitter:description" content="{e(cfg["description"])}">
<meta name="twitter:image" content="{e(image)}">
<script type="application/ld+json">{ld_json}</script>
<style>
body{{max-width:860px;margin:0 auto;padding:24px 20px 64px;font:16px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#1f2328;background:#fff}}
a{{color:#0969da}} h1,h2,h3{{line-height:1.25}} h2{{border-bottom:1px solid #d0d7de;padding-bottom:.3em;margin-top:2em}}
pre{{background:#f6f8fa;padding:14px;border-radius:6px;overflow:auto}} code{{font:14px ui-monospace,SFMono-Regular,Consolas,monospace;background:#f6f8fa;padding:.1em .3em;border-radius:4px}} pre code{{padding:0}}
table{{border-collapse:collapse;display:block;overflow:auto}} th,td{{border:1px solid #d0d7de;padding:6px 12px}} img{{max-width:100%}}
.cta{{display:inline-block;margin:8px 8px 8px 0;padding:10px 16px;border-radius:6px;background:#1f883d;color:#fff;text-decoration:none;font-weight:600}}
.cta.alt{{background:#f6f8fa;color:#1f2328;border:1px solid #d0d7de}}
@media (prefers-color-scheme:dark){{body{{background:#0d1117;color:#e6edf3}} pre,code,.cta.alt{{background:#161b22;color:#e6edf3}} th,td,h2{{border-color:#30363d}} a{{color:#4493f8}}}}
</style>
</head>
<body>
<p><a class="cta" href="{e(repo)}">View on GitHub</a><a class="cta alt" href="{e(repo)}/releases/latest">Latest release</a></p>
{body}
<hr><p><a href="{e(repo)}">{e(cfg["name"])} on GitHub</a> &middot; MIT License &middot; by <a href="{e(cfg["author_url"])}">{e(cfg["author"])}</a></p>
</body>
</html>
"""
(out / "index.html").write_text(page, encoding="utf-8")
img = root / ".github/social-preview.png"
if img.exists():
    shutil.copy(img, out / "social-preview.png")
(out / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % cfg["site_url"].rstrip("/"), encoding="utf-8")
(out / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    "<url><loc>%s</loc></url></urlset>\n" % e(cfg["site_url"]), encoding="utf-8")
print("built", out / "index.html")
