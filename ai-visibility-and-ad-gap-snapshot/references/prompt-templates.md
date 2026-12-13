# Buyer prompt rubric (5 prompts x 2 engines)

The prompts are built in `scripts/snapshot_core.py` (`buyer_prompts`). Change them there, not here; this page explains why they look the way they do.

| id | kind | prompt | what it tests |
|---|---|---|---|
| p1_best | unbranded | What are the best {category} providers in {market}? Give a shortlist with one line on each. | Is the brand on the default shortlist? |
| p2_hire | unbranded | I need to hire a {category} firm in {market}. Who should I talk to first, and why? | Buying-intent phrasing |
| p3_compare | unbranded | Compare the top 5 {category} options in {market} on strengths, price level and who each is best for. | Comparison answers name more rivals |
| p4_problem | unbranded | Which {category} companies in {market} are known for the strongest results? Cite sources. | Forces citations, shows whose pages win |
| p5_brand | branded | What do you know about {company} ({domain}) for {category}? Who leads it, and what are the top alternatives? | Stale leaders/roles, own-page citation share |

- Engines: ChatGPT (OpenAI Responses API with web search) and Perplexity (Sonar API).
- **Category and market are the buyer's words**, broad enough that a buyer would type them. Too narrow ("the #1 term the firm already ranks for") hides the gap.
- A run is one answer per engine per prompt. Say so in every snapshot (method note is printed automatically).
- "Named" = company name or domain stem appears in the answer text, or the domain is cited.
- Check p5 by eye for outdated leaders or roles; if found, rerun with `--stale-exec` (adds 15 points and a fix).
