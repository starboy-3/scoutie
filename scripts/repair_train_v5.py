"""Filter reviewed platform conversations and audit corrections; never invent new prompts."""
import json,re
from pathlib import Path
src=Path('synthetic-data-generation-train/knowledge-v5/output/new/train.jsonl')
rows=[json.loads(x) for x in src.read_text().splitlines()]
keep=list(range(1,9))+[18,21,23,27,31,34,35,38,39,42,44,54,56,57,60,70,72,73,76,80,82,90,91,92,95,97,99,100,104]
changes=[]
def edit(n,fn):
 for m in rows[n-1]['messages']:
  if m['role']=='assistant':
   old=m['content']; new=fn(old)
   if new!=old: changes.append({'source_row':n,'before':old,'after':new});m['content']=new

def repl(n,a,b):edit(n,lambda s:s.replace(a,b))
def diagram(n,new):edit(n,lambda s:re.sub(r'```[^\n]*\n.*?```',lambda _: '```text\n'+new+'\n```',s,flags=re.S))
repl(23,'Clear water boils more reliably than water with sediment sloshing in it, and you avoid scorching grit onto your pot.','Clarification removes sediment; it does not disinfect the water.')
repl(39,'With the wheel still on the ground (or the vehicle lowered so the tyre can\'t spin), start every nut by hand a few turns — never cross-thread them.','After mounting the wheel following the vehicle manual, start every nut by hand and snug the wheel evenly before lowering as directed; never cross-thread the nuts.')
repl(39,'Torque to the figure in the vehicle manual with a torque wrench if you have one; if not, get the final tightening checked at a shop soon. Recheck torque after a short drive.','Follow the manual’s lowering and torque procedure with the specified torque and suitable tool. If you cannot verify the required tightening, get assistance before driving. Follow the manufacturer’s recheck instructions.')
repl(42,'Shift your pitch a few meters rather than gamble.','Move outside the potential falling reach of the hazard rather than guessing a universal safe distance.')
repl(42,'In a campground most of the hazards above have already been screened, and your main job is picking a level pad and managing food storage; dispersed sites need the full overhead and drainage inspection.','Check overhead and drainage hazards even at an established campground; conditions can change.')
repl(56,'         ^ one break','           ^ one break')
repl(57,'nuts, dried noodles or dehydrated meals.','nuts, and other foods explicitly labelled ready to eat without heating.')
repl(57,'dried fruit, noodles/dehydrated meals','dried fruit, ready-to-eat canned meals')
repl(60,'ridge (cord over tarp center)','ridge (tarp over cord)')
repl(60,'The arrows show rain shedding down both slopes to the anchors, away from the pad.','Rain sheds down both slopes, away from the pad.')
repl(72,'  hard cheese*                        instant rice/couscous (needs hot water)\n\n  * check the label; treat as perishable once opened in heat','  shelf-stable sealed snacks          meals requiring hot water\n\n  Follow storage labels; use opened canned foods at the meal,\n  and do not save perishable leftovers without safe cooling.')
repl(80,'Boil the water you need for the couscous — the usual proportion is equal volume of water to couscous, so measure with the same cup. Use safe water; if your supply is questionable, treat it first.','Measure safe water according to the instant couscous packet. Put it in the pot with the chopped zucchini and bring it to a simmer.')
repl(80,'While the water heats, cook the zucchini pieces in the pot with a splash of water or oil until they soften — zucchini cooks quickly, so it goes in before the couscous, not after.','Simmer until the zucchini is tender. Account for evaporation so the liquid remaining matches the packet directions before adding the couscous.')
repl(80,'Take the pot off the heat. Stir in the couscous, cover, and let it sit about five minutes to absorb the water.','Bring the liquid back to a boil, then take the pot off the heat. Stir in the couscous, cover, and let it stand for the time on its packet.')
repl(80,'[ cover, wait ~5 min, fluff ]','[ cover, wait per packet, fluff ]')
diagram(90,'Patch viewed from above, centered over the hole:\n\n   tube: ========================\n             +---------+\n             |    X    |  patch\n             +---------+\n         ========================\n   X = puncture under the patch; margin on every side')
repl(90,'If you find a second hole or a torn area near the valve, patch each separately; a patch doesn\'t bridge a tear well.','Check for another puncture and remove its cause from the tyre carefully. Replace a tube damaged at the valve or with a tear that the kit cannot repair.')
diagram(91,'Site checks before pitching:\n\n [ground: no dip or flood channel]\n                 |\n                 v\n [overhead: no falling branches/trees]\n                 |\n                 v\n [clear small sharp debris; pad inside]\n                 |\n                 v\n [groundsheet edges tucked under tent]')
repl(92,'or releasing the shock cord tension at the broken section','without disassembling the shock cord')
edit(92,lambda s: re.sub(r'```[^\n]*\n.*?```',lambda _: '```text\nSide view, single break X; supports centered:\n\npole:  ==========X==========\nsplint:     [====|====]\ntape:       T    T    T\n\nA sleeve surrounds the pole; a stake lies alongside.\nBoth must extend past the break on each side.\n```',s,flags=re.S))
repl(92,"The arrows show the before/after: the break doesn't move — the sleeve gets centered on it.",'The support is centered over the break.')
roof='A-frame end view; tarp lies over the ridgeline:\n\n          o  ridge\n         / \\\n        /   \\\n       /     \\\n      /       \\\n_____*_________*_____ ground\n       [ pad ]\n * = lower edge anchors; roof slopes down both ways'
diagram(95,roof)
repl(95,'re-tension the stakes or raise the anchors','adjust the guylines, anchors and ridge to restore taut, draining roof panels')
diagram(104,roof)
repl(99,'Some fuel components actually concentrate as they volatilize.','Boiling can release hazardous vapours and does not reliably remove chemical contaminants.')
repl(99,'Rinse and let it dry thoroughly, or dedicate that container to non-drinking use.','Do not assume rinsing makes a fuel-contaminated container safe for drinking water; use a different clean container.')
repl(100,'Stake the lower edge out to the ground on the downwind side','Stake the lower edge out to the ground on the windward side')
diagram(100,'Lean-to side view, looking along the high edge:\n\n wind --->             o high edge, supported by trees\n                      /|\n                     / | open front\n                    /  | faces away from wind\n___________________*___|_______ ground\n low edge anchor       [pad]\n One roof slope; pad stays beneath the roof.')
repl(100,'sloping roof facing away from the prevailing wind','sloping roof backing into the prevailing wind')
# Keep original row numbers for audit and assembly. Unselected output is never trained.
out=src.parents[2]/'reviewed';out.mkdir(exist_ok=True)
(out/'train.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
(out/'corrections.json').write_text(json.dumps({'source':str(src),'changes':changes},indent=2,ensure_ascii=False)+'\n')
(out/'decisions.json').write_text(json.dumps({'train_keep':keep,'test_keep':list(range(1,17)),'notes':'Small first-run subset. All retained conversations read; local corrections audited. Other rows excluded for errors or deferred review, not all classified as bad. Not expert-certified. Blind review and memory smoke skipped per hackathon guide.'},indent=2)+'\n')
print({'selected':len(keep),'corrected_messages':len(changes),'output':str(out)})
