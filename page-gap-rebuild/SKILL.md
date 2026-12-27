---
name: page-gap-rebuild
description: "Competitive content upgrade method: pull top results and AI answers, build coverage matrix, identify gaps, rebuild draft, score old vs new."
---

# Page Gap Rebuild ("Skyscraper at Scale")

Default method for content page upgrades and consolidations: systematic gap analysis followed by evidence-based rebuilds that beat the original on blind scoring.

One page at a time, or batches of up to 10. Output per page: coverage matrix, gap list, rebuild brief, rebuilt draft, before/after score, preview screenshot.

```text
Target query -> top 5 organic + 3 AI answers -> fetch text -> coverage matrix
-> gap list (nobody / thin / stale) -> rebuild brief (inputs per gap)
-> rebuild draft (keep what already earns) -> quality checks + regression guard
-> score old vs new (same judge, blind) -> save draft -> screenshot
```

**Results:** In internal tests on 22 pages, blind judge scores rose from about 50 to about 86.

## Overview

This skill builds coverage matrices that reveal what competitors and AI answers cover that your page doesn't, then rebuilds the page to close those gaps with first-party evidence. Every rebuild is scored against the original by the same judge using the same rubric, ensuring objective improvement.

## Step 0. Targets

Define targets as: `{page_id: {query, url, draft_id}}`.

- **Query** = the page's top organic query by impressions over the last 90 days from Search Console. Skip brand queries. If the top query is a variant, use the head term the page should own.
- Every target needs an existing draft in your CMS. Never write to the live page ID.
- Back up every draft first: save the full content and title before any edits.

## Step 1. SERP + AI Answer Pull

Pull competitive intelligence for each target query:

| Pull | Method | Notes |
|---|---|---|
| Organic top 5 | SERP API (organic results) | Real URLs from actual search results |
| AI Overview + PAA | SERP API (advanced) | Save AI Overview text, refs, and People Also Ask |
| ChatGPT answer | LLM search API | Ask the query as a natural question |
| Perplexity answer | LLM search API | Save cited URLs |
| Page text | Web extraction API | Extract clean markdown from each URL |

**Cost:** Approximately $0.06 per page for all pulls combined.

**Rules:**
- Log spend from every API call. Stop and report if a page exceeds $0.25.
- Keep AI answer text with its pull date. Stale AI answers become gap material (Step 3).
- If a competitor fetch fails, take the next organic result; note the swap.

## Step 2. Coverage Matrix

Build a matrix with 8-10 rows representing what searchers need:

**Rows** = Subtopics, evidence types, and freshness signals discovered from:
- Competitor page outlines
- People Also Ask questions
- AI answer content
- Common evidence types (first-party tests, current pricing, templates, named examples with results, dated checks, disclosures)

Write the rows BEFORE looking at your draft to avoid confirmation bias.

**Columns** = C1-C5 (competitors), ChatGPT, Perplexity, Google AIO, OLD draft, NEW draft

For each cell, mark 1 (covered) or 0 (not covered) using pattern matching.

**Regex discipline:**
- Use one pattern per row across all columns
- If a row misses your draft, only fix the pattern if it also fails on the same content phrased differently elsewhere
- Never tune patterns to match your own headings
- Hand-check every "nobody covers it" cell against competitor text

The matrix reveals three gap types:

1. **Gaps nobody covers** (0 of 8 sources) - Best opportunities
2. **Gaps thin coverage** (1-2 sources) - Win with precision
3. **Gaps closed by rebuild** - Track your improvement

## Step 3. Gap List

Three kinds of gaps, in priority order:

### 1. Nobody Covers (0 of 8 sources)
Best gaps. Usually:
- First-party data you can generate
- Tests you can run
- Calculations or derived math
- Templates or tools you can build

### 2. Thin Coverage (1-2 sources)
Win by being more precise:
- Add dates ("Checked [date]")
- Add sources
- Make it complete

### 3. Stale Coverage (covered but wrong)
Corrections backed by primary sources:
- Price changes (check vendor pages on run date)
- Retired plans or products
- Renamed offerings
- Ownership changes

When an AI answer quotes outdated information, correct it with current vendor data and cite both the AI quote date and your verification date.

