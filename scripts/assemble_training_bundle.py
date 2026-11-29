"""Assemble reviewed teacher output, removing duplicates and train/test overlap.

Review file: {"train_keep": [one-based row numbers], "test_keep": [...],
"reviewed_input_sha256": {"train": "<review-time digest>", "test": "<digest>"}}.
Digests must be recorded when the content is reviewed, in the protected review artifact.
Legacy positional approvals must be reviewed again; assembly never adds trusted hashes.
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


def read_reviewed_rows(paths, review):
    """Verify review-time content identities, then parse those same immutable bytes.

    The review manifest is the trusted approval artifact. An actor that can replace
    both it and the inputs is outside this local content-integrity boundary.
    """
    expected = review.get("reviewed_input_sha256")
    if not isinstance(expected, dict):
        raise ValueError("Review lacks reviewed_input_sha256; review these inputs again")
    rows, digests = {}, {}
    for name, path in paths.items():
        digest = expected.get(name)
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"Review lacks a valid SHA-256 for {name}")
        payload = path.read_bytes()
        actual = hashlib.sha256(payload).hexdigest()
        if actual != digest:
            raise ValueError(f"Reviewed {name} content changed; review it again before assembly")
        # Do not reopen the file after checking: a concurrent edit cannot replace
        # the bytes used for the assembled bundle or its provenance.
        rows[name] = [json.loads(line) for line in payload.decode("utf-8").splitlines() if line.strip()]
        digests[str(path)] = actual
    return rows, digests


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
    if not messages or messages[0]["role"] != "user" or messages[-1]["role"] != "assistant":
        raise ValueError("Conversation must start with a user and end with an assistant")
    for i, m in enumerate(messages):
        if m["role"] != ("user" if i % 2 == 0 else "assistant"):
            raise ValueError("Conversation roles must alternate user and assistant")
        if m.get("tool_calls") or not isinstance(m.get("content"), str) or not m["content"].strip():
            raise ValueError("Messages require nonempty text and cannot contain tool calls")
        if "TEACHER-ONLY FACT PACK" in m["content"]:
            raise ValueError("Teacher-only fact pack leaked into conversation")
        if re.search(r"\b(?:S0[12]|F01|C0[123]|N0[123]|R0[123]|W01|O0[12])\b", m["content"]):
            raise ValueError("Source identifiers leaked into conversation")
    if row.get("tools"):
        raise ValueError("Training conversations cannot define tools")
    return {"messages": messages}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", type=Path, required=True)
    parser.add_argument("--test", type=Path, required=True)
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--metadata", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    review_bytes = args.review.read_bytes()
    review = json.loads(review_bytes)
    raw, input_digests = read_reviewed_rows({"train": args.train, "test": args.test}, review)
    accepted, lineage = {"train": [], "test": []}, []
    # Keep evaluation first, then remove training prompts too similar to evaluation.
    for split in ["test", "train"]:
        allowed = set(review[split + "_keep"])
        if not all(type(i) is int and 1 <= i <= len(raw[split]) for i in allowed):
            raise ValueError(f"Review contains invalid {split} row numbers")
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
    if len(accepted["train"]) < 30:
        raise ValueError("Too little reviewed training data")
    if len(accepted["test"]) < 12:
        raise ValueError("Too few reviewed evaluation cases")
    args.output.mkdir(parents=True, exist_ok=False)
    for name in ["config.yaml", "job_description.json"]:
        shutil.copy2(args.metadata / name, args.output / name)
    for split, rows in accepted.items():
        (args.output / (split + ".jsonl")).write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))
    report = {"counts": {split: len(rows) for split, rows in accepted.items()},
              "input_sha256": {**input_digests, str(args.review): hashlib.sha256(review_bytes).hexdigest()},
              "deduplication": "Normalized user-message sequence similarity >=0.82; evaluation retained first. Semantic review remains separate.",
              "lineage": lineage}
    (args.output / "provenance.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report["counts"]))


if __name__ == "__main__":
    main()
