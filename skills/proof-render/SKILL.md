---
name: proof-render
description: "Check a controlled visual change, its physical consequences and what should remain fixed."
---

# Verify a visual edit

Freeze camera, lighting, exposure, seed and output size. Render the baseline twice to estimate noise. Mark a target region, an indirect consequence and a control region. For a moving subject, include an empty frame after it leaves.

Compare decoded frames before compression at matching timestamps. Separate genuine changes from renderer noise. Reverse the edited setting and compare with the baseline again. Explain any residual difference before claiming reversibility.