## Step 4. Rebuild Brief

Write one brief per page BEFORE rebuilding:

```text
Page ID / Query / Old Score
Keep: blocks that already earn (first-party data, tables, internal links, images)
Gaps to close (top 3 first): gap -> input -> source -> page placement
Corrections: claim -> primary source says -> date checked
Title: include current year if dated; match the query
Cut: unsourced numbers, superlatives, vendor puffery, dead tools
Disclosure: needed if you sell into the topic
```

### Unique Input Types

| Input | Source | Rule |
|---|---|---|
| First-party data | Analytics, tool runs | Real data; state window and date |
| Test you ran | Free tool or public API, small n | Show inputs, counts, date; respect API limits |
| Verified pricing | Vendor pricing pages | "Checked [date]"; "No public price found" is valid |
| Directory data | Review sites, category pages | Note sponsored listings; date the page |
| Normalized examples | Case studies + primary sources | Columns: account, play, result, result type, window, publisher |
| Derived math | Arithmetic on sourced figures | Label as calculated; show the work |
| Template or tool | Built for the page | Real formulas; filled example from actual data |

## Step 5. Rebuild

**Core principles:**
- Rebuild around the gaps; lead with key takeaways (numbered citations)
- Run regression guard: compare old vs new for word count, tables, internal links, images, first-party blocks
- Never drop first-party blocks or sourced tables from the old draft
- If internal links fall, add a "Related guides" section with the old draft's internal links (dedupe; strip years from anchors)
- Every number needs a source line or is labeled as a calculation. No invented numbers.
- Run quality checks on the final draft (no style issues, proper formatting)

## Step 6. Score (Same Judge for Old and New)

**Rubric** (unchanged from standard content scoring):
- Net-new information: 30 points
- Unique input depth: 25 points
- Evidence precision: 20 points
- AI-answer gap closure: 15 points
- Extraction/freshness hygiene: 10 points

**Pass criteria:** 75+ total, 15+ net-new, zero UNVERIFIABLE vetoes

**Judge order:**
1. Primary: Use an LLM judge at medium reasoning effort, scoring old and new in the same job
2. Fallback: If your primary judge is unavailable, score both drafts yourself against the rubric in the same pass and note "native fallback judge" in the report

**Critical:** Score the OLD draft and NEW draft with the SAME judge. Report any prior scores for reference only; never subtract scores from two different judges.

Output format: `{page_id: {old_score, new_score, per_criterion, pass, vetoes, top_gaps_closed, coverage_improvement}}`

## Step 7. Write the Draft

**CMS integration rules:**
- Confirm target is in draft status before writing
- Write to draft ID only, never to live ID
- Set status to "draft" explicitly in the write operation
- Confirm response shows "draft" status after write
- Never publish. Live changes need explicit human approval.

**Content to include in the draft:**
- Full HTML or markdown body
- Optimized title
- Keep all draft-only markers if your CMS uses them

## Step 8. Preview

**Screenshot generation:**
1. Wrap draft in your site's post template
2. Take mobile screenshot (390px width, 2600px height, 2x scale)
3. Use headless browser for consistency

**Contact sheet:**
- Build comparison view: old score -> new score, PASS or <75, coverage stats
- Include matrix visualization showing coverage improvements
- Format for mobile review

## Reporting

**One line per page:**
```
<page_id> draft <draft_id>: <old_score> -> <new_score> PASS|<75 | gaps: a; b; c
```

**Summary section:**
- Contact sheet path
- Matrix visualization paths
- Judge used
- Total API spend
- Flags (length cuts >30%, slug/title mismatches, missing credentials)

## Do Not

- Do not invent numbers, quotes, or examples to close a gap
- Do not count vendor-reported results as independently verified; label them
- Do not drop working first-party blocks from the old draft
- Do not tune matrix regexes to match your own wording
- Do not publish, change a live page, or send anything without explicit approval

## Implementation Notes

This skill requires:
- Access to SERP APIs for organic and AI answer data
- Web extraction/scraping capability
- LLM access for judging (or implement native scoring)
- CMS write access with draft mode
- Screenshot capability for previews

All tool and API choices are yours to implement. The method is tool-agnostic.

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
