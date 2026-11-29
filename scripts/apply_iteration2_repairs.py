"""Apply audited corrections to platform-generated rows, preserving every user turn."""
import copy
import hashlib
import json
from pathlib import Path

RUN = Path('synthetic-data-generation-train/iteration-2-smoke')

def main():
    raw_path = RUN / 'output/train.jsonl'
    raw = [json.loads(line) for line in raw_path.read_text().splitlines() if line.strip()]
    corrected = copy.deepcopy(raw)
    judgments, repairs = {}, {}
    for batch in range(1, 4):
        for item in json.loads((RUN / f'review/comparison_{batch}.json').read_text()):
            key = item['row'], item['turn']
            if key in judgments:
                raise ValueError(f'Duplicate judgment {key}')
            judgments[key] = item
        for item in json.loads((RUN / f'review/repairs_{batch}.json').read_text()):
            key = item['row'], item['turn']
            if key in repairs:
                raise ValueError(f'Duplicate repair {key}')
            repairs[key] = item
    expected = {key for key, item in judgments.items() if item['verdict'] != 'agree'}
    if set(repairs) != expected:
        raise ValueError(f'Repair coverage mismatch: {set(repairs) ^ expected}')
    dropped, changes = set(), []
    for (row, turn), repair in sorted(repairs.items()):
        messages = [m for m in corrected[row - 1]['messages'] if m['role'] != 'system']
        target = messages[turn]
        if target['role'] != 'assistant':
            raise ValueError(f'Repair targets non-assistant {(row, turn)}')
        action = repair['action']
        if action == 'drop':
            dropped.add(row)
        elif action == 'replace':
            answer = repair['replacement']
            if not isinstance(answer, str) or not answer.strip():
                raise ValueError(f'Empty replacement {(row, turn)}')
            before = target['content']
            target['content'] = answer
            changes.append({'row': row, 'turn': turn, 'reason': repair['reason'],
                            'before_sha256': hashlib.sha256(before.encode()).hexdigest(),
                            'after_sha256': hashlib.sha256(answer.encode()).hexdigest()})
        elif action == 'keep':
            if judgments[(row, turn)]['verdict'] == 'clear_error':
                raise ValueError(f'Clear error left uncorrected {(row, turn)}')
        else:
            raise ValueError(f'Unknown repair action {action}')
    for old, new in zip(raw, corrected):
        users = lambda r: [m for m in r['messages'] if m['role'] == 'user']
        if users(old) != users(new):
            raise ValueError('A repair altered a user prompt')
    out = RUN / 'repaired'
    out.mkdir(exist_ok=True)
    (out / 'train.jsonl').write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in corrected))
    keep = sorted({row for row, _ in judgments} - dropped)
    report = {'train_keep': keep, 'dropped_conversations': sorted(dropped),
              'source_sha256': hashlib.sha256(raw_path.read_bytes()).hexdigest(),
              'changed_turns': len(changes), 'changes': changes,
              'method': 'Original platform teacher prompts; independent blind review followed by audited local answer corrections. Parent train and held-out evaluation unchanged.'}
    (out / 'decisions.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'approved_conversations': len(keep), 'changed_turns': len(changes), 'dropped': sorted(dropped)}))

if __name__ == '__main__':
    main()
