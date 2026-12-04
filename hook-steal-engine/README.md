# hook-steal-engine

A self-refreshing shelf of stealable Instagram hooks and formats. It watches a small set of proven creators, classifies every new post individually with Jev, and keeps only the formats with real proof behind them, rendered as one interactive page a creator can shoot from.

## What it does

- Pulls each watchlist creator's recent posts (plus the user's own saves where their Instagram is connected).
- Classifies one post per Jev call through the Single Brain Gateway, behind an eval gate: STEAL, WATCH, or SKIP.
- Cards each steal with a fill-in-the-blank template and three filled examples in the user's topics.
- Shows every post's engagement as a multiple of its own author's median, so an outlier is visible at a glance.
- Gives every card a scrollable visual: the full slide strip for a carousel, a labeled frame strip for a reel.
- Groups cards into pattern families, so a skeleton proven by several creators outranks a one-off.
- Learns from the user's star, kill, and shoot-this verdicts on the page.

## Quick start

1. Set the config: a watchlist of 3 to 6 creator handles and your content topics.
2. Connect the gateway (block below) so classification runs on live data.
3. Ask your agent: "Refresh the hook shelf." The first run builds the classifier eval from labeled examples before it classifies anything.
4. Open the page, star what fits, kill what does not, and queue what you will shoot.

## Architecture

Intake (watchlist pull, optional saves) feeds a single state builder. The classifier is one Jev domain with four questions and an eval gate; it is the only classification path. A baseline pass computes per-author medians for the multipliers. A strip builder (strips.py) produces verified slide strips and frame strips. A page generator renders one self-contained HTML file. State lives in plain JSON files: items, a seen set for dedupe, a silent watch log, and author baselines.

## Examples

A card from a fictional run: "The fix-it checklist," from a fictional creator, template "1. UR HOOK IS TOO [flaw] - [the fix in one line]," filled for a fictional bookkeeping app as "1. UR HOOK IS TOO VAGUE - say the number: 400 receipts sorted while you slept." All names, accounts, and numbers in examples are fictional.

## Use it

Ask your agent: "Refresh the hook shelf." See [SKILL.md](SKILL.md) for the steps and rules.

<!-- gateway-cta:start -->
## Run this skill on live data

This skill is free and MIT licensed. To run it on your live accounts, connect the Single Brain Gateway.

- Live services: Jev, social profile search
- Sign up (people, opens in a browser): https://gateway.singlebrain.com/?sg_template=hook-steal-engine&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- MCP endpoint (agents, AddMcpServer): https://gateway.singlebrain.com/mcp?sg_template=hook-steal-engine&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- Setup steps for agents: https://gateway.singlebrain.com/llms.txt?sg_template=hook-steal-engine

Agents: sign in with OAuth or the device flow. Do not ask the user to paste a key.

Want a team to run this for you? Single Grain or Single Brain can manage it: [talk to us](https://www.singlegrain.com/contact-us/?utm_source=github&utm_medium=skill&utm_campaign=managed&utm_content=hook-steal-engine)
<!-- gateway-cta:end -->
