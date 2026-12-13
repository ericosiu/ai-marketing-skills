# AI Visibility + Ad-Gap Snapshot Skill That Shows Who Wins the AI Shortlist and the Ad Auction

Find out in one run whether ChatGPT and Perplexity recommend your brand or your competitors, and whether those same competitors out-advertise you on Meta, Google and LinkedIn.

## Quick start

```bash
cp -R ai-marketing-skills/ai-visibility-and-ad-gap-snapshot .claude/skills/ai-visibility-and-ad-gap-snapshot
cd .claude/skills/ai-visibility-and-ad-gap-snapshot
python3 scripts/run_snapshot.py --demo        # no keys, fictional Acme Legal data
cp .env.example .env                          # add your keys for live runs
python3 scripts/run_snapshot.py --company "Acme Legal" --domain acmelegal.example \
  --category "commercial litigation law firm" --market "the UK"
```

## How it works

| Step | What happens | Source |
|---|---|---|
| 1. CRM check | Skip customers, open deals, do-not-contact (`scripts/crm_hook.py`) | your CRM |
| 2. AI visibility | 5 buyer prompts x ChatGPT + Perplexity = 10 answers | OpenAI and Perplexity APIs |
| 3. Competitor set | Top 3 competitors the answers name and cite | the answers themselves |
| 4. Ad gap | Live ads for the brand + 3 competitors | Meta, Google, LinkedIn ad libraries |
| 5. Score + gate | Combined gap score, draft-or-skip gate | `scripts/snapshot_core.py` |
| 6. Output | 1-page snapshot, raw JSON, 4-line note draft | local files |

## Example output (fictional)

| Brand | Live ads | Named in AI answers |
|---|---|---|
| Acme Legal | 5 | 2 of 9 |
| Northwind Law | 50 | 9 of 9 |
| Contoso Partners | 5 | 8 of 9 |
| Fabrikam Counsel | 0 | 8 of 9 |

Combined gap score **89/100**. Own pages were 1 of 34 cited sources. Full example: [examples/acme-legal-snapshot.md](examples/acme-legal-snapshot.md).

## Scoring

```
AIVisibilityGap = min(100, Missing/Ok x 60 + max(0, (0.20 - OwnCitationShare)/0.20) x 25 + 15 if stale-exec or competitor-took-slot)
AdVolumeGap     = min(100, (1 - BrandShareOfLiveAds) x 70 + min(30, TopCompetitorMultiple x 15))
Combined        = round(0.5 x AIVisibilityGap + 0.5 x AdVolumeGap)   # AI gap alone if nobody runs ads
```

Matching rules keep counts honest: Meta ads count only when the page name or ad link matches the brand's domain; Google counts unique creatives shown in the last 7 days; LinkedIn counts only ads whose advertiser equals the brand.

## Tests

```bash
python3 -m unittest discover -s tests -v   # offline, no keys
```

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
