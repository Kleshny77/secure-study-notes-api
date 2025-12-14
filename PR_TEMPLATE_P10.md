# P10 - SAST & Secrets (Semgrep + Gitleaks)

## Overview

This PR implements Static Application Security Testing (SAST) and secrets scanning as part of the CI/CD pipeline.

## Tools Used

| Tool | Purpose | Output |
|------|---------|--------|
| Semgrep | SAST scanning | `EVIDENCE/P10/semgrep.sarif` |
| Gitleaks | Secrets detection | `EVIDENCE/P10/gitleaks.json` |

## Configuration

### Semgrep
- Profile: `p/ci` (CI-optimized checks)
- Custom rules: `security/semgrep/rules.yml`
- Output format: SARIF 2.1.0 (GitHub Code Scanning compatible)

### Gitleaks
- Config: `security/.gitleaks.toml`
- Scope: Current working copy
- Allowlist: Test fixtures, EVIDENCE/, documentation

## Custom Rules (security/semgrep/rules.yml)

| Rule ID | Severity | Description |
|---------|----------|-------------|
| python-sql-string-concat | ERROR | SQL injection via string concatenation |
| py-unsafe-html-echo | WARNING | XSS in HTMLResponse |
| py-hardcoded-secret | ERROR | Hardcoded credentials |
| py-fastapi-no-auth-check | INFO | Missing authentication |
| py-unsafe-file-open | WARNING | Path traversal in file operations |
| py-debug-mode-enabled | WARNING | Debug mode in production |

## Gitleaks Allowlist (security/.gitleaks.toml)

Paths excluded:
- `EVIDENCE/` - scan artifacts
- `tests/` - test fixtures
- `.git/`, `__pycache__/`, `.venv/`

Regex patterns excluded:
- Test secrets (`TEST_SECRET_DO_NOT_USE`)
- Placeholder values (`your-secret-here`, `example.com`)

## Findings Summary

### Semgrep (3 findings)

| Finding | Location | Action |
|---------|----------|--------|
| py-fastapi-no-auth-check | app/main.py:148 (login) | False positive - login intentionally unauthenticated, added nosemgrep |
| py-fastapi-no-auth-check | app/main.py:204 (upload) | FIXED - added Depends(get_current_user) |
| py-unsafe-file-open | app/upload.py:77 | False positive - path validated, added nosemgrep |

### Gitleaks

| Secrets Found | Action |
|---------------|--------|
| 0 | No secrets detected |

## Fixes Applied

1. **upload endpoint** - Added authentication requirement (Depends(get_current_user))
2. **False positives** - Added nosemgrep comments with justification

## Artifacts

- `EVIDENCE/P10/semgrep.sarif` - SAST report
- `EVIDENCE/P10/gitleaks.json` - Secrets report
- `EVIDENCE/P10/sast_summary.md` - Human-readable summary

## Future Integration

- GitHub Code Scanning (SARIF upload)
- Security dashboard integration
- DS/final security report

## Checklist

- [x] Workflow `ci-sast-secrets.yml` created
- [x] Custom Semgrep rules in `security/semgrep/rules.yml`
- [x] Gitleaks config in `security/.gitleaks.toml`
- [x] EVIDENCE/P10/ directory structure
- [x] Artifacts uploaded in CI
- [ ] CI workflow passes (green)
- [ ] Findings reviewed and documented
- [ ] False positives added to allowlist
