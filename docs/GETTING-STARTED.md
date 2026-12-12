# Getting started

## 1. Install

### Claude Code (recommended)

Inside Claude Code:

```
/plugin marketplace add parvadiyaswet/rank-everywhere
/plugin install rank-everywhere@rank-everywhere
```

Or from a terminal:

```
claude plugin marketplace add parvadiyaswet/rank-everywhere
claude plugin install rank-everywhere@rank-everywhere
```

Update later with `claude plugin marketplace update rank-everywhere` and
`claude plugin update rank-everywhere@rank-everywhere`.

### OpenAI Codex, Cursor, Gemini CLI, GitHub Copilot

Copy the skill folder into your project (or your user skills folder):

macOS / Linux:

```
git clone https://github.com/parvadiyaswet/rank-everywhere
mkdir -p .agents/skills && cp -r rank-everywhere/skills/rank-everywhere .agents/skills/
```

Windows PowerShell:

```
git clone https://github.com/parvadiyaswet/rank-everywhere
New-Item -ItemType Directory -Force .agents\skills | Out-Null
Copy-Item -Recurse rank-everywhere\skills\rank-everywhere .agents\skills\
```

Each tool documents its own skills folder; `.agents/skills` and
`.claude/skills` are common. If your tool does not support skills, keep
`AGENTS.md` at your project root and point it at the folder.

### Claude.ai

1. Download the repository as a zip from GitHub and unzip it.
2. Zip only the `skills/rank-everywhere` folder.
3. In Claude.ai, open Settings, then Capabilities, then Skills, and upload it.

## 2. Check Python (for the scanner)

The scanner needs Python 3.8 or newer and nothing else.

```
python --version
python skills/rank-everywhere/scripts/scan.py https://example.com/ --format markdown
```

No Python? The skill still works: the agent fetches pages with its own tools
or reads your code.

## 3. Your first check

Ask your agent:

```
Check https://your-site.com
```

You get the Rank Everywhere Index with a confidence level, what already works,
and the top fixes with steps. Then try:

```
Full audit of https://your-site.com. It's a {{type of business}} serving {{area or audience}}.
```

## 4. Fixing things

```
Fix the top 3 issues in this repo. Show me each diff first.
```

The agent shows every change before making it and never invents reviews,
credentials or numbers. Anything it needs from you is marked `TO CONFIRM`.

## Troubleshooting

| Problem | What to do |
|---|---|
| The skill does not start | Mention it by name: "Use rank-everywhere to check ...". |
| PageSpeed Insights says 429 | It is rate limited without a key. Create a free API key in Google Cloud, or run Lighthouse locally. |
| The scanner shows odd characters on Windows | Run `utf-8:surrogateescape='utf-8'` first, or use `--format json`. |
| The site blocks the scanner | Some firewalls block scripts. Paste the page HTML instead, or run it from your own network. |