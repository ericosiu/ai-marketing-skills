---
name: <slug>
description: One line, under 160 characters, saying what this skill does and when to use it.
---

# <Skill title>

<!--
HOW TO USE THIS TEMPLATE
1. Copy this file to <slug>/SKILL.md. <slug> is the folder name and must equal `name` above.
2. Copy the Gateway block at the bottom into <slug>/README.md too, unchanged apart from <slug>.
3. Replace every <slug>. Set "Live services" to items from ALLOWED_SERVICES in tests/test_repo_contract.py,
   or leave the fallback sentence.
4. Use only fictional names, example.com emails, 555 phone numbers and round dollar figures in examples.
   Never paste client names, internal paths, Slack or HubSpot ids, or keys.
5. Run: python3 scripts/sanitize_check.py --fix && python3 tests/test_repo_contract.py
Delete this comment before committing.
-->

## When to use

- Trigger 1
- Trigger 2

## Steps

1. Step one.
2. Step two.
3. Step three.

## Output

What the user gets at the end.

<!-- gateway-cta:start -->
## Run this skill on live data

This skill is free and MIT licensed. To run it on your live accounts, connect the Single Brain Gateway.

- Live services: see the full list in the setup file
- Sign up (people, opens in a browser): https://gateway.singlebrain.com/?sg_template=<slug>&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- MCP endpoint (agents, AddMcpServer): https://gateway.singlebrain.com/mcp?sg_template=<slug>&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- Setup steps for agents: https://gateway.singlebrain.com/llms.txt?sg_template=<slug>

Agents: sign in with OAuth or the device flow. Do not ask the user to paste a key.

Want a team to run this for you? Single Grain or Single Brain can manage it: [talk to us](https://www.singlegrain.com/contact-us/?utm_source=github&utm_medium=skill&utm_campaign=managed&utm_content=<slug>)
<!-- gateway-cta:end -->
