---
name: proof-reconcile
description: "Compare source records with an export while accounting for missing, duplicated, changed and reordered entries."
---

# Reconcile an export

Establish the real identifier and its type. Keep string IDs intact, including leading zeros and large digits. Express money in the same currency and exact minor units. Compare multisets of complete records first, retaining multiplicity.

For unmatched records, group by ID. Pair changed values only when the match is unambiguous. Show unresolved duplicates separately. Check a shuffled equivalent input and a substitution that preserves the grand total. Report source, export and unmatched counts with one redacted example per category.
