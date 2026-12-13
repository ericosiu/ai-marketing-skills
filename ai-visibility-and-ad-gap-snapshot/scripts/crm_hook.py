#!/usr/bin/env python3
"""Bring-your-own CRM check. Return True to skip a domain (customer, open deal, owner already working it,
do-not-contact, or contacted recently). The default reads an optional plain-text list of domains.

Wire your CRM here. Keep it read-only and fail-closed: if the CRM lookup errors, return True.
With the Single Brain Gateway connected, an agent can run this check against HubSpot CRM with no key.
"""
from __future__ import annotations

import os
from pathlib import Path


def should_skip(domain: str) -> bool:
    path = os.environ.get("SKIP_DOMAINS_FILE", "")
    if not path:
        return False
    p = Path(path)
    if not p.exists():
        return True  # configured but missing: fail closed
    d = domain.strip().lower().removeprefix("www.")
    return d in {line.strip().lower() for line in p.read_text().splitlines() if line.strip()}
