# Scoring and the draft gate

All formulas live in `scripts/snapshot_core.py` and are covered by `tests/`.

## AI visibility gap (0-100)

```
AIVisibilityGap = min(100,
    (MissingAnswers / OkAnswers) * 60
  + max(0, (0.20 - OwnCitationShare) / 0.20) * 25
  + 15 if (StaleExec or a competitor took the slot in an answer that skipped the brand) else 0)
```

## Ad-volume gap (0-100)

Live ads per brand = Meta active (matched) + Google unique creatives shown in the last 7 days + LinkedIn (matched).

```
ProspectSOV        = ProspectLive / (ProspectLive + sum(Top3CompetitorLive))
CompetitorMultiple = max(Top3CompetitorLive) / max(1, ProspectLive)
AdVolumeGap        = min(100, (1 - ProspectSOV) * 70 + min(30, CompetitorMultiple * 15))
```

If all 4 brands have 0 ads, the ad gap is n/a and the combined score is the AI gap alone; the note drops the ad lead-in.

## Combined

`CombinedGapScore = round(0.5 * AIVisibilityGap + 0.5 * AdVolumeGap)`

## Draft gate

Draft the founder note only if ALL of: the CRM hook did not skip the domain, at least 8 of 10 AI calls returned, and ANY of:
- CombinedGapScore >= 50
- brand missing from 2+ unbranded buyer prompts
- own-domain citations under 20%
- a competitor took the slot in an answer that skipped the brand
- stale exec info
- top competitor runs >= 2x the ads AND has >= 10 live ads

Otherwise status is `crm_gate_blocked`, `retry_needed` or `no_gap` and nothing is drafted.

## Matching rules (why counts are trustworthy)

- **Meta:** keep a row only if the page name equals the brand (suffixes like LLP/Inc dropped) or a link in the ad points at the brand's domain. Everything else is a name collision.
- **Google:** count unique `creativeId`s, not Google's rough estimate. Max 5 pages; if it stops early the count is a floor.
- **LinkedIn:** keyword search, so count only ads whose advertiser equals the brand.
- A failed lookup shows "unverified" and adds 0; it is never estimated.
