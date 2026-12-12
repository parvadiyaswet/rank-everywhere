# Contributing

Thank you for helping keep rank-everywhere accurate and useful.

## Good first contributions

- **A rule changed?** Update the play, link the official source, and update the
  "checked" date in that playbook's Sources section.
- **A new play.** Use the house format exactly: Test (macOS/Linux and Windows),
  Pass if, Impact, Fix, Confirm, Source.
- **Platform recipes.** Add exact fix steps for Shopify, Wix, Webflow, Squarespace,
  Ghost and others.
- **Translations** of the docs.
- **Scanner improvements** with a unit test in `tests/`.

## Rules for content

1. Official sources first (search engine and AI company documentation,
   standards bodies, regulators). Blogs may support but not replace them.
2. Label rules of thumb as `(rule of thumb)`.
3. Use `{{PLACEHOLDERS}}` and `example.com`; never invent businesses, people,
   reviews or numbers.
4. Plain, friendly English. Explain jargon the first time.
5. Write it yourself. Do not paste text from other projects.

## Pull requests

- One topic per pull request.
- Run `python -m unittest discover -s tests -t .` if you touched the scanner.
- Say which official page you checked and when.