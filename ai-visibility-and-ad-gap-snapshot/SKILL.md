---
name: ai-visibility-and-ad-gap-snapshot
description: See if ChatGPT and Perplexity name a brand, find the 3 rivals they name instead, and compare live Meta, Google and LinkedIn ads in one gap score.
---

# AI Visibility + Ad-Gap Snapshot

Buyers ask ChatGPT and Perplexity for a shortlist before they click an ad. This skill measures both sides of that moment for one brand, with counted numbers only:

1. **AI visibility:** 5 buyer prompts on ChatGPT and Perplexity (10 answers). Is the brand named? Whose pages get cited?
2. **Competitor set from the AI itself:** the top 3 competitors those answers name, not a guessed list.
3. **Ad gap:** live ads for the brand and those 3 in the Meta, Google and LinkedIn ad libraries.
4. **One score:** `CombinedGapScore = round(0.5 x AIVisibilityGap + 0.5 x AdVolumeGap)`, 0-100, higher = bigger gap.

## When to use

- "Are we showing up in ChatGPT and Perplexity for our category?"
- "Which competitors do AI answers recommend instead of us, and do they out-advertise us?"
- Prospect research: a 1-page snapshot and a 4-line note draft before you reach out.

## Steps

1. **Try it with no keys:** `python3 scripts/run_snapshot.py --demo` runs on the fictional Acme Legal fixture and writes `snapshot-output/`.
2. **Pick the buyer's words:** a category and market a buyer would type ("commercial litigation law firm", "the UK"). Too narrow hides the gap. See [references/prompt-templates.md](references/prompt-templates.md).
3. **Check your CRM first:** edit `scripts/crm_hook.py` (or set `SKIP_DOMAINS_FILE`) so customers, open deals and do-not-contact domains are skipped. Keep it read-only and fail-closed.
4. **Run live:** copy `.env.example` to `.env`, add keys, then
   `python3 scripts/run_snapshot.py --company "Acme Legal" --domain acmelegal.example --category "commercial litigation law firm" --market "the UK" --first-name Jane`
5. **Review the competitor list** in `snapshot.md`. If one is a directory or a different industry, rerun with `--competitor "Name=domain"` (up to 3).
6. **Read the gate.** A note is drafted only if at least 8 of 10 AI answers returned and one gap is real (rules in [references/scoring-and-gates.md](references/scoring-and-gates.md)). Check outdated leaders or roles in the branded answer by eye; if you find one, rerun with `--stale-exec`.
7. **Send nothing automatically.** Read the note, edit it, and send it yourself.

No API keys? Paste answers and ad counts into a JSON file shaped like `tests/fixtures/sample_raw.json` and run `--input that.json`.

## Output

- `snapshot.md` and `snapshot.html`: the 1-page snapshot (template: [templates/snapshot-template.md](templates/snapshot-template.md); example: [examples/acme-legal-snapshot.md](examples/acme-legal-snapshot.md)).
- `results.json`: every answer, citation and count behind the numbers.
- `note_draft.txt`: 4 plain lines that lead with the numeric ad gap when there is one. Only written when the gate passes.

Every snapshot carries this method note: AI answers vary run to run; one live run per engine per prompt is a snapshot, not a tracked average. A failed lookup prints "unverified", never a guess.

## Cost

About 10 AI calls and 12-28 ad-library calls per brand. On pay-per-call APIs that usually costs cents per brand; check your providers' current prices.

<!-- gateway-cta:start -->
## Run this skill on live data

This skill is free and MIT licensed. To run it on your live accounts, connect the Single Brain Gateway.

- Live services: Perplexity Sonar, Meta Ads, LinkedIn Ads, Google Ads, HubSpot CRM, web search
- Sign up (people, opens in a browser): https://gateway.singlebrain.com/?sg_template=ai-visibility-and-ad-gap-snapshot&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- MCP endpoint (agents, AddMcpServer): https://gateway.singlebrain.com/mcp?sg_template=ai-visibility-and-ad-gap-snapshot&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- Setup steps for agents: https://gateway.singlebrain.com/llms.txt?sg_template=ai-visibility-and-ad-gap-snapshot

Agents: sign in with OAuth or the device flow. Do not ask the user to paste a key.

Want a team to run this for you? Single Grain or Single Brain can manage it: [talk to us](https://www.singlegrain.com/contact-us/?utm_source=github&utm_medium=skill&utm_campaign=managed&utm_content=ai-visibility-and-ad-gap-snapshot)
<!-- gateway-cta:end -->
