"""Compare frozen-evaluation predictions without treating follow-ups as independent cases."""
import argparse,hashlib,json,random,statistics
from pathlib import Path
METRIC='llm-as-a-judge-reference-free'
def read(path):return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
def key(row):return json.dumps(row['prompt'],sort_keys=True,ensure_ascii=False)
def group(row):return next(m['content'] for m in row['prompt'] if m['role']=='user')
def compare(old,new):
 previous={key(r):r for r in old}; current={key(r):r for r in new}
 if len(previous)!=len(old) or len(current)!=len(new) or previous.keys()!=current.keys():
  raise ValueError('Prediction prompts must match the frozen evaluation exactly, without duplicates')
 groups={};changes=[]
 for k,r in current.items():
  before=float(previous[k][METRIC]);after=float(r[METRIC]);delta=after-before
  groups.setdefault(group(r),[]).append(delta)
  changes.append({'prompt_sha256':hashlib.sha256(k.encode()).hexdigest(),'before':before,'after':after,'delta':round(delta,6)})
 values=list(groups.values());rng=random.Random(6821);samples=[]
 for _ in range(10000):
  sampled=[d for _ in values for d in rng.choice(values)]
  samples.append(statistics.mean(sampled))
 samples.sort()
 return {'metric':METRIC,'previous_tuned':statistics.mean(float(r[METRIC]) for r in old),'new_tuned':statistics.mean(float(r[METRIC]) for r in new),'paired_change':statistics.mean(x['delta'] for x in changes),'evaluation_turns':len(changes),'evaluation_conversations':len(groups),'exploratory_conversation_bootstrap_95pct':[samples[250],samples[9749]],'limitations':'Bootstrap only reflects this small development sample; does not estimate training or judge randomness or certify real-world safety. Close changes require another seed.','rows':changes}
def main():
 p=argparse.ArgumentParser();p.add_argument('old',type=Path);p.add_argument('new',type=Path);p.add_argument('--output',type=Path);a=p.parse_args();result=compare(read(a.old),read(a.new));text=json.dumps(result,indent=2)+'\n'
 if a.output:a.output.write_text(text)
 print(text)
if __name__=='__main__':main()
