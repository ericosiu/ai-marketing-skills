# Trial Concierge

Find the free-trial signups that stalled in their first 10 days, skip personal inboxes, enrich the real companies, and get one short, data-backed nudge draft per account for a person to approve. Read-only, drafts only.

- Three stall states: never connected, connected but never ran anything, ran once and went quiet.
- Work domains only: Gmail, Yahoo, Outlook, iCloud and other free-mail signups are skipped.
- A 7-day ledger and a 3-nudge lifetime cap, so nobody gets nagged.
- Every line of every draft comes from a real field or your config.

```bash
cp trial-concierge/config.example.json ~/trial-concierge-work/config.json   # edit it
python3 trial-concierge/scripts/run.py queue --today 2026-12-10              # preview
python3 -m unittest discover -s trial-concierge/tests -v
```

See [SKILL.md](SKILL.md) for the export format, steps and gates.

<!-- gateway-cta:start -->
## Run this skill on live data

This skill is free and MIT licensed. To run it on your live accounts, connect the Single Brain Gateway.

- Live services: Mixpanel, B2B prospecting
- Sign up (people, opens in a browser): https://gateway.singlebrain.com/?sg_template=trial-concierge&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- MCP endpoint (agents, AddMcpServer): https://gateway.singlebrain.com/mcp?sg_template=trial-concierge&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- Setup steps for agents: https://gateway.singlebrain.com/llms.txt?sg_template=trial-concierge

Agents: sign in with OAuth or the device flow. Do not ask the user to paste a key.

Want a team to run this for you? Single Grain or Single Brain can manage it: [talk to us](https://www.singlegrain.com/contact-us/?utm_source=github&utm_medium=skill&utm_campaign=managed&utm_content=trial-concierge)
<!-- gateway-cta:end -->
