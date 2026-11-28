"""Check text-art formatting and render JSONL conversations for human review.

This does not establish diagram correctness: inspect the generated HTML against the facts.
"""
import argparse
import html
import json
import unicodedata
from pathlib import Path

ALLOWED_SYMBOLS = set("─│┌┐└┘├┤┬┴┼←→↑↓↔↕◄►▲▼≥≤°")


def check_message(content):
    blocks, errors, current = [], [], None
    for line in content.splitlines():
        if line.lstrip().startswith("```"):
            marker = line.strip()
            if current is None:
                # Bare fences and text/ascii labels all preserve monospace spacing.
                current = []
            else:
                if marker != "```":
                    errors.append("malformed closing fence")
                blocks.append(current)
                current = None
        elif current is not None:
            current.append(line)
    if current is not None:
        errors.append("unclosed diagram fence")
        blocks.append(current)
    for number, lines in enumerate(blocks, 1):
        if not lines or not any(line.strip() for line in lines):
            errors.append(f"diagram {number}: empty")
        if len(lines) > 36:
            errors.append(f"diagram {number}: {len(lines)} lines exceeds 36")
        for index, line in enumerate(lines, 1):
            invalid = sorted(set(c for c in line if unicodedata.category(c).startswith("C")))
            if invalid:
                errors.append(f"diagram {number} line {index}: control characters {invalid!r}")
            width = sum(2 if unicodedata.east_asian_width(c) in {"W", "F"} else 1 for c in line)
            if width > 96:
                errors.append(f"diagram {number} line {index}: width {width} exceeds 96")
    return blocks, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jsonl", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    report = {"rows": 0, "rows_with_assistant_diagrams": 0, "assistant_diagrams": 0,
              "format_error_rows": [], "semantic_review": "required; not checked by this script"}
    sections = []
    for number, raw in enumerate(args.jsonl.read_text().splitlines(), 1):
        if not raw.strip():
            continue
        row = json.loads(raw)
        report["rows"] += 1
        errors, diagrams, messages = [], 0, []
        for index, message in enumerate(row["messages"]):
            role = message["role"]
            content = message.get("content") or ""
            if role == "assistant":
                blocks, found = check_message(content)
                diagrams += len(blocks)
                errors.extend(f"message {index}: {error}" for error in found)
            if role == "system":
                continue
            text = content
            if message.get("tool_calls"):
                text += "\n" + json.dumps(message["tool_calls"], ensure_ascii=False, indent=2)
            messages.append(f"<h3>{html.escape(role)}</h3><pre>{html.escape(text)}</pre>")
        report["assistant_diagrams"] += diagrams
        report["rows_with_assistant_diagrams"] += int(diagrams > 0)
        if errors:
            report["format_error_rows"].append({"row": number, "errors": errors})
        summary = html.escape("; ".join(errors) if errors else "Format checks passed; semantic review still required")
        sections.append(f'<section id="row-{number}"><h2>Conversation {number}</h2><p>{summary}</p>' + "".join(messages) + "</section>")
    document = """<!doctype html><meta charset="utf-8"><title>Scout text-art review</title>
<style>body{font:16px system-ui;margin:24px;background:#f4f4f2;color:#182018}
section{background:white;padding:20px;margin:24px 0;border:1px solid #bbb}
pre{font:14px/1.25 Menlo,Consolas,monospace;white-space:pre;overflow:auto;
font-variant-ligatures:none;padding:16px;background:#f0f2ef}h3{margin-bottom:4px}</style>
<h1>Scout text-art review</h1><p>Formatting checks do not verify the facts or spatial relationships.</p>
""" + "".join(sections)
    (args.output / "review.html").write_text(document)
    (args.output / "format-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
