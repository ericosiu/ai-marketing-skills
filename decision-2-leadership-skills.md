# Decision 2 Leadership Skills: Overview

Three skills for founders and leadership teams. Each one reads data you already have (call transcripts, meeting notes, CRM records) and uses **Gemini Decision 2** (`gemini-decision-2`) to score it the same way every time, with calibrated confidence.

**The main idea:** these skills are driven by Decision 2, plus whatever call and CRM connectors you already use. You keep your current recorder and CRM. The only thing to add is a Gemini API key.

| Skill | Question it answers | Main inputs |
|-------|---------------------|-------------|
| [ai-native-team-scoring](ai-native-team-scoring/) | Who on the team actually builds and ships with AI, versus who mostly talks about it? | Internal call transcripts |
| [team-deference-rigor-audit](team-deference-rigor-audit/) | Does the team still challenge missed numbers, ask "why", and push back when the founder is not on the call? | Internal meeting transcripts, optional execution data |
| [client-expansion-audit](client-expansion-audit/) | Where are the upsell and cross-sell plays hiding in existing client accounts? | Account calls, CRM, billing, delivery signals |

## 1. AI-native team scoring

**What it does.** Reads internal call transcripts over a window (for example 6 to 12 months), groups what each person said, showed, or was credited with, and scores each person 1 to 10 against a fixed rubric. Decision 2 puts each person in one of four buckets:

- **AI-Native (7 to 10):** builds or ships agents, automations, or systems; redesigns their workflow around AI; teaches others; ties AI work to a moved metric.
- **Bolt-On (5 to 6):** uses AI regularly inside an unchanged workflow.
- **Incremental (3 to 4):** occasional or surface use, such as drafting or summarizing.
- **Unacceptable (1 to 2):** avoids or resists AI, or shows no evidence of use.

Every row carries one verbatim proof line and a confidence flag.

**How it has been useful for us.** Across a year of internal calls, it separated people who ship their own agents and automations from people who mostly use AI for drafts. The proof line made each conversation concrete, and the low-confidence flags kept us from judging quiet builders on thin evidence.

## 2. Team deference and rigor audit

**What it does.** Reads internal meeting transcripts and labels each meeting as leader on call or leader off call. Decision 2 scores each meeting 1 to 10 on four dimensions:

- **Red-Metric Escalation:** a missed metric is named and challenged.
- **Root-Cause:** the team asks "why" instead of reporting status.
- **Execution:** meetings end with a named owner and a date.
- **Anti-Deference:** people push back on the leader or senior voices with reasons.

It builds 60-day and 12-month trends and measures the leader-in-the-room gap.

**How it has been useful for us.** Comparing founder-present and founder-absent meetings showed where challenge and follow-through dropped once the founder left the call. That pointed us to meeting-system fixes, such as a moderator who asks the hard questions and clear decision rights, rather than blaming individuals.

## 3. Client expansion audit

**What it does.** Picks a client portfolio, tiers accounts by revenue run-rate, and pulls demand signals from account calls: verbatim lines where a client states a pain, bottleneck, goal, or wish. It maps your service catalog against each account and has Decision 2 score each candidate play from S (explicit client pain, high value, can deliver now) to D (poor fit or handled in-house). A roll-up shows which services are most underserved across the portfolio.

**How it has been useful for us.** Auditing our top accounts surfaced which services clients were asking for or struggling without, and grouped the strongest plays so leadership could see where to focus expansion conversations.

## Setup (about 2 minutes)

1. **Keep your current tools.** Any call recorder that exports transcripts works (Gong, Granola, Fireflies, Fathom, Zoom, Google Meet), and any CRM or billing export works for the expansion audit. Plain `.txt`, `.md`, `.vtt`, `.json`, or `.csv` files are enough. If your agent already has connectors for these tools, it can read them directly.
2. **Add Gemini Decision 2.** Create a key at https://aistudio.google.com/apikey, then:
   ```bash
   export GEMINI_API_KEY="your-key"
   ```
   Each skill ships a small standard-library helper, `scripts/decision2.py`. Run `python3 scripts/decision2.py --check` to confirm the key works.
3. **Install the skills:**
   ```bash
   npx skills add ericosiu/ai-marketing-skills -s ai-native-team-scoring
   npx skills add ericosiu/ai-marketing-skills -s team-deference-rigor-audit
   npx skills add ericosiu/ai-marketing-skills -s client-expansion-audit
   ```
   Or copy the folders into your agent's skills folder (`.claude/skills/`, `.agents/skills/`, `.cursor/skills/`).

## Privacy

All three skills produce sensitive output: named scores for real people, or confidential client revenue and call excerpts. Keep outputs in a private local folder, never push them to a shared repo or channel, and share only anonymized or team-level summaries. Treat people scores as decision support, not verdicts.

## License

MIT
