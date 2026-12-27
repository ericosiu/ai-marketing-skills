# Client Expansion Audit

**Find the upsell and cross-sell plays hiding in your client calls, ranked S to D with a dated quote behind every top play.** Mines account call transcripts, CRM records, billing, and delivery signals, and scores each candidate play with Gemini Decision 2.

## What It Does

1. **Picks the portfolio** and tiers accounts by monthly revenue run-rate.
2. **Builds an account profile**: business model, active services, goals and KPIs, budget, health signals.
3. **Extracts demand signals** from calls and notes: verbatim lines where the client states a pain, bottleneck, goal, or wish.
4. **Maps your service catalog** against each account for services not currently sold.
5. **Scores plays S to D with Gemini Decision 2** (`gemini-decision-2`):
   - **S:** explicit client pain or desire on recent calls, high value, can deliver now.
   - **A:** strong fit plus a clear indirect signal.
   - **B:** logical cross-sell, moderate urgency.
   - **C:** low leverage or nice to have.
   - **D:** poor fit or handled in-house.
6. **Rolls up** S and A plays by service to show the most underserved services.

## Why It Is Useful

Expansion revenue usually starts with something a client already said. This skill finds those moments, matches them to services you can deliver, and gives account owners a ranked, evidence-backed list instead of gut feel.

How it has been useful for us: auditing our top accounts surfaced which services clients were asking for or struggling without, and grouped the strongest plays so leadership could see where to focus expansion conversations.

## Setup (about 2 minutes)

You probably already have your call recorder and CRM. You only need to add a Gemini API key.

1. **Data:** export account call transcripts or notes from the recorder you already use (Gong, Granola, Fireflies, Fathom, Zoom, Google Meet, or raw files), plus CRM and billing exports.
2. **Gemini Decision 2:** create a key at https://aistudio.google.com/apikey, then:
   ```bash
   export GEMINI_API_KEY="your-key"
   python3 scripts/decision2.py --check
   ```
3. **Install the skill:**
   ```bash
   npx skills add ericosiu/ai-marketing-skills -s client-expansion-audit
   ```
   Or copy this folder into your agent's skills folder (`.claude/skills/`, `.agents/skills/`, `.cursor/skills/`).

## Usage

Ask your agent:

- "Find expansion opportunities across my top clients"
- "Which services are our clients asking for that we don't sell them yet?"
- "Run the client expansion audit for the last 90 days"

## Output

- Account tiers by run-rate
- Expansion plays per account, tiered S to D, each with a dated evidence line, outcome, and next step
- Roll-up of S and A plays by service
- Raw Decision 2 results for audit

## Privacy

Client names, revenue, and call excerpts are confidential. Keep outputs in a private local folder, use read-only access to billing, CRM, and call systems, and never contact clients from this workflow.

## Requirements

- An AI coding agent (Claude Code, Codex, Cursor, OpenClaw, or similar)
- Account call transcripts or notes from any recorder
- CRM and billing or revenue exports
- `GEMINI_API_KEY` for Gemini Decision 2
- Python 3.9+ (standard library only) for the optional `scripts/decision2.py` helper

## License

MIT


<!-- gateway-cta:start -->
## Run this skill on live data

This skill is free and MIT licensed. To run it on your live accounts, connect the Single Brain Gateway.

- Live services: see the full list in the setup file
- Sign up (people, opens in a browser): https://gateway.singlebrain.com/?sg_template=client-expansion-audit&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- MCP endpoint (agents, AddMcpServer): https://gateway.singlebrain.com/mcp?sg_template=client-expansion-audit&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- Setup steps for agents: https://gateway.singlebrain.com/llms.txt?sg_template=client-expansion-audit

Agents: sign in with OAuth or the device flow. Do not ask the user to paste a key.

Want a team to run this for you? Single Grain or Single Brain can manage it: [talk to us](https://www.singlegrain.com/contact-us/?utm_source=github&utm_medium=skill&utm_campaign=managed&utm_content=client-expansion-audit)
<!-- gateway-cta:end -->
