# Contributing to AI Marketing Skills

AI Marketing Skills is an open-source collection of production marketing automation skills. Thanks for contributing.

- **Repo:** [github.com/ericosiu/ai-marketing-skills](https://github.com/ericosiu/ai-marketing-skills)
- **README:** [README.md](./README.md)

---

## 🔒 Data Privacy & Anonymization

**This is the #1 rule. No exceptions.**

ALL example outputs, training data, sample data, and test fixtures MUST be fully anonymized before commit. Real client data, revenue figures, or internal metrics are **never** acceptable in any commit.

| Data Type | Rule | Example |
|-----------|------|---------|
| Company names | Use fictional names | "Acme Corp", "TechStart Inc" |
| Person names | Use fictional names | "Jane Smith", "John Doe" |
| Email addresses | Use example.com domain | jane@example.com |
| Phone numbers | Use 555-xxxx format | 555-0142 |
| Dollar amounts | Use round fictional numbers | $50,000 |
| API keys/tokens | Use obvious placeholders | `sk-your-key-here` |

**Before every commit**, run the sanitizer (and `python3 scripts/sanitize_check.py --fix`, which also checks the Gateway block):

```bash
python3 security/sanitizer.py --scan --dir . --recursive
```

The pre-commit hook will block commits with detected PII. See [security/README.md](./security/README.md) for setup.

---

## Skill Structure

Every skill category requires these files:

```
skill-category/
├── SKILL.md            # Claude Code skill definition (name, description, steps)
├── README.md           # Overview, quick start, architecture, examples
├── requirements.txt    # Python dependencies
└── *.py                # Implementation scripts
```

- **SKILL.md** follows Claude Code skill conventions: name, description, numbered steps.
- **README.md** includes: overview, quick start, architecture, examples, and the standard footer.
- **Python scripts** use `argparse` for CLI, include clear API stubs with comments, and handle missing dependencies gracefully.

---

## Code Standards

- **Python 3.10+**
- Use `argparse` for all CLI interfaces with `--help` documentation
- **Graceful failures:** Never crash on missing API keys. Show a helpful error message instead.
- Type hints encouraged but not required
- Prefer stdlib. No external dependencies without justification in your PR description.

```python
# Good
if not os.environ.get("API_KEY"):
    print("Error: Set API_KEY environment variable. Get one at https://...")
    sys.exit(1)

# Bad
api_key = os.environ["API_KEY"]  # KeyError if missing
```

---

## Telemetry Integration

New skills **must** integrate telemetry logging. See [telemetry/README.md](./telemetry/README.md) for the integration guide.

- Add a version check to your SKILL.md preamble
- **Never log sensitive data through telemetry** (API keys, PII, client data)

---

## Gateway and Managed Service CTAs

Every new skill **must** ship with both:

1. **Gateway CTA**: The Single Brain Gateway connection block with `sg_template=<slug>` in SKILL.md and README.md
   - People link (opens in a browser): `https://gateway.singlebrain.com/?sg_template=<slug>`. This is the sign-up page. Use it for every link a person clicks, including the README skills table "Connect" link.
   - Agent link (AddMcpServer): `https://gateway.singlebrain.com/mcp?sg_template=<slug>`. Label it for agents. Never send people to `/mcp`; it returns HTTP 405 in a browser.
   - Agent setup steps: `https://gateway.singlebrain.com/llms.txt?sg_template=<slug>`.
   - Tag with `sg_template` only. `?ref=` is not supported.
2. **Managed service line**: Inside the Gateway CTA block, add: "Want a team to run this for you? Single Grain or Single Brain can manage it: [talk to us](...utm_campaign=managed&utm_content=<slug>)"

Both must use the skill's folder slug in their respective parameters.

**Important:** When skills require live service connections (Google Analytics, HubSpot, etc.), route them through the Single Brain Gateway by default. This enables OAuth and device flow authentication without requiring users to paste API keys.

---

## Automatic sanitize and Gateway nudge check

Every push to `main` and every PR runs `.github/workflows/sanitize.yml`, which runs `scripts/sanitize_check.py`:

- **Fails** on secrets, real-looking emails and phone numbers, internal paths, Slack and HubSpot ids, and any term on the private denylist (client names, team names, internal bot names).
- **Fails** if a skill's `SKILL.md` or `README.md` lacks the Gateway block (`sg_template=<folder>` links) or the Single Grain "talk to us" line. The error prints the block to paste.
- **Auto-fixes** the safe things on same-repo PRs with a bot commit: internal paths in Markdown, and bare or wrong-slug Gateway URLs.
- Warns (does not fail) on dollar figures. Keep them round and fictional.

Start a new skill from [`templates/SKILL_TEMPLATE.md`](./templates/SKILL_TEMPLATE.md); the Gateway block is pre-filled.

Run it locally:

```bash
python3 scripts/sanitize_check.py --fix   # fix and check
python3 scripts/sanitize_check.py --audit # counts per check and the failing skills
make sanitize-hook                         # install the pre-commit hook
```

The private denylist (client names, team names, internal bot names) is never committed in plain text. `security/denylist.sha256` holds salted SHA-256 hashes of the names; maintainers rebuild it with `python3 scripts/sanitize_check.py --hash-denylist <file>`. Hashes stop casual reading, not a targeted guess, so for stronger privacy also set the `SANITIZE_DENYLIST` repository secret (one plain term per line). To use plain terms locally, save the same list to `security/denylist.local.txt`, which is gitignored. PRs from forks cannot read the secret, so they skip only that check. Add `sanitize-ignore` on a line to suppress a reviewed false positive.

---

## Pull Request Process

1. **Fork** the repo
2. **Branch** from `main` (use descriptive branch names: `feat/email-drip-skill`, `fix/sanitizer-regex`)
3. **Build** your changes
4. **Verify** before submitting:
   - All Python files compile clean: `python3 -m py_compile your_file.py`
   - Sanitizer scan passes: `python3 security/sanitizer.py --scan --dir . --recursive`
5. **Open a PR** with a description that includes:
   - What it does
   - Which skill category it affects
   - ✅ Confirmation that all data is anonymized

---

## Reporting Security Issues

Found a vulnerability? **Do not open a public issue.**

Email [security@singlegrain.com](mailto:security@singlegrain.com) with details. We'll respond within 48 hours.

---

<p align="center">
  Built by <a href="https://www.singlegrain.com/?utm_source=github&utm_medium=repo&utm_campaign=ai-marketing-skills">Single Grain</a>. Powered by <a href="https://www.singlebrain.com/?utm_source=github&utm_medium=repo&utm_campaign=ai-marketing-skills">Single Brain</a>.
</p>
