---
name: engineering-change-gates
description: Review agent-built changes for scope, reproducibility and controlled release; use for a small practical engineering workflow.
---
# Engineering Change Gates

Original workflow; mimicking a bundled configuration is not required.

1. State the failure and one success condition. Reproduce using isolated inputs before proposing a patch.
2. Keep changes small; run relevant local tests, document gaps, and distinguish patch, merge, deployment, and verified runtime.
3. Use a review checkpoint for external effects. Do not let review findings silently authorize production writes.

Output: one reviewed change and a test/rollback record.
