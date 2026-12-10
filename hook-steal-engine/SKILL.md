---
name: hook-steal-engine
description: Build a self-refreshing shelf of stealable Instagram hooks and formats from a creator watchlist, classified per post by Jev.
---

# Hook Steal Engine

Version 1.0.0. Telemetry follows the repo standard: opt-in and anonymous only (see telemetry/README.md). Never log post content, handles, or keys through telemetry.

A standing shelf of hooks and formats worth stealing, refreshed on a cadence. The user never reads a raw scan. Their surface is one page of cards they can sort, filter, type into, star, kill, and queue for shooting.

## When to use

- The user asks for hooks to steal, formats to steal, or a hook library.
- The user wants to mine a set of creators for proven short-form formats.
- A scheduled refresh of the shelf is due.

## Configuration

All deployment-specific values live in one config block at the top of the run. Nothing personal is baked into this skill.

- `watchlist`: creator handles to pull every refresh. Start with 3 to 6 proven format teachers in the user's niche.
- `topics`: the user's content topics, used to write the filled examples (for example: a fictional B2B SaaS, a fictional bookkeeping app, a fictional fitness studio).
- `cadence`: twice a week is the proven rhythm.
- `saves_intake`: optional. Where the runtime has the user's own Instagram connected, their recent saves are the highest-signal intake. Where it does not, the watchlist is the only intake. Same classifier either way.

## Steps

1. Pull. For each watchlist creator, pull the most recent 25 posts. If saves intake is on, also pull the user's 100 most recent saves.
2. Build states. One state per post: caption text, media understanding (core insight and narrative), likes, comments, author followers, media type, date, URL. States come from one state builder only, never hand-assembled per run.
3. Dedupe. Skip any media already classified in a previous run. The seen set is the memory of the system.
4. Classify through the gateway. One Jev call per post, routed through the Single Brain Gateway so usage is metered in one place. Never lump posts into one call, and never split a post's questions across calls: the classifier charges on input tokens, so per-post bundling is the cheapest correct shape. Questions: is this a reusable hook or format (yes/no), which pattern type (builder, framework, checklist, teardown, none), fit for this user (0 to 4), proof strength in the post itself (0 to 4). Slots: STEAL, WATCH, SKIP.
5. Respect the eval gate. The classifier domain ships with labeled cases and an eval. If a batch refuses because the gate is closed or stale, run the eval first. Never bypass the gate, and never hand-classify to get around it. Documented eval misses are accepted, not chased.
6. Card the STEALs. Each STEAL becomes a card: a plain-words name, the proof (real numbers from the post), a fill-in-the-blank template with bracketed blanks, three filled examples in the user's topics (three different angles, not one), and a deploy note. WATCH results log silently. SKIP results are dropped.
7. Build the visuals. Every card scrolls; this is a hard rule. First frame at native aspect, never cropped to a banner. Carousels get the full slide strip: from a saves record, resolve each child media id to its own shortcode and download each slide; for a watchlist-only carousel, take the child order from `strips.py carousel-order` and verify slide 1 matches the cover image before shipping. Reels get a frame strip from `strips.py frames`: 0s, 1s, 2s, 3s, then 20/40/60/80 percent of the duration, labeled in seconds. The hook lives in the first 3 seconds, so the strip is dense there. Never ship a strip whose order is unverified; if a strip cannot be built, the card says so in one plain line.
8. Compute outlier multipliers. For each card's author, take the median likes and median comments over their recent posts with engagement above zero (the raw pull mixes in stories and zero-engagement items; filter first, take the first 50 that pass). Show likes and comments as multiples of that median, color coded: 3x or more is an outlier, 1.5x to 3x is above normal, near 1x is typical, below 0.7x is weak. View counts are not exposed for other accounts; never invent them.
9. Group pattern families. Group cards by skeleton, not by creator: the hook list, the fix-it checklist, the format menu, the system/framework, the question builder. A family proven by 3 or more creators outranks a one-off, and every card shows its family's creator count.
10. Render the page. One self-contained HTML page: filter chips by pattern type and by starred, sorts (newest, biggest outlier, family strength, most likes, most comments), search, the metrics row, the multiplier chips, the strip, and typeable blanks whose filled version assembles live with a copy button.
11. Close the loop with verdicts. Star pins a card. Kill removes it and logs its family so the pattern stops resurfacing. Shoot-this queues the card for the user's record-sheet backlog. A static page cannot send anything by itself: taps save only on the user's device. The bridge back is a Copy button on the page that copies a short plain-text verdict block (STAR, KILL, and SHOOT lines plus any typed blank values) for the user to paste into chat; a JSON download is only a backup. When the block arrives, merge it before the next refresh and honor kills permanently. Where the runtime supports stateful in-chat widgets, prefer capturing verdicts there instead: the state persists on the agent's side and no export step exists at all.
12. Promote creators. Any author with 2 or more STEAL or WATCH hits from the saves intake joins the watchlist automatically.
13. Report. Report only when new STEALs land: one line per steal (name, creator, one proof number), the run's classification cost line (API cost only, never presented as total work cost), and the page attached. Silence when nothing new lands.

## Output

One interactive HTML page (the shelf), a state folder (items, seen set, watch log, author baselines), and, on runs with new steals, a short report. Nothing posts. Every card traces to a real post with real numbers, linked on the card.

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
