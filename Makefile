setup:
	cp security/pre-commit-hook.sh .git/hooks/pre-commit
	chmod +x .git/hooks/pre-commit
	@echo "✅ Pre-commit hook installed"

pre-commit: setup

test:
	python3 tests/test_repo_contract.py

sanitize:
	python3 scripts/sanitize_check.py

sanitize-fix:
	python3 scripts/sanitize_check.py --fix

sanitize-audit:
	python3 scripts/sanitize_check.py --audit

sanitize-hook:
	cp scripts/pre-commit-sanitize.sh .git/hooks/pre-commit
	chmod +x .git/hooks/pre-commit
	@echo "✅ Sanitize + Gateway nudge pre-commit hook installed"
