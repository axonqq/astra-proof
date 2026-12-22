# Six ways to check what Codex ships

Start with the artifact somebody will actually use. The first exercise runs in this repository. The others are prompts for projects with the corresponding feature. Adapt the file paths and use disposable local data.

## 1. Two orders, one ID

Run `python3 proof.py demo --out evidence`. Open `evidence/before.txt`. Find the failed assertion, then open the source line directly above it.

Use $proof-export to trace 00731 through both branches of examples/orders.py. Add 731 as a control. Read each CSV field as text and show both recovered values side by side. Keep the fixture unchanged.

| Input | Numeric write | Text write |
| --- | --- | --- |
| `00731` | `731` | `00731` |
| `731` | `731` | `731` |

A count of two rows would pass in both cases. Counting distinct recovered IDs catches the collision. You can check both branches directly from the repository root.

```sh
python3 -c 'from examples.orders import round_trip; print([[round_trip(i, fixed) for i in ("00731", "731")] for fixed in (False, True)])'
```

## 2. A download that shows the wrong month

A January statement and a February statement can both be valid PDFs. That makes a file-size assertion a poor way to catch a stale download.

Use $proof-break-test on the statement export. Seed two statements with different invoice IDs and identical totals. Download February through the normal UI. Extract the invoice ID from the saved PDF. In a disposable copy, return the January file under the February filename. Show which assertion fails.

Keep the filename and HTTP status identical in both runs. If your test still passes, it may only check the download button.

## 3. A payment went through and the tab timed out

Use a fake payment provider and a temporary database. Disconnect any real payment integration before running the exercise.

Use $proof-retry to let the fake provider accept one charge, then drop the response. Replay the same checkout with the same idempotency key. Compare the order ID, the persisted charge count and the number of receipts. Finally make a separate purchase for the same amount with a new key.

A retry should preserve the first order. The second intentional purchase should still work. Counting network requests alone misses both mistakes.

## 4. The last seat sells twice

Start with one seat and two separate customers. A slow test that sends the second request after the first commit can pass while production oversells.

Use $proof-race to run two independent bookings against a temporary store. Pause both after the availability check, then release them together. Put a short timeout on the barrier. If the store serializes the reads, show where the second request waits. Compare both responses with the committed reservation count.

Inspect the database even if one response says sold out. A displayed error can hide a second write.

## 5. A shipping label loses its last digit

Use $proof-layout on the shipping label preview with a long U.S. street address, an apartment number and a ZIP+4 code. Check it at 320 CSS pixels and 200% text size. Then use $proof-export to open the saved label at its actual print dimensions. Compare the unit number and all nine ZIP digits.

Check the exported page boundaries. A responsive preview can hide clipping in the print stylesheet. If a browser or PDF reader is unavailable, name the untested step.

## 6. The release only works on the author's machine

Use $proof-release on a fresh checkout of the exact revision in the release notes. Follow the first three README commands from a new directory without loading my existing project settings. Record the first command that needs an undocumented file or dependency. Run a second time with the output directory already present and report what changed.

For this repository, the second `demo --out evidence` should stop before overwriting the first report. Check that the original file still opens.

## When a second opinion helps

If you installed the optional agents, ask for a second pass only on a question you can test.

Have proof-repro isolate the smallest failing case. Give proof-counterexample just the intended behavior and the proposed check. Ask it to construct a wrong result that would slip through. Let proof-fix change the implementation once the failure is reproducible. Ask proof-inspect to reopen the output and proof-review to check the final diff. Use one writer and keep each report to one observation and one file or command.

[Browse all 48 prompts](PROMPTS.md) · [Pick a skill](SKILLS.md) · [Return to setup](README.md)
