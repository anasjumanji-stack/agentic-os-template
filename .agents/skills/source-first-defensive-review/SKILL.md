---
name: source-first-defensive-review
description: Review authorized source changes for defensive improvements without probing live systems or writing exploits.
---
# Source First Defensive Review

Method reference: [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill). This is an original checklist; no upstream code is included.

1. Define authorized files, trust boundaries and protected data. Review source and settings read-only first.
2. Write file-and-line evidence, impact, confidence, and the smallest defensive fix. Use benign unit tests for the control, not attack payloads.
3. Do not generate an exploit, perform intrusion, fuzz a live target, or publish unrepaired private findings.

Output: prioritized defensive findings and a regression-test plan.
