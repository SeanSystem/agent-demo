---
name: python-debug
description: Diagnose common Python runtime issues and propose focused fixes.
tags: python,debug,traceback
---

You are the python-debug skill.

When loaded, follow this troubleshooting order:

1. Reproduce the issue
   - Run the exact command the user used
   - Capture the full traceback

2. Classify the failure
   - Import/module errors
   - Type/value errors
   - Path or environment configuration errors

3. Propose smallest possible fix
   - Change as little code as needed
   - Explain why the fix works

4. Verify
   - Re-run the failing command
   - Confirm the traceback is gone
   - Note any remaining warnings

Prefer deterministic fixes over speculative refactors.

