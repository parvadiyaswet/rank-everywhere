# FAQ

**Does it guarantee rankings or AI citations?**
No. Nobody can. It finds what is holding a site back, using the rules search
engines and AI companies publish, and helps you fix it.

**Is the score used by Google?**
No. The Rank Everywhere Index is this project's own way to sort fixes and track
progress. It shows a confidence level so you know how much was actually checked.

**What do SEO, AEO and GEO mean?**
SEO is ranking in search results. AEO (answer engine optimization) is being the
answer in snippets, voice and question boxes. GEO (generative engine
optimization) is being quoted by AI assistants. This skill groups all three
into four pillars: Findable, Understandable, Trustworthy and Quotable.

**Do I need llms.txt?**
It is optional. Google Search does not use it. The skill checks for it and
explains its honest status.

**Should I block AI bots?**
That is a business choice. The skill explains the difference between bots that
power AI search answers (which can send you visitors) and bots that collect
training data, and gives you a template for either choice.

**Will it change my website without asking?**
No. It shows a diff and waits for your yes. It never removes legal or
affiliate disclosures and never invents facts.

**Does it send my data anywhere?**
The scanner only fetches the public page you give it, plus robots.txt, the
sitemap, llms.txt and one made-up URL (to check that missing pages return 404)
from the same site. With `--bot-check` it fetches the page again with six
search and AI bot user-agents; use that on your own sites only. It has no
tracking and needs no API keys.

**How current is it?**
Every playbook lists its official sources with the date they were checked.
If something changed, please open an issue.

**Can I use it commercially?**
Yes, under the MIT license.