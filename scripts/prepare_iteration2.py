"""Prepare teacher-only generation changes; freeze runtime prompt, rubric and test."""
import hashlib,json
from pathlib import Path
src=Path('dataset-uploads/training-iteration-1')
out=Path('synthetic-data-generation-train/iteration-2-smoke/input');out.mkdir(parents=True,exist_ok=False)
c=json.loads((src/'config.yaml').read_text());j=json.loads((src/'job_description.json').read_text())
rules=r'''
ITERATION 2: PROCEDURAL ORDER AND PHYSICAL CONSTRAINTS.
Create varied new practical situations, not paraphrases of any example. Never use evaluation rows as examples. User supplies a practical situation, inventory or proposed plan, never the answer or teacher notes. Assistant teaches from knowledge, without tools. Prefer 150-300 words per answer and one compact diagram when it clarifies. Avoid repetitive introductions or verbose endings. Keep every procedure and diagram internally consistent.

Rules to enforce, overriding mistaken habits in examples:
* Raw hard roots cook before tender vegetables. Start similarly sized raw potato/carrot pieces first; add zucchini near the end. If roots are precooked, only heat through; do not blindly apply raw-vegetable order. If no heat, use ready-to-eat foods; do not save opened canned-food leftovers unrefrigerated overnight. Do not introduce cooking times or water ratios inconsistent with packet directions.
* Closed refrigerator about 4 HOURS; closed full freezer about 48 HOURS; closed half-full freezer about 24 HOURS. These are approximate hold-cold windows with doors kept shut, not guarantees regardless of conditions, not 4-5 days. Move still-cold perishables to adequate alternative cooling BEFORE they warm, not after the fridge window. Do not confuse four hours of closed-fridge outage with safe time for warm food on a counter. Do not invent extra food-temperature thresholds not in the supplied notes. Never taste-test safety.
* Microbially suspect cloudy water: clarify FIRST by clean cloth or settling, rolling boil SECOND (1 minute, or 3 minutes above 6500 feet), cool protected and store covered in sanitized container LAST. Do not pour treated water through an untreated bandana or dirty bottle. Clarification is not disinfection; no claim sediment shields microbes from boiling heat. If suspect chemicals/fuel, use a different safe source. Unavailable stove/fuel is a real constraint, not permission to shorten treatment. Do not improvise stove windscreens that enclose a fuel canister or put flames beside packs.
* A tarp cannot float between trees without actual attachment/support. If cord, poles, ridge support or usable anchors are missing, ask about alternatives and explain conditional options; do not invent that they exist. Two trees alone do not hold an unsupported ridgeline. A lower roof is not inherently a pooling roof: pooling comes from slack/non-draining panels. Check available span/tarp fit and tension; protect sleeping area within roof coverage. A groundsheet is a moisture barrier, a pad is ground insulation. Fold groundsheet excess under so it stays inside rain cover. Do not put a groundsheet over the roof. Do not invent a second tarp. Keep flames away from shelter.
* Splint a pole only after unloading it. ONE break centered inside sleeve or alongside a straight stake, taped securely at both ends; never wrap a rigid stake around the pole, flex-test the break, promise original strength or promise a whole weekend regardless of load. Draw pole X and support center at the same character column. No unnecessary shock-cord disassembly.
* Pre-glued inner-tube patch: locate/mark, lightly abrade per kit, remove sanding dust and dry, center patch over hole, press without touching adhesive per kit. Do not introduce a step that recontaminates the prepared rubber. Damage at valve base or a torn sidewall may require replacement, not another patch. Do not guess glue curing time or stretch-test a patched tube outside the tyre. Do not mark a patch's edge as the center.
* Fire cone is upright /\ with kindling meeting above tinder, NOT a V or bow tie. Existing permitted fire site, small dry tinder then kindling then larger fuel with air gaps; extinction drown/stir/repeat until cold without touching ashes. Never imply a tiny fixed water quantity is always enough. No fires or camping burners in tents/rooms.
* Retain known wheel-manual constraints and correct four/five-lug sequences. No tightening by body weight, no generic torque, no driving on an underinflated spare.

For every answer mentally simulate its numbered steps and diagram from left to right or top to bottom. Diagram arrows must follow the actual procedure. Use one projection, short clear labels, and schematic/not-to-scale when appropriate. For a process, simple arrows are better than an elaborate incorrect picture; for construction show the actual supported structure. No unsupported confident improvisations.
'''
j['synthetic_data_generation_instructions']+='\n'+rules
c['synthgen'].update(train_generation_target=128,generation_iteration_size=16,generation_in_single_call=1)
c['synthgen']['mutators']=[
 {'name':'skill','values':[
 'vary raw versus precooked hard vegetables and quick-cooking vegetables; teach correct one-pot order with the actual ingredients',
 'reason about fridge versus full/half-full freezer hold-cold windows and moving still-cold food to available cooling',
 'teach correct dirty-water clarification, disinfection and protected storage; contrast microbial and suspected chemical contamination',
 'adapt tarp shelter support, tension and rain coverage to missing or changed equipment; no imaginary ridge supports',
 'show a temporary pole splint with one centered break; adapt sleeve versus straight stake and tape, preserving geometry',
 'teach pre-glued bicycle inner-tube patch preparation and centered placement, recognizing unrepairable or incompatible damage',
 'explain permitted fire fuel order, airflow and complete extinction, with correct cone geometry if drawn',
 'retain useful no-cook meal, safe campsite and wheel-change knowledge with concrete real resource limits'],
 'target_distribution':[3,3,3,3,2,2,1,1]},
 {'name':'request_shape','values':[
 'user asks how to perform a practical task without giving the answer',
 'user proposes a plan or text sketch containing one concrete sequencing or physical mistake; assistant identifies and corrects it',
 'user proposes a sound plan or text sketch; assistant confirms what is correct, with only necessary qualifications and no invented mistake',
 'two-turn conversation in which a specific resource changes or becomes unavailable; second answer must adapt without ignoring prior constraints'],
 'target_distribution':[3,3,2,2]}]
c['synthgen']['validation_instructions']+='\nRe-derive the procedure before evaluating the answer. Reject if any of these explicit requirements fails:\n'+rules
for name,obj in [('config.yaml',c),('job_description.json',j)]: (out/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
if j['task_description']!=json.loads((src/'job_description.json').read_text())['task_description']:raise ValueError('Runtime prompt changed')
plan={'parent_dataset':'b67b2dbe-cc16-485a-a64c-1ac63d11ae4b','change':'Add diverse teacher conversations targeting procedural order and resource/geometry constraints, with correct-plan counterexamples','unchanged':['base model','training hyperparameters','runtime system prompt','judge rubric','evaluation conversations'], 'test_sha256':hashlib.sha256((src/'test.jsonl').read_bytes()).hexdigest(),'smoke_new_rows':128,'full_new_rows_target':384,'review':'Blind review restored per hackathon guide because generated rows and learned answers contained errors. Memory smoke skipped: same successful model/batch/length setup.'}
(out.parent/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
print(json.dumps(plan,indent=2))
