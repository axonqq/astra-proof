"""Write a self-contained view of the local demonstration."""
from html import escape
from pathlib import Path
from string import Template


def write_report(dest, result, render):
    template = Template((Path(__file__).parent / "examples" / "report.html").read_text(encoding="utf-8"))
    before = result["before"]
    ok = result["verified"]
    fields = {
        "headline": "Order 00731 became 731." if ok else "The demo needs a closer look.",
        "summary": ("One of 1,001 checks failed. The exporter dropped two zeros from an order ID. "
                    "Switch runs to see the same test pass after the fix." if ok else
                    "The two runs did not match the expected outcomes. Inspect both logs before drawing conclusions."),
        "raw": f"{before['input_lines']:,}",
        "short": before["output_lines"],
        "after_raw": f"{result['after']['input_lines']:,}",
        "after_short": result["after"]["output_lines"],
    }
    for variant, label in (("before", "1 failure out of 1,001"), ("after", "1,001 passed")):
        report = result[variant]
        fields[variant + "_status"] = label if ok else f"Review exit code {report['exit_code']}"
        lines = render(report).splitlines()
        header = "<span>" + escape(lines[0]) + "</span>"
        rest = []
        for line in lines[1:]:
            text = escape(line)
            if "AssertionError" in line:
                text = "<mark>" + text + "</mark>"
            rest.append(text)
        fields[variant + "_panel"] = (
            f'<section class="{variant}"><div class="loghead"><h2>Test excerpt</h2>'
            f'<div class="links"><a href="{variant}.txt">Open text</a>'
            f'<a href="{variant}.log" download>Full log ({report["input_lines"]:,} lines)</a></div></div>'
            '<pre>' + header + '\n'.join(rest) + '</pre></section>')
    (dest / "report.html").write_text(template.substitute(fields), encoding="utf-8")
