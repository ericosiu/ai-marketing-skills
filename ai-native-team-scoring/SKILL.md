---
name: ai-native-team-scoring
description: "Use when scoring how AI-native a team really is from call transcripts, by shipped behavior rather than self-reported AI use, with Gemini Decision 2."
---

# AI-native team scoring

Score each person on your team by what they actually build and ship with AI, using evidence from your own call transcripts. Self-assessments and "I use ChatGPT every day" claims are easy to inflate. What people say and demo on real calls is harder to fake.

This is a private people-rating workflow. Outputs name real people and their scores, so keep everything local and private to the founder or owner running it.

## What it does

1. Reads internal call transcripts or meeting notes over a window (for example the last 6 to 12 months).
2. Groups what each internal person said, showed, or was credited with.
3. Scores each person 1 to 10 against a fixed rubric and puts them in one of four buckets.
4. Uses Gemini Decision 2 (`gemini-decision-2`) to score each evidence bundle the same way every time, with calibrated confidence.
5. Returns a leaderboard with one proof line per person, plus low-confidence flags for anyone the calls do not capture well.

## Why it is useful

- Separates people who **build** with AI (agents, automations, redesigned workflows) from people who **talk** about AI.
- Gives the founder an objective, evidence-backed view for coaching, hiring, and role decisions.
- Makes the gap visible: who is teaching others and moving a metric, and who is only drafting or summarizing.
- Repeatable: rerun it each quarter to see who is moving up.

## Privacy rules (always)

1. Run it in a private, local folder. Do not put named outputs in a shared repo, shared drive, chat channel, or content folder.
2. Keep raw transcript dumps outside any repo. Store only derived scores, proof lines, and the report.
3. Share only anonymized team-level summaries (bucket counts and shares), and only if the owner agrees.
4. Treat scores as decision support, not verdicts. Review low-confidence rows yourself before acting.
5. Follow your local laws and company policy on recording and analyzing employee calls.

## Setup (about 2 minutes)

- **Call transcripts you already have.** Export transcripts from your call recorder (Granola, Gong, Fireflies, Fathom, Zoom, Google Meet, or any tool that exports text). Plain `.txt`, `.md`, `.vtt`, or `.json` files all work.
- **A Gemini API key** for Gemini Decision 2. Create one at https://aistudio.google.com/apikey and export it:
  ```bash
  export GEMINI_API_KEY="your-key"
  python3 scripts/decision2.py --check
  ```
  The helper uses only the Python standard library. If you would rather not use it, your agent can call the Decisions API directly, or you can use the `google-genai` SDK (`client.decisions.create`).
- **The skill folder.** Copy `ai-native-team-scoring/` into your agent's skills folder and ask: "score my team's AI-nativeness from these transcripts".

## Inputs

- Call transcripts or notes for the window, plus meeting notes if available.
- A roster of internal speakers with role and current or former status.
- Optional: the owner's own notes for people whose work rarely shows up on calls (for example engineers who ship quietly).

## Rubric (score 1 to 10, then assign a bucket)

| Bucket | Score | What the evidence shows |
|--------|-------|-------------------------|
| **AI-Native** | 7 to 10 | Builds or ships agents, automations, or systems themselves; redesigns their workflow around AI; teaches or unblocks others; ties AI work to a moved metric. |
| **Bolt-On** | 5 to 6 | Uses AI tools regularly inside an unchanged workflow; gets output faster but does not rebuild the process. |
| **Incremental** | 3 to 4 | Occasional or surface use (drafting, summarizing) with little evidence of changed output or ownership. |
| **Unacceptable** | 1 to 2 | Avoids AI, resists adoption, or shows no evidence of use despite the expectation. |

Signals that count as evidence of building: demoing a working agent or automation on a call, describing a workflow they replaced, sharing code, prompts, or evals they wrote, helping a teammate automate something, and reporting a metric that moved because of it.

Signals that do not count on their own: saying "I use AI a lot", mentioning a tool by name, or summarizing a meeting with AI.

## Steps

1. **Collect.** Gather calls in the window. Keep internal calls and internal speakers only. Record counts: calls pulled, transcripts available, speakers found.
2. **Group by speaker.** For each internal speaker, gather their utterances and any work credited to them, with call date and call id. Note call count and last call date.
3. **Build an evidence bundle per person.** Keep it to the passages that show (or fail to show) AI use and building. Trim small talk.
4. **Score with Decision 2.** For each person, send the evidence bundle with the rubric. Ask for:
   - a `choice` question for the bucket (`ai_native`, `bolt_on`, `incremental`, `unacceptable`), with the rubric rows as the criteria;
   - a `score` question for the 1 to 10 level, with 10 ordered levels;
   - `noul` questions for the key signals: builds or ships systems themselves, redesigned their own workflow, teaches or unblocks others, tied AI work to a moved metric.
   Save the raw Decision 2 response for each person.
   Note: a Decision 2 `score` answer is indexed from 0, so with 10 levels the returned score runs 0 to 9. Use the returned `legend` to map it back to your 1 to 10 scale (add 1).
5. **Reviewer pass.** Have your main agent (or a stronger reviewer model) read each bundle and the Decision 2 answer. Where the final bucket overrides Decision 2, mark the row "(D2: <bucket>)".
6. **Evidence standard.** Every row needs one verbatim proof line with source and date. No proof line means the row is low confidence.
7. **Confidence flags.** Mark "Low confidence" for very low call volume, sampled-only evidence, or work known to happen off calls. Let the owner verify those rows.
8. **Summarize.** Bucket totals split by current vs former, top of the board, close calls between buckets, and low-confidence rows.
9. **Outputs (local only):** `leaderboard.md`, optional `leaderboard.html` and `leaderboard-rows.json`, raw Decision 2 results, and a `README.md` with window, counts, method, and privacy note.
10. **Report.** Give the owner the bottom line (bucket counts, current vs former) and the low-confidence list. Do not send it anywhere else.

## Output example (anonymized)

| Person | Bucket | Score | Proof line | Confidence |
|--------|--------|-------|------------|------------|
| Person A | AI-Native | 8 | "I replaced the weekly manual report with an agent that pulls the numbers and drafts it." (call, date) | High |
| Person B | Bolt-On | 6 | "I use AI to write first drafts of every proposal now." (call, date) | High |
| Person C | Incremental | 3 | "I tried it for meeting notes once." (call, date) | Low (2 calls) |

## Quality checks

- Counts reconcile: speakers scored equals rows in the table.
- Every override of Decision 2 is marked.
- Every row has a proof line or a low-confidence flag.
- No named output left the private folder.

## Limits

- Calls only capture what people say and show. Quiet builders can be under-scored, which is why low-confidence flags and owner notes exist.
- The rubric measures AI-nativeness, not overall performance. Do not use it alone for employment decisions.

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

