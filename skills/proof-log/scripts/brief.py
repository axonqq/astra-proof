"""Summarize local test output. The only subprocess is the command you supply."""
import argparse
from collections import deque
from contextlib import nullcontext
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ANSI = re.compile(r"\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07]*(?:\x07|$))")
CUE = re.compile(r"^\s*(?:FAIL(?:ED|URE)?\b|ERROR\b|not ok\b|Traceback|E\s{2,}|[×✖]|expected\b|actual\b|received\b|[A-Za-z.]*Error:)|\b(?:panic:|error [A-Z]*\d+:|AssertionError\b)|:\d+(?::\d+)?:\s*(?:fatal )?error", re.I)
SECRET = re.compile(r"""(?i)(\b(?:authorization|token|password|api[_-]?key)\b['"]?\s*[:=]\s*)(?:(?:bearer|basic)\s+)?(?:"[^"]*"|'[^']*'|[^\s,&]+)""")
WIDTH = 240


def clean(raw):
    plain = ANSI.sub("", raw.decode("utf-8", "replace")).strip()
    plain = " ".join(plain.split())
    plain = SECRET.sub(r"\1[hidden]", plain)
    return plain if len(plain) <= WIDTH else plain[:156] + " ... " + plain[-79:]


def summarize(stream, limit=12, save=None):
    """Keep distinct failure clues, nearby context, and the end, in source order."""
    if not 6 <= limit <= 100:
        raise ValueError("Choose a line budget between 6 and 100.")
    tail, clues, context = deque(maxlen=limit - 1), {}, {}
    seen = set()
    count = size = through = 0
    for count, raw in enumerate(stream, start=1):
        if save is not None:
            save.write(raw)
        size += len(raw)
        text = clean(raw)
        if not text or re.fullmatch(r"[-=]{6,}", text):
            continue
        if CUE.search(text) and text not in seen and len(clues) < limit:
            seen.add(text)
            clues[count] = text
            if tail and len(context) < 3 * limit:
                context[tail[-1][0]] = tail[-1][1]
            through = count + 2
        if count <= through and len(context) < 3 * limit:
            context[count] = text
        tail.append((count, text))
    chosen = {}
    for group in (list(tail)[-2:], clues.items(), context.items(), reversed(tail)):
        for i, text in group:
            if len(chosen) == limit - 1:
                break
            chosen[i] = text
    return {"input_lines": count, "input_bytes": size,
            "omitted_lines": count - len(chosen), "exit_code": None,
            "excerpt": [{"line": n, "text": chosen[n]} for n in sorted(chosen)]}


def render(report):
    status = report["exit_code"]
    label = "exit unknown" if status is None else f"exit {status}"
    lines = [f"{label} | {report['input_lines']:,} input lines | {report['omitted_lines']:,} omitted"]
    lines += [f"{e['line']:>5}  {e['text']}" for e in report["excerpt"]]
    return "\n".join(lines)


def capture(command, limit=12, save_path=None):
    """No shell interpolation. Preserve the byte stream when explicitly requested."""
    dest = (open(os.open(save_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY |
                         getattr(os, "O_BINARY", 0), 0o600), "wb")
            if save_path is not None else nullcontext())
    with dest as output:
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as proc:
            try:
                result = summarize(proc.stdout, limit, output)
                result["exit_code"] = proc.wait()
            except BaseException:
                proc.kill()
                raise
    return result


def add_commands(sub):
    for name in ("brief", "run"):
        p = sub.add_parser(name, allow_abbrev=False,
                           help="Read a log" if name == "brief" else "Run a command and condense its log")
        p.add_argument("--lines", default=12, type=int, help="6 to 100 lines including the header")
        p.add_argument("--json", action="store_true", help="Print structured output")
        if name == "brief":
            p.add_argument("file", nargs="?", default="-", help="A file or - for stdin")
        else:
            p.add_argument("--save", type=Path, help="Create a new private file containing the raw log")
            p.add_argument("command", nargs=argparse.REMAINDER, help="-- PROGRAM ARG ...")


def dispatch(args):
    if not 6 <= args.lines <= 100:
        raise ValueError("Choose a line budget between 6 and 100.")
    if args.action == "brief":
        source = nullcontext(sys.stdin.buffer) if args.file == "-" else open(args.file, "rb")
        with source as inp:
            result = summarize(inp, args.lines)
    else:
        if not args.command or args.command[0] != "--" or len(args.command) < 2:
            raise ValueError("Pass a program after --, for example run -- python3 -m unittest")
        result = capture(args.command[1:], args.lines, args.save)
    print(json.dumps(result, indent=2) if args.json else render(result))
    status = result["exit_code"] or 0
    return status if status >= 0 else 128 - status


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    add_commands(parser.add_subparsers(dest="action", required=True))
    try:
        sys.exit(dispatch(parser.parse_args()))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
