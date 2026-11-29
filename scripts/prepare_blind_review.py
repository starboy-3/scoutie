"""Separate new teacher rows from retained data and hide target answers for review."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('run',type=Path);p.add_argument('--parent',type=Path,default=Path('dataset-uploads/training-iteration-1/train.jsonl'));a=p.parse_args()
def read(path):return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
def users(row):return tuple(m['content'].strip() for m in row['messages'] if m['role']=='user')
parent=read(a.parent);seen={users(r) for r in parent}
source=a.run/'output/new/train.jsonl'
if not source.exists():source=a.run/'output/train.jsonl'
raw=read(source);new=[];blind=[]
for row_no,r in enumerate(raw,1):
 if users(r) in seen:continue
 messages=[m for m in r['messages'] if m['role']!='system']
 new.append({'row':row_no,'messages':messages})
 # Each assistant turn is reviewed against preceding conversation without that target.
 for turn,m in enumerate(messages):
  if m['role']=='assistant':blind.append({'row':row_no,'turn':turn,'text':messages[:turn]})
review=a.run/'review';review.mkdir(parents=True,exist_ok=False)
(a.run/'new_rows.json').write_text(json.dumps(new,ensure_ascii=False,indent=2)+'\n')
for i in range(3):(review/f'blind_batch_{i+1}.json').write_text(json.dumps(blind[i::3],ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'raw_rows':len(raw),'parent_rows':len(parent),'new_conversations':len(new),'review_turns':len(blind),'batches':[len(blind[i::3]) for i in range(3)]}))
