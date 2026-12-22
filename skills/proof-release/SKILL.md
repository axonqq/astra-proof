---
name: proof-release
description: "Verify a release from its intended distribution artifact in an isolated new environment."
---

# Rehearse a clean install

Use a new temporary directory and a clean configuration root. Obtain the actual package or a read-only copy of the proposed release. Follow the documented entry path. Record prerequisites explicitly and keep existing user settings untouched.

Run a representative task and inspect its output. Retry the install, simulate a local edit and test removal in the fixture. Compare the final state with the original. Limit claims to the tested platform, version and distribution path. Publishing requires its own authorization.
