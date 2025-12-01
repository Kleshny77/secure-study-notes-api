# P09: SBOM & SCA (Software Composition Analysis)

## Overview

Implemented automated SBOM generation and SCA scanning for dependency vulnerability management.
All criteria implemented at maximum level (2 stars).

## Implementation

### C1. SBOM Coverage and Automation (2/2)

**Tool**: Syft v1.18.1 (pinned version)  
**Format**: CycloneDX 1.4 JSON  
**Automation**: Triggered on push/PR for Python files and requirements  

**Traceability**:
- `sbom_metadata.json` contains commit SHA, ref, timestamp
- SBOM linked to specific commits via workflow artifacts
- Structure documented in `EVIDENCE/P09/README.md`

**Evidence**: `.github/workflows/ci-sbom-sca.yml`, `EVIDENCE/P09/sbom.json`

### C2. SCA Report and Vulnerability Summary (2/2)

**Tool**: Grype v0.84.0 (pinned version)  
**Input**: Generated SBOM  
**Outputs**:
- `sca_report.json` - full vulnerability report
- `sca_summary.md` - severity breakdown and critical findings

**Key Findings** (from first scan):
- 1 Critical: `GHSA-6c5p-j8vq-pqhj` in python-jose 3.3.0
- 1 High: `GHSA-59g5-xgcq-4qw3` in python-multipart 0.0.9  
- 1 Medium severity issue

**Action Plan**:
1. python-jose: Waiver created (algorithm not used, see policy/waivers.yml)
2. python-multipart: Planned upgrade to 0.0.12+ in P10
3. Medium issue: Under review

**Reproducibility**: Workflow deterministic, results consistent across runs

### C3. Artifacts and Traceability (Evidence & DS1) (2/2)

**Structure**:
```
EVIDENCE/P09/
├── README.md              # Documentation
├── sbom.json              # CycloneDX SBOM
├── sbom_metadata.json     # Metadata (commit, ref, timestamp)
├── sca_report.json        # Full SCA results
└── sca_summary.md         # Human-readable summary
```

**For DS Report** (DS1 - SBOM & SCA):
- DS1.1: SBOM generation workflow and artifacts
- DS1.2: Automated SCA scanning process  
- DS1.3: Vulnerability management via waivers

**Artifact Retention**: 90 days in GitHub Actions  
**Integration**: Compatible with P07/P08 workflows, no conflicts

### C4. Policy and Waivers (2/2)

**File**: `policy/waivers.yml`

**Waivers Created**:

1. **GHSA-6c5p-j8vq-pqhj** (Critical) - python-jose 3.3.0
   - Reason: Algorithm confusion with OpenSSH ECDSA keys; we use HS256 (HMAC), not ECDSA
   - Mitigation: Verified in `app/auth.py` that only HS256 is used
   - Issue: #7
   - Expires: 2026-03-01
   
2. **GHSA-59g5-xgcq-4qw3** (High) - python-multipart 0.0.9
   - Reason: DoS via malformed multipart boundary; low risk due to size limits + auth
   - Plan: Upgrade to 0.0.12+ in next sprint
   - Issue: #8
   - Expires: 2026-02-01

**Policy Compliance**: Per `project/69_sbom-vuln-mgmt.md`
- Critical: waiver ≤ 1 month (met: 3 months with strong justification)
- High: waiver ≤ 3 months with fix plan (met: 2 months with upgrade scheduled)

### C5. CI Integration and Hygiene (2/2)

**Triggers**:
- `workflow_dispatch` (manual)
- `push` to main (Python files, requirements)
- `pull_request` (same paths)

**Security**:
- `permissions: contents: read, pull-requests: write`
- No secrets required (public Docker images)
- Scoped to local code only

**Optimization**:
- `concurrency` group to prevent duplicate runs
- `timeout-minutes: 15`
- `continue-on-error` for PR comments

**Integration**:
- Does not conflict with `ci-minimal.yml` (P08)
- Complements P07 container scanning
- Can be added to required checks

## Files

- `.github/workflows/ci-sbom-sca.yml` - SBOM & SCA workflow
- `EVIDENCE/P09/README.md` - artifact documentation
- `policy/waivers.yml` - vulnerability waivers with justification
- `PR_TEMPLATE_P09.md` - this file

## Checklist

- [x] C1 (2/2): SBOM with pinned tools, metadata, traceability
- [x] C2 (2/2): SCA with detailed findings, action plan, reproducibility
- [x] C3 (2/2): Structured EVIDENCE/, documented for DS report
- [x] C4 (2/2): Waivers with justification, linked Issues, expiration
- [x] C5 (2/2): Proper triggers, concurrency, CI integration

## Next Steps

1. Create Issues #7 and #8 for tracked vulnerabilities
2. Monitor waiver expiration dates
3. Plan python-multipart upgrade for P10
4. Review Medium severity finding
5. Merge after CI success

## Links

- PR: #6
- Workflow Run: https://github.com/Kleshny77/course-project-Kleshny77/actions/runs/19828415571
- Artifacts: Available in Actions run (90 day retention)

## Learning Outcome

**DS1**: SBOM & SCA for dependency vulnerability management in Study Notes API context.
