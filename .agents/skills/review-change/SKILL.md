---
name: review-change
description: Review a code change diff for defects, regressions, and missing tests without modifying any files.
---

# review-change

Review a code change for defects and missing tests. **This skill never edits files** — it only reports.

## Steps

1. Inspect the diff (`git diff` or `git diff <base>...HEAD`) and `git status`.
2. Check changed files for:
   - correctness and type consistency
   - authorization, credential safety, and sandbox/network boundaries
   - edge cases and error handling
   - missing or stale unit/integration tests
3. Split findings into **must-fix** and **optional**. For each must-fix, state the root cause first and propose the smallest safe fix.
4. Report in markdown with clickable file references. If clean, state so explicitly.
