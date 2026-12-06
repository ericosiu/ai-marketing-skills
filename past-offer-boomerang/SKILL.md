---
name: past-offer-boomerang
description: Monthly read-only scan for people who got a job offer or reached the final round but never joined, ranked against open seats for a go-back.
---

# Past-Offer Boomerang

Version 1.0.0. Telemetry follows the repo standard: opt-in and anonymous only (see telemetry/README.md). Never log candidate names, pay, or contact details through telemetry.

Goal: find strong people you already vetted who never joined. They cost less to win back than new people, and they already know you.

This skill reads data. It never sends, drafts in a mailbox, changes a label, or writes to the ATS or payroll.

## When to use

- The first day of each month (standing run).
- A seat opens. Check this pool first, before any new sourcing.
- The owner asks "who did we make offers to that we can go back to?"

## Pool rule

Only people who reached the final round or got an offer count. Earlier-stage candidates are out.

Joined-then-left people (fired or resigned) are NOT in the pool. Show them only in a collapsed "no re-approach" section.

## Rules

- READ-ONLY on every source. No sends. No mailbox drafts. No ATS writes. No payroll writes.
- The owner's outcome labels win over any guess from email. Keep them in a private, access-restricted labels file.
- Never put pay, government ids, home address, or birth date in a report or chat. Names, roles, dates, and reasons only.
- If the owner already contacted someone, mark "Owner contacted" and do not suggest outreach.
- If the owner says "remove permanently", add the person to the do-not-contact list and never show them again.
- Never invent a person or an offer. Every row needs a source id (email thread id, ATS record, or payroll record).
- Show only people who pass BOTH your tenure bar and your promotion bar (see Configuration). Anyone who fails either is left out, not shown as a maybe.
- Write the report in short, plain sentences. Explain each term the first time. Put the TL;DR first.

## Configuration

All deployment-specific values live in one config block. Nothing personal is baked into this skill.

- `lookback_months`: how far back to search. 24 is a good start; 60 finds more.
- `open_seats`: the roles you are hiring for now, each with a short bar.
- `tenure_floor_years`: minimum average years per employer (for example 2.75).
- `promotion_bar`: minimum number of promotions inside one company (for example 1).
- `labels_file`: private file with the owner's outcome labels.
- `dnc_file`: the do-not-contact list.
- `judge`: a cheap LLM judge that returns one of advance, your_call, skip with a one-line reason.
- `profile_lookup`: a LinkedIn lookup tool for current role and job history. Stay inside your daily tool budget.

## Sources (use all that are connected; name the ones that are missing)

1. **ATS** (GET only). Pull applications for the lookback window with candidate, job, stage, and reject reason. Keep rows at an offer, final, reference, background-check, or hired stage, plus rejected or withdrawn rows that reached those stages. Note when the ATS history starts; older offers come only from email and payroll.
2. **Payroll / HR** (read-only). Use it to confirm who actually started. Signs of "never joined": offer accepted but no employee record, onboarding never finished, or hire and end on the same day. Keep pay and address fields out of every shared output.
3. **Mailbox** (owner account). Search the lookback window for: "offer", "offer letter", "job offer"; payroll "accepted your offer" and "starts next week" notices (accepted with no start notice is a signal); decline phrases ("decided to stay", "not the right time", "accepted another", "withdraw", "thank you for the offer"); counteroffer and pay threads; reference-check threads; late-stage assignment emails (assessment, test project). Read the thread before you label anyone.
4. **Calls and meetings** (call recorder, meeting notes, calendar) when connected: final-round interviews with no hire.
5. **Sourcing tools** when connected: candidates who reached a final stage.
6. **Team chat** user search: a proxy for "is this person at the company now". Absence is an inference only. Say so.

## Steps

1. Build one list of people with an offer or final-round record from every source. Merge by name, email, and profile URL. Keep one row per person with all source ids.
2. Remove current employees. Remove anyone on the do-not-contact list, but show them as flagged so the owner sees the match.
3. Apply the owner's outcome labels: `never_joined` (pool), `hired_then_left` (no re-approach), `would_not_go_back` (no re-approach), `owner_contacted` (pool, no outreach), `parked` (pool, revisit later).
4. Cross-check with payroll. A person with an accepted offer and no real start goes to the pool as "said yes, then no".
5. Pool only: look up the current role and job history with the profile lookup tool. Mark name-only matches as medium confidence.
6. Apply the tenure and promotion bars. Drop anyone who fails either.
7. For each person left, write why they did not join (their words, quoted from the source) and whether that reason has changed (new job, new timing, new facts).
8. Rank with the judge (advance, your_call, skip) against the open seats. Weigh seat fit most. A timing or family reason that is now unknown is neutral. A move that makes joining unlikely is a caution. Add a one-line reason for each label.
9. Write the report: TL;DR first (top picks and one pick), then top picks, then the full pool table with source ids, then a collapsed "Joined then left, no re-approach" section, then data gaps.
10. Message the owner only if a new top pick appeared since last month or a decision is due. No status-only messages. For each ask, give one problem, three options, and one pick. Do not draft outreach unless asked; give a proposal.

## Data gaps to report each run

- Which sources were not connected or failed (name the exact one).
- Offers that exist only as first-name payroll notices.
- Anyone whose exit type (fired or resigned) has no owner label.

## Monthly check

Compare with last month's pool. Report only: new pool people, anyone whose reason changed, and anyone the owner contacted.

## Output

One report with the TL;DR, the ranked pool (only people who pass both bars), the no re-approach section, and data gaps. Example row: "Jane Smith, Senior SEO Manager, offer 2025-09, declined for timing, now at Acme Corp, advance: strong fit for the open SEO seat."

<!-- gateway-cta:start -->
## Run this skill on live data

This skill is free and MIT licensed. To run it on your live accounts, connect the Single Brain Gateway.

- Live services: see the full list in the setup file
- Sign up (people, opens in a browser): https://gateway.singlebrain.com/?sg_template=past-offer-boomerang&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- MCP endpoint (agents, AddMcpServer): https://gateway.singlebrain.com/mcp?sg_template=past-offer-boomerang&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- Setup steps for agents: https://gateway.singlebrain.com/llms.txt?sg_template=past-offer-boomerang

Agents: sign in with OAuth or the device flow. Do not ask the user to paste a key.

Want a team to run this for you? Single Grain or Single Brain can manage it: [talk to us](https://www.singlegrain.com/contact-us/?utm_source=github&utm_medium=skill&utm_campaign=managed&utm_content=past-offer-boomerang)
<!-- gateway-cta:end -->
