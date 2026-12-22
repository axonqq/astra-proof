# 48 prompts for Codex

Pick a prompt that fits your task. Replace the sample filenames and details with your own. The names beginning with `$` call the installed skills. You can also paste the request after the name into a chat.

## Read a failing run

[Read the skill](skills/proof-log/SKILL.md)

### 01

Use $proof-log on build.log. Give me the first failing assertion and the nearest source line I can open. Explain which errors look downstream.

### 02

Use $proof-log to run the local test command. Keep the excerpt under 12 lines. Tell me the process exit code and which single test to rerun.

### 03

Use $proof-log on before.log and after.log. Did the failure disappear because the case passed, or did the runner skip it? Show the evidence.

## Define a finish line

[Read the skill](skills/proof-brief/SKILL.md)

### 04

Use $proof-brief on this feature request. Show one realistic input, the output I should see, and the easiest way a broken version could appear to work.

### 05

Use $proof-brief before fixing mobile search. Define the first tap, the last tap and what should survive a refresh. Preserve desktop behavior.

### 06

Use $proof-brief to scope an import job. Make success measurable after reopening the saved file. List any work that still needs a decision.

## Audit project instructions

[Read the skill](skills/proof-trim-rules/SKILL.md)

### 07

Use $proof-trim-rules to find commands in our project instructions that no longer exist. Give me the closest working command and its evidence.

### 08

Use $proof-trim-rules for the frontend folder. Show what a session there inherits and which rule applies when two files disagree.

### 09

Use $proof-trim-rules on our release checks. Which expensive steps can wait until export? Keep every check needed before publishing.

## Resume a long task

[Read the skill](skills/proof-resume/SKILL.md)

### 10

Use $proof-resume on this unfinished branch. Identify the first missing acceptance check and run only what is needed to establish the current state.

### 11

Use $proof-resume to continue this migration in a local fixture. Compare the last checkpoint with the actual schema before applying another step.

### 12

Use $proof-resume to hand off this bug. Include a small reproduction, the last observed result and one explanation the evidence ruled out.

## Test the test

[Read the skill](skills/proof-break-test/SKILL.md)

### 13

Use $proof-break-test on the download test. Keep the correct file name and format, swap the contents in a temporary fixture, and show which assertion noticed.

### 14

Use $proof-break-test on the coupon feature. In a copy, ignore the coupon. Check both the discounted state and the restored cart.

### 15

Use $proof-break-test on the search ranking test. Return the right items in the wrong order. Show the first rank where the assertion fails.

## Trace a small fix

[Read the skill](skills/proof-patch/SKILL.md)

### 16

Use $proof-patch to trace why a leading zero disappears between the import screen and the exported CSV. Keep ordinary IDs working.

### 17

Use $proof-patch on the reset button. Find the first place the saved state changes after sorting, then check reset in two views.

### 18

Use $proof-patch to diagnose why free shipping becomes $9. Compare zero, an omitted value and a positive fee. Show where the values diverge.

## Measure a performance change

[Read the skill](skills/proof-speed/SKILL.md)

### 19

Use $proof-speed on the two search implementations. Verify the same ranked IDs first, then compare warm latency on one fixed query list.

### 20

Use $proof-speed to compare full test output and the excerpt. Count bytes and lines separately. Confirm the original failing ID is still visible.

### 21

Use $proof-speed on the animation preview. Compare three stills with the full render and explain which motion defects the stills cannot reveal.

## Open the exported file

[Read the skill](skills/proof-export/SKILL.md)

### 22

Use $proof-export to download the second product photo. Decode the file and show that it matches the selected finish better than the first one.

### 23

Use $proof-export to save an invoice PDF. Extract the page count, invoice ID and total with a second reader. Flag text clipped off the page.

### 24

Use $proof-export on the CSV download. Include a comma, a line break and a non-English product name. Reopen the result and count the records.

## Reconcile an export

[Read the skill](skills/proof-reconcile/SKILL.md)

### 25

Use $proof-reconcile on these two CSVs. Preserve order IDs as text and compare amounts in cents. Explain exactly why a matching grand total can hide a missing row.

### 26

Use $proof-reconcile to compare a source with a shuffled copy. Confirm order alone does not affect the result. Then swap two unequal prices.

### 27

Use $proof-reconcile on this invoice import. Keep repeated line items and distinguish an extra copy from a price change.

## Replay an interrupted checkout

[Read the skill](skills/proof-retry/SKILL.md)

### 28

Use $proof-retry in the local checkout fixture. Drop the response after a successful save, retry with the same ID and compare both receipts.

### 29

Use $proof-retry with a fake email queue. Interrupt between saving the order and enqueuing the receipt. Count records and jobs after the retry.

### 30

Use $proof-retry to send the same event twice and a second customer once. Both customers buy the same item. Show the orders by request ID.

## Reproduce a race

[Read the skill](skills/proof-race/SKILL.md)

### 31

Use $proof-race for the last pickup slot in a local test. Arrange two concurrent requests. Check the losing cart and the final number of bookings.

### 32

Use $proof-race on a disposable database. Let two workers inspect the same missing ID before inserting it. Show the timeline and final records.

### 33

Use $proof-race to overlap two saves to one draft. Record each revision and verify that the stale editor gets a recoverable conflict.

## Remove one capability

[Read the skill](skills/proof-fallback/SKILL.md)

### 34

Use $proof-fallback to disable WebGL 2 for one test session. Can a customer still compare saved photos and download one?

### 35

Use $proof-fallback to block the thumbnail service locally. Verify that product names, keyboard navigation and cart actions still work.

### 36

Use $proof-fallback on the editor. Go offline after typing a paragraph. Reconnect and verify the saved content and revision.

## Stress a screen

[Read the skill](skills/proof-layout/SKILL.md)

### 37

Use $proof-layout on the sign-up form at 320 and 390 CSS pixels. Show the first validation error with a keyboard open if available.

### 38

Use $proof-layout on the pricing page with 200% text and a long plan name. Can I still compare totals and select the right plan?

### 39

Use $proof-layout on this search screen. Try no results and a network error, then retry using only the keyboard.

## Review motion in context

[Read the skill](skills/proof-motion/SKILL.md)

### 40

Use $proof-motion on the bike shot. Follow the point where the shoe meets the pedal before, during and after the close-up.

### 41

Use $proof-motion to inspect the loop seam. Compare the last two frames, the wrap and the next two frames. Identify duplicated or missing motion.

### 42

Use $proof-motion on the title reveal. Compare the first readable frame with the waveform peak. Leave playback muted.

## Verify a visual edit

[Read the skill](skills/proof-render/SKILL.md)

### 43

Use $proof-render on a red streetcar turning blue. Compare the body, the reflection on the wet road and an untouched building in the same frame.

### 44

Use $proof-render to change only the roughness of a brass shade. Restore the first value and check whether the original highlight returns.

### 45

Use $proof-render to inspect a product recolor. Show a close-up of the edge, a reflected highlight and a neutral background patch.

## Rehearse a clean install

[Read the skill](skills/proof-release/SKILL.md)

### 46

Use $proof-release on the proposed source archive. Follow the README in a clean folder and report the first missing step.

### 47

Use $proof-release to install twice in a temporary project. Make one user edit, then check that removal preserves it and leaves unrelated files intact.

### 48

Use $proof-release to compare the packaged CLI with the working tree. Verify the same sample output, exit code and offline behavior.
