"""Append reviewed platform rows and preserve the evaluation bytes and training setup.

Review IDs are one-based row numbers in --generated. Local answer repairs must already
be present there; their own provenance is retained separately by the review workflow.
The review must bind the reviewed bytes via reviewed_input_sha256.generated.
"""
import argparse
import hashlib
import json
import shutil
from pathlib import Path
from assemble_training_bundle import canonical, overlap, prompt, read_rows, read_reviewed_rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('parent', 'generated', 'review', 'metadata', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    parent = read_rows(args.parent / 'train.jsonl')
    test = read_rows(args.parent / 'test.jsonl')
    review_bytes = args.review.read_bytes()
    review = json.loads(review_bytes)
    verified, digests = read_reviewed_rows({"generated": args.generated}, review)
    generated = verified["generated"]
    allowed = set(review['train_keep'])
    if not allowed or any(type(i) is not int or not 1 <= i <= len(generated) for i in allowed):
        raise ValueError('Review must name valid one-based source rows')
    task = json.loads((args.metadata / 'job_description.json').read_text())
    original_task = json.loads((args.parent / 'job_description.json').read_text())
    for field in ('task_description', 'llm_as_a_judge_instructions', 'tools'):
        if task.get(field) != original_task.get(field):
            raise ValueError('Frozen field changed: ' + field)
    config = json.loads((args.metadata / 'config.yaml').read_text())
    original_config = json.loads((args.parent / 'config.yaml').read_text())
    for field in ('base', 'tuning', 'evaluation'):
        before, after = dict(original_config.get(field, {})), dict(config.get(field, {}))
        if field == 'base':
            # Teacher choice changes generation, not student behavior. Judge stays explicit.
            before.pop('teacher_model_name', None)
            after.pop('teacher_model_name', None)
        if before != after:
            raise ValueError('Unexpected training/evaluation change: ' + field)
    if not config.get('evaluation', {}).get('llm_as_a_judge_model_name'):
        raise ValueError('Judge must be explicit, independent of data teacher')
    kept, lineage = list(parent), []
    parent_inputs = {prompt(row) for row in parent}
    test_turns = [m['content'].lower() for r in test for m in r['messages'] if m['role'] == 'user']
    for number, raw in enumerate(generated, 1):
        entry = {'source_row': number}
        if prompt(raw) in parent_inputs:
            lineage.append({**entry, 'disposition': 'already_in_parent'})
            continue
        if number not in allowed:
            lineage.append({**entry, 'disposition': 'excluded_by_review'})
            continue
        row = canonical(raw)
        similarity = max((overlap(prompt(row), prompt(other)) for other in kept + test), default=0)
        turn_similarity = max((overlap(m['content'].lower(), t) for m in row['messages']
                               if m['role'] == 'user' for t in test_turns), default=0)
        similarity = max(similarity, turn_similarity)
        if similarity >= 0.82:
            lineage.append({**entry, 'disposition': 'duplicate_or_eval_overlap', 'similarity': similarity})
            continue
        kept.append(row)
        lineage.append({**entry, 'disposition': 'kept', 'output_row': len(kept)})
    if len(kept) <= len(parent):
        raise ValueError('No new reviewed data retained')
    args.output.mkdir(parents=True, exist_ok=False)
    for name in ('config.yaml', 'job_description.json'):
        shutil.copy2(args.metadata / name, args.output / name)
    shutil.copy2(args.parent / 'test.jsonl', args.output / 'test.jsonl')
    (args.output / 'train.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in kept))
    result = {'parent': str(args.parent), 'parent_train_rows': len(parent), 'train_rows': len(kept),
              'added_rows': len(kept) - len(parent), 'test_rows': len(test),
              'frozen_test_sha256': hashlib.sha256((args.output / 'test.jsonl').read_bytes()).hexdigest(),
              'source': str(args.generated), 'source_sha256': digests[str(args.generated)],
              'review': str(args.review), 'review_sha256': hashlib.sha256(review_bytes).hexdigest(),
              'lineage': lineage}
    (args.output / 'provenance.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'lineage'}, indent=2))


if __name__ == '__main__':
    main()
