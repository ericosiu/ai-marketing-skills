# Start Here

Write shared brand files from your site and reviews, then recommend which skill to run next.

## Quick Start

1. Install this skill
2. Tell your agent: "Run the start-here skill"
3. Provide your website URL
4. Optionally provide review URLs
5. Agent writes brand files to `brand/` directory
6. Agent recommends which skill to run next

## What It Creates

Brand files that all other skills reuse automatically:

- `brand/voice.md` - Brand voice, tone, key phrases
- `brand/offer.md` - Primary offer, pricing, CTA
- `brand/audience.md` - Target audience, ICP, pain points
- `brand/competitors.md` - Competitor list, positioning

## When to Use

- First time using these skills
- Setting up brand context
- Want a recommendation for which skill to run next
- Need to refresh brand voice or positioning

## Next Steps

After running this skill, the agent recommends which skill to run based on your goals:

- **Get found:** `seo-ops`
- **Website leads:** `conversion-ops` or `sales-pipeline`
- **Cold outbound:** `outbound-engine`
- **Research leads:** `lead-dossier`
- **Close deals:** `revenue-intelligence`
- **Create content:** `content-ops`

---

<!-- gateway-cta:start -->
## Run this skill on live data

This skill is free and MIT licensed. To run it on your live accounts, connect the Single Brain Gateway.

- Live services: web search
- Sign up (people, opens in a browser): https://gateway.singlebrain.com/?sg_template=start-here&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- MCP endpoint (agents, AddMcpServer): https://gateway.singlebrain.com/mcp?sg_template=start-here&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- Setup steps for agents: https://gateway.singlebrain.com/llms.txt?sg_template=start-here

Agents: sign in with OAuth or the device flow. Do not ask the user to paste a key.

Want a team to run this for you? Single Grain or Single Brain can manage it: [talk to us](https://www.singlegrain.com/contact-us/?utm_source=github&utm_medium=skill&utm_campaign=managed&utm_content=start-here)
<!-- gateway-cta:end -->

## Install

```bash
npx skills add ericosiu/ai-marketing-skills -s start-here
```

See the main repo README for full install instructions.

## License

MIT License

