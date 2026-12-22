---
name: proof-export
description: "Check the file a user actually receives after a download, conversion or export."
---

# Open the exported file

Use a known fixture with one unmistakable marker. Trigger the actual export via the intended route. Capture the new download in a fresh directory, then open it with an independent reader. Check file signature, dimensions or schema, and a content value tied to the selected variant.

Compare with a deliberately different reference. A byte diff is useful for deterministic writers. For lossy formats, compare decoded content with a stated tolerance. Report where the artifact came from and what a consumer observed.
