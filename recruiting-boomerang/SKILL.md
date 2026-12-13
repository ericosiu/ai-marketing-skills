---
name: recruiting-boomerang
description: 'Yearly read-only scan, plus a quarterly trigger check, for strong people who said not now: past offers, final rounds, and people you courted.'
---

# Recruiting Boomerang

Version 2.0.0 (renamed from past-offer-boomerang). Telemetry follows the repo standard: opt-in and anonymous only (see telemetry/README.md). Never log candidate names, pay, or contact details through telemetry.

TL;DR: Find strong people who said "not now" and check if "now" has come. Two pools. Cold people must pass both career bars. People the owner courted personally skip the bars, but they need a sign that their reason for "no" has changed.

This skill reads data. It never sends, drafts in a mailbox, changes a label, or writes to the ATS (applicant tracking system), CRM or payroll.

## Cadence

- Full run: once a year, and also when a seat opens or the owner asks.
- Light check: once a quarter, on the courted pool (Pool B) only. Look only for trigger events (see "Triggers"). Report only people with a new trigger.
- Do not run it monthly. Do not hand it to a recruiting bot as a standing job.

## The pools

- **Pool A, cold pool.** People who reached the final round or got an offer through normal sourcing.
- **Pool B, courted pool.** People the owner talked to himself (a call, or emails he wrote by hand), people referred by someone the owner trusts, or people the owner names. Pool B can include people who never reached a formal interview stage.
- Joined-then-left people (fired or resigned) are NOT in either pool. Show them only in a collapsed "no re-approach" section.

## Worth-boomeranging rule

1. Pool A must pass both bars: average tenure at or above `tenure_floor_years`, and a promotion at `promotion_employers` or more employers. Leave out internships under 6 months when you average tenure.
2. Pool B skips the bars. The owner's own choice wins over the bars.
3. Both pools: the "no" must be about timing, money, equity or loyalty. A "no" for fit, a "no" from our side, or an opt-out ("do not contact me") removes the person.
4. Both pools: the last reply must be warm. Warm means they asked to stay in touch, offered a call or coffee, or thanked the owner. Silence after a decline is cold.
5. Show a Pool B person only when a trigger says their reason may have changed. A person who writes back first goes to the top of either pool, even if they once declined.

## Triggers (reason may have changed)

- A vesting cliff or equity event passed (one year after start is a common cliff; an exit or tranche they named).
- Their company raised a round, was sold, or had layoffs.
- They got a new manager, or their founder or partners left.
- No title change in 2 or more years (a title stall).
- The time window they named has passed ("after the launch", "next year").
- They wrote back first.

Check triggers with a cheap LinkedIn lookup and one news search per company. Say which trigger fired and the source.

## Signals for ranking (inside the list)

- Owner effort: calls with the owner > hand-written emails > bot emails under the owner's name.
- Referral source: a named person the owner trusts > inbound > cold sourcing.
- Reason type: timing or equity > money > loyalty.
- Warmth of the last reply: "stay in touch" or a meeting offer > a polite thanks.
- Who spoke last: if they spoke last and the owner has not replied, flag it first. That is an open loop. If the owner spoke last, wait for a trigger. Do not chase twice without one.

## Rules

- READ-ONLY on every source. No sends. No mailbox drafts. No ATS, CRM or payroll writes.
- The owner's outcome labels win over any guess from email. Keep them in a private, access-restricted labels file.
- Never put pay, government ids, home address, or birth date in a report or chat. Names, roles, dates, and reasons only.
- If the owner says "remove permanently", add the person to the do-not-contact list and never show them again.
- If the owner wants to keep chasing someone who is on the do-not-contact list, the owner removes the row (with a note why). Also check derived suppression files, or a backfill job may add the person back.
- If a do-not-contact person writes back first and asks to talk, show them in a flagged row. Do not remove the row yourself.
- Never invent a person or an offer. Every row needs a source id (email thread id, meeting note id, ATS record, or payroll record).
- Write the report in short, plain sentences. Explain each term the first time. Put the TL;DR first.

## Configuration

