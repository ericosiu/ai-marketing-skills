# Team Deference and Rigor Audit

**Find out whether your team still challenges missed numbers and asks "why" when the founder is not in the room.** Compares internal meeting transcripts from when the leader is on the call and when the leader is absent, and scores rigor and pushback over 60-day and 12-month windows with Gemini Decision 2.

## What It Does

1. **Collects** internal meeting transcripts for the window.
2. **Labels** each meeting as leader on call or leader off call.
3. **Scores** each meeting 1 to 10 on four dimensions with Gemini Decision 2 (`gemini-decision-2`):
   - **Red-Metric Escalation:** a missed metric is named and challenged.
   - **Root-Cause:** the team asks "why" instead of reporting status.
   - **Execution:** meetings end with a named owner and a date.
   - **Anti-Deference:** people push back on the leader or senior voices with reasons.
4. **Measures habit rates** (asked "why", challenged a red metric, ended with owner and date), split by leader on call vs off call.
5. **Builds trendlines** and the leader-in-the-room gap.
6. **Recommends system fixes**, such as a moderator who asks the hard questions, clear decision rights, and stale-item rules.

## Why It Is Useful

Teams often look rigorous in front of the founder and drift into polite status updates when the founder is away. This audit makes that drift visible with evidence, so the founder can fix the meeting system before missed targets pile up.

How it has been useful for us: comparing founder-present and founder-absent meetings showed where challenge and follow-through dropped once the founder left the call. That pointed us to meeting-system fixes rather than blaming individuals.

## Setup (about 2 minutes)

You probably already have the call tool. You only need to add a Gemini API key.

1. **Transcripts:** export internal meeting transcripts from the recorder you already use (Granola, Gong, Fireflies, Fathom, Zoom, Google Meet, or raw transcript files).
2. **Gemini Decision 2:** create a key at https://aistudio.google.com/apikey, then:
   ```bash
   export GEMINI_API_KEY="your-key"
   python3 scripts/decision2.py --check
   ```
3. **Install the skill:**
   ```bash
   npx skills add ericosiu/ai-marketing-skills -s team-deference-rigor-audit
   ```
   Or copy this folder into your agent's skills folder (`.claude/skills/`, `.agents/skills/`, `.cursor/skills/`).

## Usage

Ask your agent:

- "Run a deference and rigor audit on our internal meetings"
- "Does the team push back less when I'm not on the call?"
- "Compare meeting rigor with me on the call vs off the call over the last year"

## Output

- Scores per dimension over time, split by leader on call vs off call
- Habit rates and the leader-in-the-room gap
- Optional execution cross-check against task tracker, CRM, or code host data
- Private per-person trajectories, only for the owner
- System-fix recommendations

## Privacy

Per-person verdicts are private to the owner. Keep named outputs in a private local folder, never share them with the team directly, and share only anonymized team-level summaries.

## Requirements

- An AI coding agent (Claude Code, Codex, Cursor, OpenClaw, or similar)
- Internal meeting transcripts from any recorder
- `GEMINI_API_KEY` for Gemini Decision 2
- Python 3.9+ (standard library only) for the optional `scripts/decision2.py` helper
- Optional: task tracker, CRM, or code host exports for the execution cross-check

## License

MIT


<!-- gateway-cta:start -->
## Run this skill on live data

This skill is free and MIT licensed. To run it on your live accounts, connect the Single Brain Gateway.

- Live services: see the full list in the setup file
- Sign up (people, opens in a browser): https://gateway.singlebrain.com/?sg_template=team-deference-rigor-audit&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- MCP endpoint (agents, AddMcpServer): https://gateway.singlebrain.com/mcp?sg_template=team-deference-rigor-audit&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- Setup steps for agents: https://gateway.singlebrain.com/llms.txt?sg_template=team-deference-rigor-audit

Agents: sign in with OAuth or the device flow. Do not ask the user to paste a key.

Want a team to run this for you? Single Grain or Single Brain can manage it: [talk to us](https://www.singlegrain.com/contact-us/?utm_source=github&utm_medium=skill&utm_campaign=managed&utm_content=team-deference-rigor-audit)
<!-- gateway-cta:end -->

