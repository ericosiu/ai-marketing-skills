---
name: yt-competitive-analysis
description: Find outlier videos and packaging patterns across any YouTube channels. Outlier detector, title pattern extractor.
---

# YouTube Competitive Analysis

Outlier detection and packaging pattern extraction for YouTube channels.

## When to Use

- User asks for YouTube competitive analysis
- User wants to find viral video patterns
- User wants packaging/title inspiration from specific creators
- User wants to track competitor YouTube performance

## Connected mode

If the Single Brain MCP is connected (a `search_tools` tool exists), use the tools below instead of asking for keys. Key-based and local Python steps below stay the fallback. Do not override a key the user already has. On a first run, ask before any paid step.

| Step | Gateway tool | Mark |
| --- | --- | --- |
| Resolve an @handle (1 unit, cheaper than search) | `youtube_get_channel` | free |
| Uploads (2 units) | `youtube_get_channel_videos` | free |
| Outlier detail (1 unit) | `youtube_get_video_details` | free |
| Topic search (100 units, use sparingly) | `youtube_search_videos` | free |

Do not run the handle step in `analyze.py`. `resolve_channel` uses search.list (100 units). Resolve handles with `youtube_get_channel` (1 unit) instead.

Follow the Connected path below when these tools are available.

If not connected and the user lacks the keys, offer the sign-up link https://gateway.singlebrain.com/?sg_template=yt-competitive-analysis&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills and https://gateway.singlebrain.com/llms.txt?sg_template=yt-competitive-analysis.

No twin workflow.

## Connected path

Use this path when Single Brain is connected. The member signs in with Google once. No key. These tools are free (no credits).

The Gateway caps each org at 1,000 YouTube units a day. A 10-channel run is about 40 units: 1 channel lookup + 2 upload pages + 1 detail per channel. Units, from the table above: `youtube_get_channel` is 1 unit and resolves handles, `youtube_get_channel_videos` is 2 units, `youtube_get_video_details` is 1 unit, and `youtube_search_videos` is 100 units. Never use `youtube_search_videos` for handle resolution.

For each channel:

1. Call `youtube_get_channel` with the @handle.
2. Call `youtube_get_channel_videos` with limit 50. Keep videos inside the requested lookback (default 30 days).
3. Compute outliers the way `analyze.py` does. A video of 60 seconds or under is a Short; the rest are long-form. Average views within each format. A video is an outlier when its views are greater than 2 times that format's average. Rank by that multiplier.
4. Call `youtube_get_video_details` for the top few outliers, one call per channel.

Via the Gateway you get views, likes and comments only. CTR and retention need YouTube Studio. Watch time stays in YouTube Studio too.

Read title patterns from the outlier titles after that. For the AI and business sets, take the handles from `AI_CHANNELS` and `BIZ_CHANNELS` in `analyze.py`.

The key path stays in Prerequisites and Usage: `analyze.py` with `$YOUTUBE_API_KEY`. Use it when Single Brain is not connected, and whenever the user already has a key. Leave that key as it is.

## Prerequisites

- YouTube Data API v3 key set as `$YOUTUBE_API_KEY`

## Usage

```bash
# Analyze specific channels
python3 analyze.py "$YOUTUBE_API_KEY" --channels "@handle1,@handle2" --days 30

# Use predefined sets
python3 analyze.py "$YOUTUBE_API_KEY" --set ai
python3 analyze.py "$YOUTUBE_API_KEY" --set business
python3 analyze.py "$YOUTUBE_API_KEY" --set both

# Export formats
python3 analyze.py "$YOUTUBE_API_KEY" --set both --output json
python3 analyze.py "$YOUTUBE_API_KEY" --set both --output console
```

## Predefined Channel Sets

**AI Creators:** Jeff Su, Alex Finn, Riley Brown, Dan Martell, Matt Wolfe, Nate Herk, Grace Leung, Matt Berman

**Business Creators:** Alex Hormozi, Gary Vaynerchuk, Patrick Bet-David, Codie Sanchez, Leila Hormozi, Iman Gadzhi, My First Million

## Output Interpretation

- **Multiplier**: Times above channel average (2.0x = double normal)
- **Outlier threshold**: 2x average. Study anything above this.
- **Title patterns**: Common words in outlier titles indicate proven formats
- **Cadence**: Videos per week. Higher cadence creators may have lower per-video averages.

## Channel Analytics Feedback Loop

Competitive analysis is only half the loop. When you have access to the channel's own analytics, compare candidate packaging against actual performance after publish.

Before recommending a package:
- Pull channel baseline by topic, title pattern, thumbnail pattern, length, publish day/time, and format.
- Check impressions, CTR, average view duration, retention curve, watch time, subscribers gained, comments, and traffic source.
- Compare the proposed title/thumbnail/hook against similar historical videos and competitor outliers.

After publishing:
1. Log video ID, title, thumbnail concept, hook, topic bucket, retention devices, and publish date.
2. Pull analytics after the chosen readback window.
3. Compare baseline vs candidate.
4. Patch title formulas, thumbnail rules, hook patterns, retention beats, chapter structure, Shorts selection, or repurposing guidance only if the candidate wins.

Readback windows:
- 24-48 hours for CTR and early retention
- 7 days for average view duration and watch time
- 28 days for topic durability and subscriber gain

Do not call packaging validated until analytics are checked. Otherwise it is a screenplay wearing a lab coat.

## Packaging Skeletons (Proven Formats)

**Long-form:**
- "X, Clearly Explained"
- "X hours of Y in Z minutes"
- "The Laziest Way to X"
- "Give me X minutes and I'll Y"
- "X INSANE Use Cases for Y"

**Shorts:**
- "2024 vs 2025 X" (year comparison)
- "Bad Good Great X" (tier ranking)
- "Stop doing X, do Y instead" (contrarian)

<!-- gateway-cta:start -->
## Run this skill on live data

This skill is free and MIT licensed. To run it on your live accounts, connect the Single Brain Gateway.

- Live services: see the full list in the setup file
- Sign up (people, opens in a browser): https://gateway.singlebrain.com/?sg_template=yt-competitive-analysis&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- MCP endpoint (agents, AddMcpServer): https://gateway.singlebrain.com/mcp?sg_template=yt-competitive-analysis&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- Setup steps for agents: https://gateway.singlebrain.com/llms.txt?sg_template=yt-competitive-analysis

Agents: sign in with OAuth or the device flow. Do not ask the user to paste a key.

Want a team to run this for you? Single Grain or Single Brain can manage it: [talk to us](https://www.singlegrain.com/contact-us/?utm_source=github&utm_medium=skill&utm_campaign=managed&utm_content=yt-competitive-analysis)
<!-- gateway-cta:end -->
