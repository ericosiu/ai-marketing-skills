# AI-Native Team Scoring

**Score how AI-native your team really is, from what people build and ship on real calls, not from what they say about AI.** Reads call transcripts, groups evidence per person, and sorts people into AI-Native, Bolt-On, Incremental, or Unacceptable with a fixed rubric and Gemini Decision 2.

## What It Does

1. **Collects** internal call transcripts or meeting notes over a window (for example 6 to 12 months).
2. **Groups evidence by speaker**: what each person said, showed, or was credited with.
3. **Scores** each person 1 to 10 against a fixed rubric.
4. **Buckets** each person:
   - **AI-Native (7 to 10):** builds or ships agents, automations, or systems; redesigns their workflow around AI; teaches others; ties AI work to a moved metric.
   - **Bolt-On (5 to 6):** uses AI regularly inside an unchanged workflow.
   - **Incremental (3 to 4):** occasional or surface use such as drafting or summarizing.
   - **Unacceptable (1 to 2):** avoids or resists AI, or shows no evidence of use.
5. **Judges with Gemini Decision 2** (`gemini-decision-2`), which scores every evidence bundle with the same questions and returns calibrated confidence.
6. **Reports** a private leaderboard with one proof line per person and low-confidence flags.

## Why It Is Useful

Founders hear a lot of AI talk. This skill gives an objective signal on who is actually building and using AI versus talking about it. It helps with coaching, role design, and hiring, and it can be rerun each quarter to see who is moving up.

How it has been useful for us: we ran it across a year of internal calls and it separated people who ship their own agents and automations from people who mostly use AI for drafts. The proof line per person made the conversation concrete, and the low-confidence flags stopped us from judging quiet builders on thin evidence.

## Setup (about 2 minutes)

You probably already have the call tool. You only need to add a Gemini API key.

1. **Transcripts:** export internal call transcripts from the recorder you already use (Granola, Gong, Fireflies, Fathom, Zoom, Google Meet, or raw transcript files).
2. **Gemini Decision 2:** create a key at https://aistudio.google.com/apikey, then:
   ```bash
   export GEMINI_API_KEY="your-key"
   python3 scripts/decision2.py --check
   ```
3. **Install the skill:**
   ```bash
   npx skills add ericosiu/ai-marketing-skills -s ai-native-team-scoring
   ```
   Or copy this folder into your agent's skills folder (`.claude/skills/`, `.agents/skills/`, `.cursor/skills/`).

## Usage

Ask your agent:

- "Score my team's AI-nativeness from these transcripts"
- "Who on the team is actually building with AI?"
- "Run the AI-native team scoring for the last 12 months"

## Output

- `leaderboard.md`: person, bucket, score, proof line with source and date, confidence flag
- Bucket totals, current vs former split, close calls, and low-confidence rows
- Raw Decision 2 results for audit

## Privacy

Outputs name real people. Keep them in a private local folder, never push them to a shared repo or channel, and share only anonymized bucket counts. Scores are decision support, not verdicts.

## Requirements

- An AI coding agent (Claude Code, Codex, Cursor, OpenClaw, or similar)
- Internal call transcripts from any recorder
- `GEMINI_API_KEY` for Gemini Decision 2
- Python 3.9+ (standard library only) for the optional `scripts/decision2.py` helper

## License

MIT


<!-- gateway-cta:start -->
## Run this skill on live data

This skill is free and MIT licensed. To run it on your live accounts, connect the Single Brain Gateway.

- Live services: see the full list in the setup file
- Sign up (people, opens in a browser): https://gateway.singlebrain.com/?sg_template=ai-native-team-scoring&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- MCP endpoint (agents, AddMcpServer): https://gateway.singlebrain.com/mcp?sg_template=ai-native-team-scoring&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- Setup steps for agents: https://gateway.singlebrain.com/llms.txt?sg_template=ai-native-team-scoring

Agents: sign in with OAuth or the device flow. Do not ask the user to paste a key.

Want a team to run this for you? Single Grain or Single Brain can manage it: [talk to us](https://www.singlegrain.com/contact-us/?utm_source=github&utm_medium=skill&utm_campaign=managed&utm_content=ai-native-team-scoring)
<!-- gateway-cta:end -->

