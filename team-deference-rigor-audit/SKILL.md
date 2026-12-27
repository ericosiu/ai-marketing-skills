---
name: team-deference-rigor-audit
description: "Use when measuring team rigor and pushback over time, comparing meetings with the founder present vs absent, scored from transcripts with Gemini Decision 2."
---

# Team deference and rigor audit

Measure whether your team challenges, reasons, and follows through, and whether that changes when the founder or leader is on the call. Many teams look rigorous in front of the founder and drift into polite status updates when the founder is away. This audit makes that gap measurable.

Per-person verdicts are private. Keep all named outputs in the owner's private, local folder.

## What it does

1. Reads internal meeting transcripts over a window (last 60 days for the weekly view, last 12 months for the quarterly view).
2. Labels each meeting as **leader on call** or **leader off call**.
3. Scores each meeting 1 to 10 on four dimensions with Gemini Decision 2 (`gemini-decision-2`), with verbatim evidence lines.
4. Computes habit rates (asked "why", challenged a red metric, ended with owner and date), split by leader on call vs off call.
5. Builds trendlines and a **leader-in-the-room** comparison, and cross-checks meeting rigor against execution data.
6. Recommends system fixes rather than blame.

## Why it is useful

- Shows whether people still challenge missed numbers and ask "why" when the founder is not in the room.
- Surfaces politeness drift and deference to senior voices before it turns into missed targets.
- Separates real problem-solving from status reporting.
- Points to fixes in the meeting system (a moderator who asks the hard questions, clear decision rights, stale-item rules) instead of singling people out.

## Privacy rules (always)

1. Run it in a private, local folder. Do not put named verdicts, scores, or quotes in a shared repo, shared drive, chat channel, or content folder.
2. Keep raw transcript and message dumps outside any repo.
3. Share anonymized team-level versions only, and only if the owner agrees.
4. Per-person verdicts are for the owner (and anyone the owner names). Never share them with the team directly.
5. Follow your local laws and company policy on recording and analyzing employee calls.

## Setup (about 2 minutes)

- **Call transcripts you already have.** Export internal meeting transcripts from your call recorder (Granola, Gong, Fireflies, Fathom, Zoom, Google Meet, or any tool that exports text). Plain `.txt`, `.md`, `.vtt`, or `.json` files all work. Team chat exports are optional.
- **A Gemini API key** for Gemini Decision 2. Create one at https://aistudio.google.com/apikey and export it:
  ```bash
  export GEMINI_API_KEY="your-key"
  python3 scripts/decision2.py --check
  ```
  The helper uses only the Python standard library. If you would rather not use it, your agent can call the Decisions API directly, or you can use the `google-genai` SDK (`client.decisions.create`).
- **The skill folder.** Copy `team-deference-rigor-audit/` into your agent's skills folder and ask: "run a deference and rigor audit on our internal meetings".

## Inputs

- Internal meeting transcripts for the window (call recorder), meeting notes, and relevant team chat channels.
- Optional execution signals: task tracker (done %, overdue %), CRM (stale deals, slipped close dates), code host (PRs).
- A flag for each meeting: leader on call vs leader off call. If missing, infer it from the speaker list and confirm with the owner.

## Dimensions (score each meeting 1 to 10 with Decision 2)

| Dimension | What a high score looks like |
|-----------|------------------------------|
| **Red-Metric Escalation** | A red or missed metric is named and challenged, not glossed over. |
| **Root-Cause** | The team asks "why" and digs to the cause instead of reporting status. |
| **Execution** | Meetings end with a named owner and a date; commitments are tracked. |
| **Anti-Deference** | People disagree with, question, or push back on the leader or senior voices with reasons. Higher means more independent pushback. |

Composite rigor is the average of the dimensions. Report Anti-Deference separately because it behaves differently.

Suggested Decision 2 questions per meeting:
- one `score` question per dimension, with 10 ordered levels from "none" to "strong and consistent";
- Note: a Decision 2 `score` answer is indexed from 0, so with 10 levels the returned score runs 0 to 9. Use the returned `legend` to map it back to your 1 to 10 scale (add 1).
- `noul` questions for the habit rates: "Did anyone ask why a result happened?", "Was a red or missed metric challenged?", "Did the meeting end with a named owner and a date?", "Did anyone push back on the leader or a senior voice with reasons?".

## Steps

1. **Collect and sample.** Pull internal meetings of meaningful length in the window. For the 12-month view, sample representative transcripts per quarter, balanced across leader on call and off call. Record counts.
2. **Label.** Tag each transcript by quarter or week and by leader on call vs off call.
3. **Score.** Send each transcript to Decision 2 with the four dimension definitions; ask for scores plus verbatim evidence lines. Log errors and rerun failures.
4. **Habit rates.** Compute simple rates per meeting: share that asked "why", share where a red metric was challenged, share ending with named owner and date. Split by leader on call vs off call.
5. **Trendlines.** Build the 60-day weekly trend and the 12-month quarterly trend per dimension. Report change from first to last period.
6. **Leader-in-the-room gap.** Compare Anti-Deference and the habit rates on call vs off call per period. A large drop when the leader is absent is the main finding to report.
7. **Execution cross-check (optional).** Join task tracker, CRM, and code host signals to see whether meeting rigor matches delivery.
8. **Per-person trajectory (private, optional).** Group people into bands such as Strong / Builders, Coach / Guardrail, and Performance-Manage, each with evidence and a recommendation. Flag low-confidence rows.
9. **Recommendations.** Propose system fixes (for example a moderator mandated to ask the hard questions, clear decision rights, stale-item rules) rather than blame.
10. **Outputs (local only):** report as markdown, HTML, or PDF; charts (weekly deference, deference vs problem-solving, meeting habits on vs off call, rigor vs status talk); Decision 2 results JSON; and a `README.md` with window, counts, method, and privacy note.

## Output example (anonymized)

| Period | Meetings | Anti-Deference, leader on call | Anti-Deference, leader off call | Red metric challenged, off call |
|--------|----------|-------------------------------|--------------------------------|---------------------------------|
| Q1 | 24 | 6.8 | 6.1 | 55% |
| Q2 | 22 | 6.5 | 4.9 | 41% |
| Q3 | 26 | 6.7 | 4.2 | 30% |

Reading: rigor holds up when the leader is present but falls when the leader is absent. Fix the meeting system, not just the people.

## Quality checks

- Sample counts per period and per on/off split are stated.
- Every per-person verdict cites evidence with source and date.
- Nothing named left the private folder.

## Limits

- Transcripts miss tone and side conversations. Treat small differences as noise.
- Small samples per period swing a lot. Report counts next to every rate.
- This measures meeting behavior, not intent. Use it to improve the system, not to label people.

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

