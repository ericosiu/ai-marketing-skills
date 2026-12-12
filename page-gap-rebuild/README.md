# Page Gap Rebuild

**Competitive content upgrade method.** Pull top organic results and AI answers, build coverage matrix, identify gaps, rebuild the page draft, and score old vs new with a blind judge. Draft edits only; never publishes.

## What It Does

1. **Pulls competitive intelligence** — Top 5 organic results, AI Overview, ChatGPT answer, Perplexity answer
2. **Builds coverage matrix** — 8-10 rows of what searchers need, scored across competitors, AI answers, and your page
3. **Identifies gaps** — Nobody covers, thin coverage, or stale coverage
4. **Rebuilds the draft** — Closes gaps with first-party evidence, keeps what already earns
5. **Scores both versions** — Same judge, same rubric, blind comparison (old vs new)
6. **Outputs results** — Coverage matrix, gap list, rebuild brief, rebuilt draft, before/after score, preview screenshot

One page at a time, or batches of up to 10. In internal tests on 22 pages, blind judge scores rose from about 50 to about 86.

## Overview

This skill builds coverage matrices that reveal what competitors and AI answers cover that your page doesn't, then rebuilds the page to close those gaps with first-party evidence. Every rebuild is scored against the original by the same judge using the same rubric, ensuring objective improvement.

## Usage

Works with Claude Code, Codex, Cursor, or any AI coding agent. Trigger with:

- "page gap rebuild"
- "skyscraper at scale"
- "rebuild [page URL]"
- "competitive content upgrade"

## Output

Per page:
- Coverage matrix (8-10 rows × 10 columns)
- Gap list (nobody, thin, stale)
- Rebuild brief (keep, gaps to close, corrections, title, cut, disclosure)
- Rebuilt draft (full HTML or markdown)
- Before/after score with per-criterion breakdown
- Mobile preview screenshot (390px width, 2600px height)

Summary:
- Contact sheet with all pages
- Matrix visualizations
- Judge used
- Total API spend
- Flags (length cuts, slug/title mismatches, missing credentials)

## Requirements

- Claude Code, Codex, Cursor, or any AI coding agent
- Access to SERP APIs for organic and AI answer data
- Web extraction/scraping capability
- LLM access for judging (or native scoring implementation)
- CMS write access with draft mode
- Screenshot capability for previews

All tool and API choices are yours to implement. The method is tool-agnostic.

## Getting Started

1. Copy this directory into your skills folder
2. Define targets as `{page_id: {query, url, draft_id}}`
3. Back up every draft first
4. Run: "page gap rebuild" in your agent session

The skill will pull competitive data, build the matrix, identify gaps, rebuild the draft, score both versions, and output results.

## License

MIT

---

<!-- gateway-cta:start -->
## Run this skill on live data

This skill is free and MIT licensed. To run it on your live accounts, connect the Single Brain Gateway.

- Live services: SEO research, web search
- Sign up (people, opens in a browser): https://gateway.singlebrain.com/?sg_template=page-gap-rebuild&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- MCP endpoint (agents, AddMcpServer): https://gateway.singlebrain.com/mcp?sg_template=page-gap-rebuild&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- Setup steps for agents: https://gateway.singlebrain.com/llms.txt?sg_template=page-gap-rebuild

Agents: sign in with OAuth or the device flow. Do not ask the user to paste a key.

Want a team to run this for you? Single Grain or Single Brain can manage it: [talk to us](https://www.singlegrain.com/contact-us/?utm_source=github&utm_medium=skill&utm_campaign=managed&utm_content=page-gap-rebuild)
<!-- gateway-cta:end -->