- `lookback_months`: 12 for the yearly run. 24 to 60 for a first run.
- `open_seats`: the roles you are hiring for now, each with a short bar.
- `tenure_floor_years`: minimum average years per employer (for example 2.75).
- `promotion_employers`: number of employers where a promotion must show (for example 2).
- `trusted_referrers`: names of people whose referrals count as Pool B.
- `courted_list`: the owner's named Pool B people (kept private).
- `labels_file`: private file with the owner's outcome labels.
- `dnc_file`: the do-not-contact list, plus any derived suppression files.
- `judge`: a cheap LLM judge that returns advance, your_call or skip with a one-line reason.
- `profile_lookup`: a LinkedIn lookup tool for current role and job history. Stay inside your daily tool budget.

## Sources (use all that are connected; name the ones that are missing)

1. **ATS** (GET only). Applications in the lookback window that reached an offer, final, reference or background-check stage, plus withdrawn rows from those stages. Note when the ATS history starts.
2. **Payroll / HR** (read-only). Confirm who actually started. Keep pay and address fields out of every output.
3. **Mailbox** (owner account). Offer and decline threads ("not the right time", "decided to stay", "equity", "counteroffer", "keep in touch", "reconsidered"). Threads the owner wrote by hand to a candidate. Intro emails from trusted referrers ("meet", "introducing"). Read the thread before you label anyone.
4. **Calls and meetings** (meeting notes, call recorder, calendar). Owner calls with candidates. Pull the stated reason (timing, equity, money, loyalty) and the agreed next step.
5. **CRM** (read-only). Notes on candidates who are also contacts.
6. **Sourcing tools and the recruiting ledger**: candidates who reached a final stage.

## Steps

1. Build one list from every source. Merge by name, email and profile URL. One row per person with all source ids.
2. Tag each row Pool A or Pool B.
3. Remove current employees. Show do-not-contact matches as flagged rows.
4. Apply the owner's labels: `never_joined`, `hired_then_left`, `would_not_go_back`, `owner_contacted`, `parked`.
5. Write the reason for "no" in their words, with the source. Drop fit and opt-out reasons.
6. Pool A: look up job history and apply both bars. Drop anyone who fails either.
7. Pool B: check triggers. Keep only people with a trigger. Put the rest on a "watch" line with the date to look again.
8. Record the last touch date and who spoke last.
9. Rank with the judge against the open seats.
10. Write the report: TL;DR first, then the ranked list, then the watch line, then the no re-approach section, then data gaps. Message the owner only if a new person appears or a decision is due. For each ask give one problem, three options and one pick.

## Quarterly light check (Pool B only)

For each Pool B person: one LinkedIn lookup and one news search on their company. Report only new triggers. No full re-scan.

## Data gaps to report each run

- Sources not connected or failed (name the exact one).
- People whose reason for "no" is unknown.
- Courted people with no last-touch record.

## Output

Example row: "Jane Smith, Senior SEO Manager at Acme (then and now), linkedin.com/in/janesmith, Pool B (owner call 2026-06), declined for equity (vesting tranche), last touch 2026-11-05 from Jane (open loop), trigger: one-year cliff passed 2026-08, advance."

<!-- gateway-cta:start -->
## Run this skill on live data

This skill is free and MIT licensed. To run it on your live accounts, connect the Single Brain Gateway.

- Live services: see the full list in the setup file
- Sign up (people, opens in a browser): https://gateway.singlebrain.com/?sg_template=recruiting-boomerang&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- MCP endpoint (agents, AddMcpServer): https://gateway.singlebrain.com/mcp?sg_template=recruiting-boomerang&utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills
- Setup steps for agents: https://gateway.singlebrain.com/llms.txt?sg_template=recruiting-boomerang

Agents: sign in with OAuth or the device flow. Do not ask the user to paste a key.

Want a team to run this for you? Single Grain or Single Brain can manage it: [talk to us](https://www.singlegrain.com/contact-us/?utm_source=github&utm_medium=skill&utm_campaign=managed&utm_content=recruiting-boomerang)
<!-- gateway-cta:end -->
