# Astra Proof

Give GPT-6.3 Astra the 12 lines that explain a failed test. Keep the full log on your machine.

[16 Codex skills](SKILLS.md) · [48 prompts](PROMPTS.md) · [5 custom agents](agents/) · [6 worked examples](PLAYBOOK.md) · [3 optional profiles](profiles/)

## Try it in one minute

```sh
git clone https://github.com/axonqq/astra-proof.git
cd astra-proof
python3 proof.py demo --out evidence
```

Open `evidence/report.html` and switch between the two runs. Use a new directory each time, or leave off `--out evidence` to keep everything temporary. The demo runs offline with Python 3.11+ and its standard library. No API key, account or package install required.

[![A local test report showing 1,018 lines reduced to 12 with the assertion that 731 differs from 00731.](assets/demo.png)](examples/orders.py)

The exporter turns a string into an integer. A thousand ordinary order IDs survive the round trip. Order `00731` comes back as `731`. If another customer has order `731`, those two records now share an ID.

The [fixture](examples/orders.py) runs the same 1,001 checks against two implementations. The second keeps the ID as text. The demo exits successfully only if it can reproduce the original failure, retain the key evidence and get a clean second run. It doesn't ask a model to fix anything.

## Try it on your own tests

From your project directory, point to your copy of `proof.py`. For example, if the two projects are siblings, run one of these commands.

```sh
python3 ../astra-proof/proof.py brief build.log
python3 ../astra-proof/proof.py run --save first-run.log -- python3 -m unittest discover -s tests -v
python3 ../astra-proof/proof.py run --lines 20 -- npm test
```

- `brief` reads a file or stdin. A saved log can't prove the process exit code, so it says `exit unknown`.
- `run` executes the arguments after `--`, combines stdout and stderr, and returns the command's exit status. Only run commands you trust. `--save` requires a new file.
- Both accept `--lines 6` through `--lines 100`, counting the header, or `--json` for structured output. The default budget is 12 lines.

The reader looks for common failure markers, nearby lines and the final status. It numbers the selected lines so you can reopen the right part of the full log. Long lines are shortened. An unusual error or a second failure can fall outside the excerpt. Review the original before ruling anything out.

The excerpt masks a few common credential fields. Raw files keep everything, including any secrets. Keep logs out of version control and check excerpts before sharing them.

## Give Codex one job

Paste this into Codex with the demo files available in the workspace.

Find the first point where orders 00731 and 731 become indistinguishable. Read evidence/before.txt first. If you need the full log, open only the lines around the failure. Show the value before the CSV write and after reading it back. Check evidence/after.log for the same test by name. Tell me if the test passed, failed or never ran.

For more examples, see the [prompt collection](PROMPTS.md) and [my Astra article on X](https://x.com/axonqq/status/2134755003508351280).

## Install in just one project

Start from the Astra Proof checkout. Replace `../my-app` with an existing project. Preview the paths first.

```sh
python3 proof.py install ../my-app --only proof-log proof-export
python3 proof.py install ../my-app --only proof-log proof-export --apply
```

Start a new Codex session in that project. Try `$proof-log` on a local failure or `$proof-export` on a file someone will actually open. For all 16 skills and the five optional agent roles, use the following command.

```sh
python3 proof.py install ../my-app --agents --apply
```

| Path inside your project | What goes there |
| --- | --- |
| `.agents/skills/proof-*/` | Selected skills and the standalone log reader |
| `.codex/agents/proof-*.toml` | Optional repro, counterexample, fix, inspection and review roles |
| `.agents/astra-proof.json` | Receipt with the installed file paths and their hashes |

The installer leaves `AGENTS.md` and your home configuration alone. It refuses to claim an existing file, even one with identical contents. Keep the receipt and use the same release to remove the pack. Save any local edits separately before restoring the installed versions.

```sh
python3 proof.py remove ../my-app
python3 proof.py remove ../my-app --apply
```

Removal stops on a changed file or an unrecognized receipt. It leaves unrelated files in place. If you share a checkout, agree on whether to commit the installed files and receipt together.

### Other ways to use the pack

If you use Codex plugins, you can install the skills through the local marketplace instead of copying them into a project. Run these commands from this checkout. This installs the plugin in your Codex environment. It does not install the optional agents or profiles.

```sh
codex plugin marketplace add "$PWD"
codex plugin add astra-proof@axonqq
```

For a CLI profile, review [the three files](profiles/) and copy just the one you want into `$CODEX_HOME` (usually `~/.codex`). Keep its filename and check that no file there already has that name. Start with `codex -p proof-daily`, `codex -p proof-deep` or `codex -p proof-review`. These presets request `gpt-6.3-astra` and require access to that model. The review preset requests a read-only sandbox. The skills can also run with your existing model settings.

## Check the numbers

```sh
python3 -m unittest discover -s tests -v
python3 proof.py demo --out audit
wc -l audit/before.log audit/before.txt
```

The screenshot shows one Python 3.12 run. The two counts measure log lines. They tell you nothing about a model's speed, token use, bill or accuracy. The report includes the byte counts and exit codes so you can check your own run.

Independent project by [axonqq](https://github.com/axonqq). For the underlying Codex features, see the official guides to [skills](https://learn.chatgpt.com/docs/build-skills), [subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [profiles](https://learn.chatgpt.com/docs/config-file/config-advanced) and [Astra](https://learn.chatgpt.com/docs/whats-new/gpt-63-astra).
