"""Astra Proof • a project-local Codex pack and a test log reader."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "skills" / "proof-log" / "scripts"))
import brief
import setup_pack
from make_report import write_report


def demo(out):
    def execute(dest):
        result = {}
        for variant in ("before", "after"):
            # Keep source tracebacks consistent across Python releases.
            command = [sys.executable, "-B", "-X", "no_debug_ranges", str(ROOT / "examples" / "orders.py")]
            if variant == "after":
                command.append("--fixed")
            raw = dest / (variant + ".log")
            report = brief.capture(command, save_path=raw)
            for entry in report["excerpt"]:
                entry["text"] = entry["text"].replace(str(ROOT / "examples" / "orders.py"), "examples/orders.py")
            excerpt = brief.render(report)
            (dest / (variant + ".txt")).write_text(excerpt + "\n", encoding="utf-8")
            report["output_lines"] = len(excerpt.splitlines())
            report["output_bytes"] = len((excerpt + "\n").encode())
            result[variant] = report
        a, b = result["before"], result["after"]
        log = (dest / "before.log").read_bytes()
        fixed = (dest / "after.log").read_bytes()
        ok = (a["exit_code"] == 1 and b["exit_code"] == 0
              and b"FAILED (failures=1)" in log and b"Ran 1001 tests" in log
              and b"Ran 1001 tests" in fixed and fixed.strip().endswith(b"OK")
              and all(term in brief.render(a) for term in ("test_leading_zeros", "00731", "731")))
        result["verified"] = ok
        (dest / "report.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        if out:
            write_report(dest, result, brief.render)
        print(brief.render(a))
        print(f"\nBefore: {a['input_lines']:,} log lines to {a['output_lines']} lines including the header.")
        if ok:
            print("After: 1,001 checks passed. Order 00731 kept its leading zeros.")
        else:
            print("Unexpected result. Inspect the logs with demo --out NEW_DIRECTORY.", file=sys.stderr)
        if out:
            print("Open", dest / "report.html")
        return 0 if ok else 1

    if out:
        out.mkdir(mode=0o700, parents=False, exist_ok=False)
        return execute(out)
    with tempfile.TemporaryDirectory(prefix="astra-proof-") as work:
        return execute(Path(work))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="action", required=True)
    brief.add_commands(sub)
    test = sub.add_parser("demo", help="Run the broken and fixed CSV exporters", allow_abbrev=False)
    test.add_argument("--out", type=Path, help="Keep logs in a new directory")
    for action in ("install", "remove"):
        tool = sub.add_parser(action, help=f"Preview or apply a project-local {action}", allow_abbrev=False)
        tool.add_argument("project", type=Path)
        tool.add_argument("--apply", action="store_true", help="Write the previewed changes")
        if action == "install":
            tool.add_argument("--agents", action="store_true", help="Include the five custom agents")
            tool.add_argument("--only", nargs="+", help="Install just the specified skill names")
    args = parser.parse_args()
    try:
        if args.action == "demo":
            return demo(args.out)
        if args.action in ("install", "remove"):
            return setup_pack.manage(args.action, args.project, args.apply,
                                     getattr(args, "agents", False), getattr(args, "only", None))
        return brief.dispatch(args)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
