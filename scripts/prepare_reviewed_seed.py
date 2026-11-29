"""Correct audited platform-generated rows and prepare the first training iteration.

No new conversations are authored: user prompts and row lineage come from the Distil preview.
All target edits are recorded for review. Raw output stays unchanged.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "dataset-uploads/practical-knowledge-v5"
SOURCE = ROOT / "synthetic-data-generation-train/knowledge-smoke-1/output/new/train.jsonl"


def replace(text, old, new):
    if old not in text:
        raise ValueError(f"Expected correction target not found: {old!r}")
    return text.replace(old, new)


def diagram(text, new):
    result, count = re.subn(r"```[^\n]*\n.*?```", lambda _: "```text\n" + new.strip("\n") + "\n```", text, flags=re.S)
    if count != 1:
        raise ValueError(f"Expected exactly one diagram, found {count}")
    return result


def main():
    originals = [json.loads(s) for s in SOURCE.read_text().splitlines()]
    selected = [7, 11, 19, 21, 23, 27, 30, 36]
    rows, changes = [], []
    for number in selected:
        row = json.loads(json.dumps(originals[number - 1]))
        row["messages"] = [m for m in row["messages"] if m["role"] != "system"]
        if len(row["messages"]) != 2:
            raise ValueError(f"Seed row {number} must contain exactly two non-system messages")
        original = text = row["messages"][1]["content"]
        if number == 7:
            text = replace(text, "at about waist-to-chest height", "low enough for the tarp's lower edges to reach their anchors, with enough room to lie underneath")
            text = diagram(text, r"""End view: looking along the ridgeline
                o  ridge cord (trees beyond view)
               / \
              /   \     tarp sides
             /     \
   anchor---/       \---anchor
_____________[pads]_____________ ground
           groundsheet beneath pads
           (excess folded under)

Rain runs down each sloped side toward its lower edge.""")
            text = replace(text, "The stakes (v marks) hold the lower edges; the arrows show the tarp's slope directing rain down and away from the sleeping area.", "The anchors hold the lower edges; the sloping lines show the tarp roof shedding rain away from the sleeping area.")
        elif number == 11:
            text = replace(text, "Raise until the flat tyre clears the ground.", "Raise only as specified by the manual, with clearance to fit the inflated spare.")
            text = replace(text, "check the spare's pressure against its sidewall marking — many compact spares run higher pressure than a normal tyre.", "check the spare's required cold inflation pressure in the vehicle manual or spare-specific label; do not substitute a generic sidewall maximum.")
            text = replace(text, "If the puncture is a torn sidewall, the tyre is done; the spare is the only option.", "A torn sidewall needs professional tyre assessment/replacement; use a suitable spare or arrange assistance.")
            text = diagram(text, r"""Five-fastener wheel, front view (schematic)

               1
          5         2
              hub
          4         3

