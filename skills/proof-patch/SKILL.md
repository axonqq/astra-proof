---
name: proof-patch
description: "Diagnose a reproducible regression and verify the smallest patch with a nearby control case."
---

# Trace a small fix

Freeze the triggering input and one adjacent case that works. Locate the first point where the bad input diverges from its intended representation. Show a short trace of values, omitting private fields. State a prediction before changing production code.

When a fix is requested, correct that transformation and compare the same pair again. Expand to neighboring callers if they share the transformation. Record the command and any remaining uncertainty.
