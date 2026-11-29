"""Add approved teacher output while preserving prior training and frozen evaluation bytes."""
import argparse,hashlib,json,shutil
from pathlib import Path
from assemble_training_bundle import canonical,overlap,prompt,read_rows,read_reviewed_rows

def main():
 p=argparse.ArgumentParser();p.add_argument('--generated',type=Path,required=True);p.add_argument('--review',type=Path,required=True);p.add_argument('--metadata',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 previous=Path('dataset-uploads/training-iteration-1');kept=read_rows(previous/'train.jsonl');test=read_rows(previous/'test.jsonl');review_bytes=a.review.read_bytes();review=json.loads(review_bytes);verified,digests=read_reviewed_rows({'generated':a.generated},review);new=verified['generated'];allowed=set(review['train_keep']);lineage=[]
 if not all(type(i) is int and 1<=i<=len(new) for i in allowed):raise ValueError('Invalid reviewed row IDs')
 parent_inputs={prompt(r) for r in kept}
 for i,raw in enumerate(new,1):
  if prompt(raw) in parent_inputs:lineage.append({'source_row':i,'disposition':'already_in_parent'});continue
  if i not in allowed:lineage.append({'source_row':i,'disposition':'excluded_by_review'});continue
  try:r=canonical(raw)
  except (ValueError,KeyError,TypeError) as e:lineage.append({'source_row':i,'disposition':'invalid','reason':str(e)});continue
  similarity=max(overlap(prompt(r),prompt(other)) for other in kept+test)
  # Also protect individual held-out user turns in multi-turn conversations.
  user_texts=[m['content'].lower() for m in r['messages'] if m['role']=='user']
  test_texts=[m['content'].lower() for row in test for m in row['messages'] if m['role']=='user']
  test_similarity=max((overlap(x,y) for x in user_texts for y in test_texts),default=0)
  if max(similarity,test_similarity)>=0.82:lineage.append({'source_row':i,'disposition':'duplicate_or_eval_overlap','similarity':max(similarity,test_similarity)});continue
  kept.append(r);lineage.append({'source_row':i,'disposition':'kept','output_row':len(kept)})
 if len(kept)<=37:raise ValueError('No reviewed new data retained')
 metadata=json.loads((a.metadata/'job_description.json').read_text());original=json.loads((previous/'job_description.json').read_text())
 for field in ['task_description','llm_as_a_judge_instructions']:
  if metadata[field]!=original[field]:raise ValueError(f'Frozen {field} changed')
 config=json.loads((a.metadata/'config.yaml').read_text());original_config=json.loads((previous/'config.yaml').read_text())
 for field in ['base','tuning','evaluation']:
  if config[field]!=original_config[field]:raise ValueError(f'Unexpected training/evaluation setting change: {field}')
 a.output.mkdir(parents=True,exist_ok=False)
 for name in ['config.yaml','job_description.json']:shutil.copy2(a.metadata/name,a.output/name)
 shutil.copy2(previous/'test.jsonl',a.output/'test.jsonl')
 (a.output/'train.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in kept))
 result={'parent_train_rows':37,'train_rows':len(kept),'added_rows':len(kept)-37,'test_rows':len(test),'frozen_test_sha256':hashlib.sha256((a.output/'test.jsonl').read_bytes()).hexdigest(),'source':str(a.generated),'source_sha256':digests[str(a.generated)],'review_sha256':hashlib.sha256(review_bytes).hexdigest(),'review':str(a.review),'lineage':lineage}
 (a.output/'provenance.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='lineage'},indent=2))
if __name__=='__main__':main()