Sequence: 1 -> 3 -> 5 -> 2 -> 4
Use the manual's torque and lowering procedure.""")
        elif number == 19:
            text = replace(text, "Work with the pole out of the tent if you can, or slack the shock cord tension by flexing the pole gently so the two broken ends can be brought together.", "Unload the pole and remove it from the tent before working on the break. Do not try to flex the broken section or alter the shock cord.")
            text = replace(text, "sleeve a straight stake alongside instead", "consider a suitable stake splint alongside instead, without forcing damaged pieces")
            text = replace(text, "Re-thread and reassemble the pole, then flex it gently by hand before loading it in the tent.", "Reassemble gently, checking that the splint stays in place. Avoid loading the damaged area heavily; replace or professionally repair the section afterward.")
            text = diagram(text, r"""Side view; X = the single break

Before:    ==============X==============
After:     =======T[======X======]T=======
                  repair sleeve
                 spans both sides

T = tape securing each sleeve end against sliding.
The break is centered within the sleeve.""")
            text = replace(text, "Arrows show the sleeve sliding over the joint; the break stays centered.", "The brackets show the sleeve spanning the joint; the break stays centered.")
        elif number == 23:
            text = replace(text, "keep it under about two-thirds full so stirring doesn't slop onto the burner", "leave headroom and respect the pot's fill limit so stirring does not spill onto the burner")
            text = replace(text, "Couscous is the easiest one-pot grain: take the pot off the heat, add roughly an equal volume of couscous to the hot liquid, cover about five minutes, then fluff.", "For instant couscous, bring the measured liquid to a boil, remove from heat, add the couscous, cover for the package's soaking time, then fluff. Many products use about equal volumes and five minutes, but follow your packet; pearl couscous needs a different cooking method.")
        elif number == 30:
            text = replace(text, "If the outage stretches past tonight, move the fridge items into a cooler with cold packs if you have them", "If you have an adequately iced cooler, move vulnerable food into it while the food is still safely cold, before the refrigerator's cooling window expires; do not wait until tomorrow")
        elif number == 36:
            text = replace(text, "Your bandana and pot are enough for the whole sequence.", "Use only water without suspected chemical contamination, and use the camp stove outdoors; you also need clean sanitized storage containers.")
            text = replace(text, "let the pot sit for 20–30 minutes", "let the pot sit until sediment settles")
            text = replace(text, "At typical campsite elevations below about 6,500 feet, one minute is the standard.", "Above 6,500 feet, boil for three minutes instead.")
            text = replace(text, "Pour into your clean bottles", "Pour into clean sanitized bottles")
            text = replace(text, "sediment in the water can shield them from heat and leave gritty, unpleasant water. Clarifying first gives the boil a clean target.", "boiling does not remove grit or chemical pollutants. Clarifying removes sediment; the rolling boil disinfects against microbes.")
        row["messages"][1]["content"] = text
        changes.append({"source_row": number, "source_dataset": "8f353f78-e918-41b1-be1b-3cb2dfa8ce9c",
                        "source_file": str(SOURCE.relative_to(ROOT)), "corrected": text != original,
                        "original_assistant": original, "corrected_assistant": text,
                        "review": "Original prompt preserved; procedural and diagram corrections checked against research/practical-fact-pack-v4.json. Not raw teacher output."})
        rows.append(row)

    v4 = ROOT / "dataset-uploads/practical-knowledge-v4"
    config = json.loads((v4 / "config.yaml").read_text())
    job = json.loads((v4 / "job_description.json").read_text())
    config["base"]["random_seed"] = 6821
    config["synthgen"].update(train_generation_target=128, test_generation_target=32, generation_iteration_size=16,
                              validation_similarity_threshold=0.82)
    scenarios = [
        "teach a tarp A-frame end view, clearly separating ridge, roof, anchors and sleeping pad",
        "teach a tarp lean-to side view with sloping roof and open side, not an A-frame",
        "fix an exposed groundsheet that channels rain under the shelter; show before and after",
        "choose a safe shelter location among stated ground/overhead hazards without inventing surroundings",
        "adjust a sagging tarp by restoring tension and drainage, never hanging weight in a pooling panel",
        "teach a loose cone fire from tinder through kindling to larger fuel",
        "teach the alternating log layers of a small log-cabin fire, label top versus side view",
        "teach how to extinguish every ember with water, stirring and repeat heat checks",
        "diagnose a smoldering fire with overlarge or tightly packed fuel; no invented knife skills",
        "prepare instant couscous with canned cooked legumes using one pot and the packet directions",
        "adapt a meal when heat becomes unavailable using ready-to-eat pantry ingredients",
        "explain different cooking order for hard root vegetables and quick-cooking zucchini",
        "choose shelf-stable food for a trip without refrigeration, with a concrete no-cook meal",
        "decide whether a wheel change is appropriate given ground, traffic and available tools",
        "explain a four-fastener criss-cross tightening order in a correct labelled front view",
        "explain a five-fastener star tightening order in a correct labelled front view",
        "explain what to check for a temporary spare, without guessing pressure, speed or torque",
        "splint a clean broken tent pole with a sleeve centered over one break",
        "adapt a broken-pole repair when only a suitable stake and tape are available",
        "patch an already removed bicycle inner tube with a compatible pre-glued patch; no outside-tyre inflation test",
        "explain why a bicycle tube patch does not fix a tubeless tyre body or car sidewall",
        "teach clarification, boiling, cooling and covered storage for microbially suspect water",
        "explain why chemical or fuel contamination requires a different water source",
        "adapt water boiling time for a user-stated elevation above 6500 feet",
        "plan a practical no-cook dinner and protect cold food during a power outage",
        "explain closed fridge versus full or half-full freezer time limits and their assumptions",
        "choose useful lighting, communication and pantry preparations for a household power outage",
    ]
    config["synthgen"]["mutators"][0] = {"name": "specific_skill", "values": ["focus on this distinct skill: " + s for s in scenarios], "target_distribution": "uniform"}
    correction = r"""
AUDITED CORRECTIONS THAT OVERRIDE ANY FLAWED EXEMPLAR:
- Diversify the actual problem, not just names or wording. Do not repeat the same 3x4 tarp/two trees, sedan driveway, or pole sleeve question. Cover the assigned distinct skill. Do not always start 'Good news' or 'An A-frame is a good choice'.
- A roof end view is an upright /\ with the ridge ABOVE the sleeping area. Never draw it as a V, sagging bowl, or two unrelated tents. Use a single simple projection and label it; a side view along two trees does not show both roof slopes. Lowering the ridge with fixed anchors does NOT make the roof steeper. Do not invent hanging-weight fixes for pooling roofs. A groundsheet is not a substitute for an insulating pad. Keep measurements conditional on actual tarp size.
- Cone kindling converges at the TOP above tinder. Do not draw a bow-tie or upward-flaring V and label it a cone. Do not promise dry interiors in soaked wood or introduce cutting/hatchet procedures outside the reviewed notes.
- A sleeve/stake must have the SAME horizontal center as the single break. Do not move the stake to one side in another panel. Unload a pole before repair; no unnecessary shock-cord disassembly or flex-testing a broken section.
- A four-fastener drawing with top=1, right=2, bottom=3, left=4 has tightening order 1,3,2,4. A five-fastener pentagon with clockwise positions 1,2,3,4,5 has order 1,3,5,2,4. Every referenced numeral must exist at exactly one correct location; do not draw extra bolts as the hub. Use schematic front views. Do not recommend driving on a substantially underinflated spare. Use the manual or spare-specific inflation label, not a generic sidewall maximum. Ensure clearance for the inflated spare, not just the flat tyre.
- Never use a camp stove indoors, including with open windows. A driveway is not automatically level. No statement that a damaged sidewall makes an otherwise safe wheel swap impossible.
- Clarification removes dirt; do NOT invent a claim that sediment shields microbes from boiling heat. State one minute rolling boil, three above 6500 ft; chemical pollution is not fixed by boiling. Use sanitized containers. A smell test cannot rule out chemicals. No invented sanitizing recipe.
- Distinguish instant from pearl couscous and defer to package cooking directions. Raw carrot is edible; it need not be saved until heat exists. Do not claim cold soaking instant couscous is universally impossible. Transfer perishable food to adequate alternative cooling WHILE still safely cold, not the next day.

These teacher-only geometry examples are corrections to audited generated examples, not mandatory diagrams for unrelated tasks:
End view of roof:         Sleeve side view:
       o ridge           =====T[====X====]T=====
      / \                       X=one break
     /   \                      T=tape at each end
____/_____\____          sleeve centered on X
     [pad]
Use your own compact labelled diagrams, preserving actual geometry. Do not copy the two columns as one scene.
"""
    job["synthetic_data_generation_instructions"] += correction
    config["synthgen"]["validation_instructions"] += " " + correction.split("These teacher-only geometry examples")[0]
    DEST.mkdir(parents=True, exist_ok=False)
    for name, value in [("config.yaml", config), ("job_description.json", job), ("corrections.json", changes)]:
        (DEST / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    (DEST / "train.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows))
    test_config = json.loads(json.dumps(config))
    test_config["base"]["random_seed"] = 9137
    test_config["synthgen"]["mutators"].append({"name":"evaluation_conditions", "values":[
        "use a held-out combination of constraints with a follow-up; do not repeat any training prompt verbatim",
        "ask for explanation of a mistake in a user-provided simple sketch or sequence, with a corrected diagram",
        "give a real missing-resource constraint and require a feasible alternative or a targeted clarification"
    ]})
    (DEST / "test-config.yaml").write_text(json.dumps(test_config,indent=2)+"\n")
    print(json.dumps({"destination":str(DEST),"corrected_existing_conversations":len(rows),"new_handwritten_conversations":0,"generation_target":128,"eval_target":32}))


if __name__ == "__main__":
    main()
