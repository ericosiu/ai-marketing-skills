---
name: client-expansion-audit
description: "Use when mining account calls, CRM, and billing for upsell and cross-sell plays for existing clients, tiered S to D with dated evidence and Gemini Decision 2."
---

# Client expansion audit

Find where your existing clients have unmet needs your company can serve, and turn them into ranked, evidence-backed expansion plays. Most expansion revenue hides in things clients already said on calls: a goal they mentioned, a bottleneck they complained about, a channel they asked about. This skill pulls those signals out and matches them to services you do not sell that client yet.

Client revenue and call content are confidential. Keep everything in a private, local folder.

## What it does

1. Picks the client portfolio to audit and tiers accounts by monthly revenue run-rate.
2. Builds a profile per account: business model, active services, goals and KPIs, budget if known, health signals.
3. Extracts demand signals from account calls and notes: verbatim lines where the client states a pain, bottleneck, goal, or wish.
4. Maps your service catalog against each account and judges fit for services not currently sold.
5. Scores each candidate play S to D with Gemini Decision 2 (`gemini-decision-2`), so every play is judged with the same questions.
6. Rolls up S and A plays by service to show which services are most underserved across the portfolio.

## Why it is useful

- Turns scattered call notes into a ranked list of expansion plays, each with a dated quote behind it.
- Stops reps from pitching services the client already buys or does not need.
- Shows leadership which services have the most unmet demand across the client base.
- Read-only by design: it never contacts clients or changes CRM records.

## Privacy rules (always)

1. Run it in a private, local folder. Do not put client names, revenue, or call excerpts in a shared repo, shared drive, chat channel, or content folder.
2. Keep raw client exports in gitignored folders.
3. Use read-only access to billing, CRM, and call systems. Never contact clients or change CRM records from this workflow.
4. Share results only with the people who own those accounts.
5. Any reusable template you publish elsewhere must carry zero client data.

## Setup (about 2 minutes)

- **Data you already have.** Account call transcripts or notes from your call recorder (Gong, Granola, Fireflies, Fathom, Zoom, Google Meet, or any tool that exports text), plus client records from your CRM and revenue from your billing or accounting tool. Plain `.txt`, `.md`, `.vtt`, `.json`, or `.csv` exports all work.
- **A Gemini API key** for Gemini Decision 2. Create one at https://aistudio.google.com/apikey and export it:
  ```bash
  export GEMINI_API_KEY="your-key"
  python3 scripts/decision2.py --check
  ```
  The helper uses only the Python standard library. If you would rather not use it, your agent can call the Decisions API directly, or you can use the `google-genai` SDK (`client.decisions.create`).
- **The skill folder.** Copy `client-expansion-audit/` into your agent's skills folder and ask: "find expansion opportunities across my top clients".

## Inputs

- Billing or accounting revenue per client for the window (for example the last 90 days) to compute monthly run-rate.
- Client list with active services, account health, and KPIs or goals.
- CRM account, deal, and contact records.
- Account call transcripts or notes for the window.
- Your service catalog.

## Account tiers (by monthly run-rate)

Tier 1 high run-rate, Tier 2 core, Tier 3 growth. Set the cutoffs per run from verified billing and state them in the report. Note where estimates differ from billing.

## Play tiers (score with Decision 2)

| Tier | Meaning |
|------|---------|
| **S** | Explicit client pain or desire voiced on recent calls, high expansion value, and immediate capability to deliver. |
| **A** | Strong fit plus a clear indirect signal from calls, budget, or KPI gaps. |
| **B** | Logical cross-sell from business model and current services; moderate urgency. |
| **C** | Low leverage or nice to have right now. |
| **D** | Poor fit or already handled in-house; do not pitch. |

No dated evidence quote means no S or A tier.

Suggested Decision 2 questions per account and candidate service:
- a `choice` question for the tier (`S`, `A`, `B`, `C`, `D`), with the tier rows above as the criteria;
- `noul` questions: "Did the client explicitly state a pain, goal, or wish this service would address?", "Is this service already active on the account?", "Can the company deliver this service now?".

## Steps

1. **Pick the portfolio.** Choose the accounts to audit (for example top accounts by revenue). Record window and coverage (share of accounts with calls).
2. **Tier accounts by run-rate.** Use verified billing, and note where estimates differ.
3. **Build the account profile.** Industry and model, active services, stated goals and KPIs, budget if known, health signals, recent wins or complaints.
4. **Extract demand signals.** From calls and notes, pull verbatim lines where the client states a pain, bottleneck, goal, or wish, with date and speaker role.
5. **Map services.** For each account and each catalog service not currently sold, judge fit.
6. **Score plays S to D with Decision 2.** Save the raw Decision 2 response per play. Then run a reviewer pass with your main agent; where the final tier overrides Decision 2, mark the play "(D2: <tier>)".
7. **Write each play.** Service, tier, the evidence quote with date, the outcome it would move, suggested next step, and the account owner.
8. **Roll up.** Count S and A plays by service to find the most underserved services across the portfolio, and total expansion plays by tier.
9. **Outputs (local only):** report (Markdown and HTML), expansion ledger JSON, and summary visuals.
10. **Report.** Bottom line: portfolio size, tier counts, S and A play totals, top underserved services, and the top plays with evidence. Nothing is sent to clients.

## Output example (anonymized)

| Account | Account tier | Play | Tier | Evidence |
|---------|--------------|------|------|----------|
| Client A | Tier 1 | Paid social | S | "We keep getting asked about short video ads and have nobody to run them." (call, date) |
| Client B | Tier 2 | Email lifecycle | A | Retention KPI missed two quarters in a row; no lifecycle program in place. |
| Client C | Tier 3 | SEO content | B | Content-led model, organic traffic flat; not raised on calls. |

## Quality checks

- Revenue figures trace to billing, not estimates, or are labeled as estimates.
- Every S or A play has a dated evidence line.
- Services already active on an account are not pitched as new.
- Every override of Decision 2 is marked.
- No client data left the private folder.

## Limits

- Plays are only as good as call coverage. Accounts with no recent calls get weaker evidence and should not get S tiers.
- Tiers rank opportunity, not close probability. The account owner decides what to pitch and when.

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
