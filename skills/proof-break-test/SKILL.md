---
name: proof-break-test
description: "Check whether a passing test would catch a plausible wrong result using an isolated negative control."
---

# Test the test

Identify the customer-visible invariant. Choose one plausible defect that preserves the superficial signal the test already checks, such as a valid file containing the wrong image.

Use a disposable copy or an in-memory fixture. Change exactly one behavior and run the same assertion against both cases. A missing dependency or setup crash is inconclusive. Require a failure that points to the altered behavior. If both pass, strengthen the observable assertion in the requested scope and repeat.

Return a two-row result with the observed values. Never commit the intentionally broken copy.
