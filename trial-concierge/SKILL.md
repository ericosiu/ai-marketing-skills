---
name: trial-concierge
description: Find stalled free-trial signups, skip free-mail inboxes, enrich work domains, and draft one data-backed nudge each for approval. Never sends.
---

# Trial Concierge

A daily queue of trial accounts that signed up and then stalled, with one nudge draft each. Every sentence in a draft comes from a real field (signup day, template, sessions, calls, services used, connected accounts) or from your `config.json`. Nothing is invented, and nothing is sent.

## When to use it

- Every weekday morning, to see who signed up in the last 10 days and got stuck.
- Before you change your onboarding or lifecycle emails, to see which stall is most common.
- When sales asks which trials come from real companies worth a personal note.

Not for paying customers or for accounts older than the window.

## Gates

- Read-only on your analytics tool. Export only; no profile, cohort or event writes.
- No sends. `run.py`, `nudges.py`, `stall_detector.py` and `config.py` have no mail, HTTP, socket or subprocess imports, and a test fails if one appears.
- Personal inboxes (`gmail.com`, `yahoo.com`, `outlook.com`, `hotmail.com`, `icloud.com` and the rest of `FREE_MAIL`) are never queued. Your own team domains (`team_domains`) are never queued.
- Queue lines hold the company domain only, never an address. Resolve the recipient from your own user database at send time.
- An account queued or sent in the last 7 days is never queued again. At most 3 nudges per account, ever. Daily cap from config (default 25).
- Run data (exports, enrichment, queues, ledger) lives in `$TRIAL_CONCIERGE_HOME` (default `~/trial-concierge-work`), never in this folder or in git.
- A person approves each day's queue (recipients, copy and date) before anything is sent. Clean past runs never replace that approval.

## Setup

1. `mkdir -p ~/trial-concierge-work/raw && cp config.example.json ~/trial-concierge-work/config.json`
2. Edit `config.json`: product name, app URL, reply-to, signoff, team domains, setup/activity/connect paths, the first question a new user can ask with no account connected, and one ask per connectable account.

## Steps

1. **Export the data.** From your analytics tool, daily grain, signup window through today, internal and test traffic filtered out. Save into `$TRIAL_CONCIERGE_HOME/raw/`. The parser reads the Mixpanel Insights results JSON (`{"results": {"<series>": {"headers": ["breakdown", days...], "rows": [...]}}}`):

   | File | Series | Breakdown |
   |---|---|---|
   | `signed_up.txt` | `signed_up` | account id, template |
   | `activity.txt` | `session`, `connection_added`, `first_useful_result`, `activated`, `active_day` (sum of calls) | account id |
   | `toolcalls.txt` | `tool_call` | account id |
   | `conn_provider.txt` | `connection_added` | account id, provider |
   | `calls_services.txt` | `active_day` (sum of calls) | account id, services |
   | `email_domains.json` | `{account_id: domain}` | keep only the part after the @ |

   Rename the series to your own event names if they differ. Insights returns top values only, so split the date range if a result comes back near its row limit.
2. **Build the queue.** `python3 scripts/run.py queue --today YYYY-MM-DD` is a read-only preview. Add `--record` once the day is approved, so the ledger blocks repeats.
3. **Enrich the work domains.** For each queued domain, look up the company (name, staff count, revenue band, industry) and the signup's role (title, LinkedIn) with your B2B data provider, plus a quick web check. Keep enrichment in `$TRIAL_CONCIERGE_HOME/enrich/`. Tier each account S/A/B/C by fit and usage.
4. **Review.** `python3 scripts/render_preview.py YYYY-MM-DD` writes a phone-size PNG (counts by state plus up to 5 example drafts). Needs Pillow and headless Chrome.
5. **Send (your code, after approval).** Send from your own product mailer with unsubscribe and `List-Unsubscribe`, apply the `send_time_checks` in each queue line, then call `python3 scripts/run.py mark-sent --org ACCOUNT_ID --today YYYY-MM-DD`.

## Stall states

Checked in this order as of `today`. Today is a partial day.

| State | Rule | Queued |
|---|---|---|
| TOO_EARLY | signed up today | no |
| OUT_OF_WINDOW | signed up more than `window_days` ago | no |
| NEVER_CONNECTED | no session, no connection, no call | yes |
| CONNECTED_NO_CALL | a session or connection, but no call and no first useful result | yes |
| ACTIVE | a call yesterday or today | no |
| LAPSED_ESTABLISHED | 3 or more days with calls, then quiet | no |
| FIRST_CALL_THEN_SILENCE | 1 or 2 days with calls, then 2 full days with no call | yes |

## Example output

| Account domain | State | Why | Draft subject | Next step |
|---|---|---|---|---|
| initech.example | First call, then silence | 6 calls on 1 day, none since Dec 5 | Acme has gone quiet. here is the next step | ask about your HubSpot data |
| globex.example | Connected, no call | 6 sessions, no call in 3 days | you are connected, but nothing has run yet | ask your first question |
| acme.example | Never connected | signed up 4 days ago, nothing connected | nothing is connected to your Acme account yet | finish setup (about 2 minutes) |
| (gmail.com) | skipped | free-mail domain | none | none |

## Files

- `scripts/stall_detector.py`: features per account and the stall state.
- `scripts/nudges.py`: one draft per stall state, all copy from fields or config.
- `scripts/run.py`: queue, skip reasons, ledger, daily summary.
- `scripts/render_preview.py`: phone PNG preview.
- `scripts/config.py`, `config.example.json`: settings, no secrets.
- `tests/`: unit tests on synthetic fixtures (`.example` domains only). Run `python3 -m unittest discover -s trial-concierge/tests -v`.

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
