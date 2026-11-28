"""Assemble reviewed teacher output, removing duplicates and train/test overlap.

Review file: {"train_keep": [one-based row numbers], "test_keep": [...], "notes": ...}.
Preserves source data; produces provenance for every retained or dropped row.
"""
import argparse
import difflib
import hashlib
import json
import re
import shutil
from pathlib import Path


def read_rows(path):
    return [json.loads(s) for s in path.read_text().splitlines() if s.strip()]


def prompt(row):
    return " ".join(m["content"].lower() for m in row["messages"] if m["role"] == "user")


def normalize(text):
    return " ".join(re.findall(r"\w+", text))


def overlap(a, b):
    # Compare user requests, never the common system prompt or answer boilerplate.
    a, b = normalize(a), normalize(b)
    if a == b:
        return 1.0
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def canonical(row):
    messages = [m for m in row["messages"] if m["role"] != "system"]
    assert messages and messages[0]["role"] == "user" and messages[-1]["role"] == "assistant"
    for i, m in enumerate(messages):
        assert m["role"] == ("user" if i % 2 == 0 else "assistant")
        assert not m.get("tool_calls") and isinstance(m.get("content"), str) and m["content"].strip()
        assert "TEACHER-ONLY FACT PACK" not in m["content"]
        assert not re.search(r"\b(?:S0[12]|F01|C0[123]|N0[123]|R0[123]|W01|O0[12])\b", m["content"])
    assert not row.get("tools")
    return {"messages": messages}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", type=Path, required=True)
    parser.add_argument("--test", type=Path, required=True)
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--metadata", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    review = json.loads(args.review.read_text())
    raw = {"train": read_rows(args.train), "test": read_rows(args.test)}
    accepted, lineage = {"train": [], "test": []}, []
    # Keep evaluation first, then remove training prompts too similar to evaluation.
    for split in ["test", "train"]:
        allowed = set(review[split + "_keep"])
        assert all(1 <= i <= len(raw[split]) for i in allowed)
        for number, row in enumerate(raw[split], 1):
            record = {"split": split, "source_row": number}
            if number not in allowed:
                lineage.append({**record, "disposition": "excluded_by_review"})
                continue
            row = canonical(row)
            comparisons = accepted[split] + (accepted["test"] if split == "train" else [])
            score = max((overlap(prompt(row), prompt(other)) for other in comparisons), default=0)
            if score >= 0.82:
                lineage.append({**record, "disposition": "duplicate_or_split_overlap", "similarity": round(score, 4)})
                continue
            accepted[split].append(row)
            lineage.append({**record, "disposition": "kept", "output_row": len(accepted[split])})
    assert len(accepted["train"]) >= 30, "Too little reviewed training data"
    assert len(accepted["test"]) >= 12, "Too few reviewed evaluation cases"
    args.output.mkdir(parents=True, exist_ok=False)
    for name in ["config.yaml", "job_description.json"]:
        shutil.copy2(args.metadata / name, args.output / name)
    for split, rows in accepted.items():
        (args.output / (split + ".jsonl")).write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))
    report = {"counts": {split: len(rows) for split, rows in accepted.items()},
              "input_sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in [args.train,args.test,args.review]},
              "deduplication": "Normalized user-message sequence similarity >=0.82; evaluation retained first. Semantic review remains separate.",
              "lineage": lineage}
    (args.output / "provenance.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report["counts"]))


if __name__ == "__main__":
    main()
