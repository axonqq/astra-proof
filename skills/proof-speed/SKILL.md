---
name: proof-speed
description: "Compare latency, output size or resource use on equivalent local work before and after a proposed optimization."
---

# Measure a performance change

Define the measurement, units, fixture and equivalence check first. Check that the faster path still produces the intended result. Distinguish less text from fewer model tokens, lower invoices and shorter wall time.

For timings, separate cold starts from warmed runs. Interleave variants, preserve individual samples and report the median plus spread. For deterministic counts, show the raw inputs and formula. Disclose cache state, sample size and any missing controls. Do not extrapolate a toy fixture to other workloads.
