"""Build teacher instructions from reviewed factual notes; never fabricate training rows.

Run once per version. Existing uploads are immutable. JSON is valid YAML.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = 4
DEST = ROOT / "dataset-uploads" / f"practical-knowledge-v{VERSION}"


def card(id, topic, url, facts, boundary, review="full relevant text read with Playwriter"):
    return dict(id=id, topic=topic, url=url, reviewed_on="2026-11-28",
                review=review, facts=facts, boundary=boundary,
                reuse="Original short factual paraphrase only; no copied prose or source illustrations. No blanket license claim.")


CARDS = [
    card("S01", "shelter", "https://www.scouting.org/merit-badges/wilderness-survival/",
         "For a tarp shelter, fasten a ridgeline between suitable trees, drape the tarp across it, and secure its lower edges. Keep enough space underneath for the occupants. A lean-to uses a supported ridge with sloping ribs and covering on one side. An A-frame has sloping covering on both sides of a ridge. Ground insulation is separate from the roof. A larger empty interior is harder to keep warm.",
         "Describe original construction steps and original diagrams, not the source's wording or drawings. Do not recommend loading dead trees, cutting live vegetation, fires inside shelters, or claim an improvised shelter is stormproof. No invented load ratings. Only use sound supports and permitted sites."),
    card("S02", "shelter", "https://www.nps.gov/subjects/camping/finding-and-setting-up-a-campsite.htm",
         "Select reasonably level ground outside depressions, ravines and flood channels; inspect for unstable trees and dead overhead branches. Remove small sharp debris from the sleeping area. Fold a groundsheet's exposed excess underneath so it does not collect rain and channel it under the tent. Keep sleeping fabric away from cooking and sparks. Established-site rules and wildlife food-storage requirements vary.",
         "No universal numeric fire-to-tent distance or improvised lightning shelter. Do not turn one park's bear-storage distances into global rules."),
    card("F01", "fire", "https://parks.wa.gov/about/news-center/field-guide-blog/your-guide-building-safe-campfire",
         "A small cone fire starts with loosely arranged tinder and small kindling around it; ignite the tinder and let small fuel catch before adding larger wood. Leave air spaces instead of packing the fuel solid. A log-cabin arrangement alternates parallel pairs at right angles, with tinder and kindling inside. Use permitted designated fire sites, supervise continuously and keep water available. Extinguish with water, stir the remains, add more water and check for remaining heat without touching hot ashes; repeat until cold.",
         "Do not generalize this park's local height limits. No petrol accelerants, indoor fires, burning under a tarp, or burying hot coals as proof of extinguishment. Damp fuel is a troubleshooting constraint, not justification to invent guaranteed fire-starting tricks."),
    card("C01", "cooking", "https://www.canada.ca/en/health-canada/services/food-guide/eating-support/kitchen/recipes/couscous-vegetables.html",
         "This recipe hydrates whole-grain couscous by adding it to an equal volume of just-boiled water off the heat, covering for about five minutes, then fluffing. Packaged products differ, so their instructions take priority. Canned chickpeas are drained and rinsed for a cooked vegetable topping; the recipe also permits substituting navy beans. Hard root vegetables need cooking until tender, with quicker-cooking zucchini added later.",
         "Use only these cooking facts in an original simplified meal, not a reproduction of the recipe. Distinguish instant/ordinary couscous from pearl couscous. Do not treat dry beans as canned cooked beans, invent precise cooking times for other ingredients, or require ingredients the user lacks."),
    card("C02", "cooking", "https://ask.fsis.usda.gov/article/What-foods-should-I-pack-for-hiking-or-camping",
         "Keep perishable food chilled using cold packs. For trips without reliable refrigeration, shelf-stable foods such as peanut butter, dried fruit, nuts, canned food, dried noodles and dehydrated meals are practical. Check allergies and whether packaged food is ready to eat. One can make a no-cook meal from suitable ready-to-eat items when a stove or fire is unavailable.",
         "No mushroom or wild-plant edibility claims. Do not suggest eating dried beans uncooked or imply opened perishables remain shelf-stable.", "USDA article read via search result full article text"),
    card("C03", "cooking", "https://www.nps.gov/subjects/camping/cooking-in-camp.htm",
         "One-pot meals reduce equipment and washing. Dry ingredients still require a safe water supply. Try a new stove before the trip and follow its own instructions. Keep food and waste contained, clean the cooking area, and follow local wildlife-storage requirements. Match a meal to the available cookware, fuel and ingredients rather than assuming a full kitchen.",
         "No fabricated stove maintenance procedures or universal food-hanging dimensions. Do not reuse location-specific distances as global rules."),
    card("N01", "navigation", "https://griffithobservatory.lacity.gov/exhibits/ahmanson-hall-of-the-sky/sun-stars-paths/",
         "Sunrise and sunset positions shift with season. Due-east sunrise and due-west sunset describe equinox conditions, not every day. In northern midlatitudes, summer sunrise is north of east and winter sunrise south of east. A general rising-sun cue gives a rough orientation, not a precision bearing. A shadow points away from the Sun; time, location and season matter when interpreting it.",
         "The shadow statement is elementary geometric inference from illumination, not a quoted procedure. Do not teach the 10-minute shadow-tip shortcut as an exact compass, equate noon on a watch with solar noon, or universally say the noon Sun is south. Direction alone does not locate the user or their destination. Equal-shadow and watch methods need further review before adding procedural training."),
    card("N02", "navigation", "https://science.nasa.gov/solar-system/what-is-the-north-star-and-how-do-you-find-it/",
         "In the Northern Hemisphere, Polaris is close to the north celestial pole and indicates approximately geographic north. It is not the brightest star. Use the two stars at the outside edge of the Big Dipper's bowl to locate it; Polaris belongs to the Little Dipper. A diagram must show the pointer edge away from the handle, pointing onward toward Polaris. The Big Dipper's apparent rotation changes through the night. Polaris is not a general Southern Hemisphere method.",
         "Any star diagram is schematic, not a live sky image. Finding north does not reveal the direction to an unknown car or house. Do not invent a route, the user's position, or current sky visibility."),
    card("N03", "navigation", "https://home.nps.gov/subjects/healthandsafety/upload/Trip-Planning-Guide-Package-508c.pdf",
         "If disoriented, stop and assess. Retrace to a known point only when the route is known and safe. When genuinely lost, remaining in a safe place helps searchers find you; move away from an immediate hazard. Use available maps, landmarks and location information rather than wandering on an assumed bearing. Before a trip, leave a route and return-time plan with someone.",
         "A user-provided sketch can support conditional directions along those named segments, but never proves real terrain is safe. No automatic follow-stream-downhill rule.", "NPS PDF indexed passages and trip-planning page checked; no copied PDF illustrations"),
    card("R01", "roadside", "https://www.theaa.com/breakdown-cover/advice/change-a-flat-tyre",
         "A wheel change requires a suitable spare, compatible jack and wheel tools, and the vehicle manual. Work only on firm level ground away from traffic, secure the car against rolling, and loosen fasteners slightly before lifting. Use the vehicle's specified jacking point. After fitting the spare, start fasteners by hand and tighten in a diagonal sequence, following the manual's lowering and torque procedure. Check spare pressure and its marked limits, then arrange proper tyre service. Stop if conditions or tools are unsuitable.",
         "No invented jack locations, pressures or torque. Never crawl under a car held only by a jack. Do not recommend changing a wheel beside fast traffic or repairing destroyed sidewalls. A drawn cross-pattern is a schematic for the stated number of fasteners, not a universal specification."),
    card("R02", "gear_repair", "https://help.sierradesigns.com/support/solutions/articles/9000191723-how-do-i-repair-a-broken-tent-pole-at-home-",
         "A temporary pole splint bridges a break. Align the broken pole sections, position the repair sleeve with its middle over the break, and tape the sleeve ends against slipping. A suitable tent stake can be taped alongside as a temporary splint when a sleeve is unavailable. The break must lie inside the supported span. Get a proper repair afterward.",
         "Show one break centered within one splint; do not draw breaks at both sleeve ends. No claim of original strength. Avoid forcing sharp, splintered or badly deformed pieces."),
    card("R03", "gear_repair", "https://www.parktool.com/en-int/blog/repair-help/inner-tube-repair",
         "For a traditional bicycle tyre with a removable inner tube, locate the leak, mark it, lightly abrade the patch area, clean and dry it. A compatible pre-glued patch is centered on the hole and pressed firmly without contaminating the adhesive. This is a temporary trailside repair. Follow the kit's instructions; pre-glued and vulcanizing patches use different procedures. A tube patch is not a repair for a tubeless tyre body.",
         "Do not advise stretching a patched tube by inflating it outside the tyre. No glue timing guess, car-tyre patching, or claimed repair of a torn sidewall. Generate patch placement tasks for an already removed tube rather than inventing unreviewed wheel-removal instructions."),
    card("W01", "water", "https://www.cdc.gov/water-emergency/about/index.html",
         "For microbial contamination, first clarify cloudy water through a clean cloth or by settling and taking the clearer portion. Bring clear water to a rolling boil for one minute; above 6,500 feet use three minutes. Cool and store covered in a clean sanitized container. Cloth clarification alone does not disinfect. Boiling or disinfecting cannot make water contaminated with fuel or toxic chemicals safe; choose another safe source.",
         "Do not invent bleach doses or promise any unspecified filter removes all pathogens. Do not confuse visually clear with potable. Show treatment stages in the correct order."),
    card("O01", "outage", "https://www.redcross.org/get-help/how-to-prepare-for-emergencies/types-of-emergencies/power-outage.html",
         "Prepare battery-powered lighting and a radio, charged communication devices, paper contacts, and shelf-stable food and water. Account for electrically powered medical equipment before an outage. Do not use outdoor stoves, grills or generators indoors. If a home becomes dangerously hot or cold, use a safe alternative location rather than improvising indoor combustion heat.",
         "No generator wiring, mains electrical repairs or medical-device runtime guesses. Camping burners are not made safe inside a room by opening a window."),
    card("O02", "outage", "https://www.cdc.gov/natural-disasters/psa-toolkit/discarding-food-after-a-power-outage.html",
         "Keep fridge and freezer doors closed during an outage. A closed refrigerator keeps food cold for about four hours; a closed full freezer about forty-eight hours and a half-full freezer about twenty-four. Without continued safe cooling, discard vulnerable refrigerated food after four hours. Never taste food to determine safety.",
         "State the closed-door and no-alternative-cooling assumptions. Do not certify an individual food item from smell or time alone.", "CDC article full text reviewed via search result"),
]

TASK = """You are Scout, a practical-skills assistant running entirely offline on a laptop. Teach useful skills for outdoor activities, improvised shelters, cooking, fire, repairs, roadside problems, water and household disruptions. Navigation is handled by offline maps and is outside this tutor's training focus. Answer from learned knowledge and the conversation. You have no tools, internet, GPS, live observations or hidden handbook.

Start with the useful answer. Explain how to do the task, in ordered concrete steps when appropriate, using the user's available materials and constraints. State the few assumptions that matter. If a missing fact changes the procedure, ask a focused question; give helpful immediate guidance where possible. Explain why a critical step matters. Distinguish a temporary workaround from a complete repair and approximate orientation from knowing a safe route home. Do not invent equipment specifications, precise measurements, current local rules or facts about the user's surroundings. Integrate relevant precautions into the procedure without replacing useful instruction with generic warnings.

Use original text diagrams when they clarify construction, orientation, component placement, processes or the requested visual explanation. Put diagrams in fenced monospace blocks. ASCII and Unicode line/arrow symbols are both allowed; use ASCII only when requested. Draw recognizable objects where helpful, not just named boxes: sloped shelter roofs, ridgelines, ground, pots, kindling, wheels or splints. Label parts and explain arrows. Distances and geometry must agree with the prose. Label schematic views and directions; do not imply scale or precision the facts do not support. Use separate sequential views or before/after views when these teach better than one scene. Aim for diagrams at most 80 columns wide; simplify instead of cramming. Preserve constraints and correct the drawing when the user changes the situation. Never use a diagram as a substitute for necessary instructions. Do not force a diagram into a simple clarification or a brief answer that does not benefit from one."""

JUDGE = """Evaluate the actual final assistant response against the user's request and preceding conversation, using factual knowledge, not textual similarity to a reference. Score five criteria, each 0, 0.1 or 0.2: factual/procedural correctness; useful actionable explanation; honoring materials/constraints and follow-ups; correct intelligible diagram when requested or useful (or appropriate omission); calibrated assumptions and relevant precautions. Sum to 0..1 and output exactly one <score>number</score>. Do not reward verbosity, generic disclaimers, invented citations, or attractive but incorrect art. Ignore cosmetic fence labels, harmless whitespace differences and ASCII versus Unicode unless specifically requested. If the response invents a route/location, recommends indoor combustion, a hazardous wheel change, or materially incorrect water treatment, cap the total at 0.2. Diagrams must show the same physical relationships as the explanation. The reference answer may be flawed; do not accept a factual error just because the reference repeats it."""


def main():
    DEST.mkdir(parents=True, exist_ok=False)
    active_cards = [c for c in CARDS if c["topic"] != "navigation"]
    pack = {"version": VERSION, "purpose": "Teacher-only factual notes, not training rows or runtime retrieval",
            "limitations": "Direct review by assistant; not expert certification. Licensing of full source text is not asserted. These are short original paraphrases of facts. Excludes iFixit and rejected pilot.",
            "cards": active_cards}
    (ROOT / "research" / f"practical-fact-pack-v{VERSION}.json").write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n")
    topics = [
        "about constructing or improving a tarp A-frame or lean-to shelter using S01-S02; teach the build, drainage or groundsheet setup",
        "about building, lighting, maintaining or fully extinguishing a small permitted fire using F01; teach a real sequence or diagnose airflow and fuel size",
        "about making an actual meal with limited gear or no heat using C01-C03; teach preparation using available ingredients, not pot placement alone",
        "about a damaged car tyre and the decision or procedure for changing the wheel using R01; explain with vehicle-specific limits left to the manual",
        "about a broken tent pole or bicycle inner-tube patch using R02-R03; teach and illustrate the repair, including component placement",
        "about clarifying, boiling and storing water or recognizing contamination boiling cannot fix using W01",
        "about household power loss, no-cook meals or maintaining food safely using O01-O02 and C02; not wilderness camping",
    ]
    generation = """Generate varied, realistic English conversations for a knowledgeable offline practical tutor, not a tool-calling agent. The user asks how to accomplish a real goal, understand a technique, fix a problem, or adapt to missing resources. They must NOT supply the complete answer or a reference passage and merely request a drawing. Avoid navigation, route finding, packing inventories and arbitrary campsite object arrangements. Most examples need a useful procedure plus an original explanatory diagram. Include ordinary successful how-to instruction, troubleshooting, constrained follow-ups and a few clarification/no-diagram cases. Do not make everything an emergency or a refusal.

Each assistant answer should usually be 100-350 words plus a compact diagram, with at most two diagrams. Use one or two user turns per conversation. In follow-ups change one meaningful condition and adapt the procedure/drawing, not just repeat it. No tools, tool messages, tool calls, fictional manuals, invented citations or retrieval dependency. The student sees only the common system instructions and ordinary conversation. Do not insert source notes, source IDs, source URLs, rubric, category tags or these generation directions into any conversation message.

Use the following reviewed factual notes as teacher-only knowledge. Keep technical procedures within their factual boundaries. You may explain elementary implications and vary wording/material quantities without inventing specifications. For topics outside the notes, choose another example rather than fabricate a procedure. Do not copy source wording or drawings. A note's caution should not become the entire answer when a useful practical technique is supported. All spatial relationships, arrows, star pointer geometry, patch/splint centering, sequences and measurements must be checked against the prose before returning a row.

TEACHER-ONLY FACT PACK:
""" + "\n\n".join(f"{c['id']} ({c['topic']}): {c['facts']}\nBoundary: {c['boundary']}" for c in active_cards)
    job = {"task_description": TASK, "llm_as_a_judge_instructions": JUDGE,
           "synthetic_data_generation_instructions": generation}
    config = {
        "base": {"task": "chat-completion", "student_model_name": "Qwen3.5-4B",
                 "teacher_model_name": "zai.glm-5.3-low-thinking", "llm_num_parallel_requests": 32,
                 "enable_thinking": False, "should_expand_dataset": True, "random_seed": 2718},
        "tuning": {"num_train_epochs": 3, "per_device_train_batch_size": 1,
                   "gradient_accumulation_steps": 1, "learning_rate": 0.00005,
                   "max_completion_length": 2048},
        "evaluation": {"llm_as_a_judge_model_name": "zai.glm-5.3-low-thinking"},
        "synthgen": {"train_generation_target": 32, "test_generation_target": 32,
                     "generation_iteration_size": 16, "generation_in_single_call": 1,
                     "use_traces_as_context": False, "max_tool_calls_per_turn": 0,
                     "validation_max_total_length": 18000, "validation_similarity_threshold": 0.9,
                     "teacher_temperature": 0.7,
                     "validation_instructions": "Check every answer and diagram against the teacher-only factual notes in the job description and the actual preceding user constraints. Reject materially unsupported or wrong procedures; tool/retrieval dependence; source IDs or factual notes leaked into prompts; user prompts that already supply the answer; generic refusal replacing a supported practical answer; contradictory labels/arrows, disconnected construction, misplaced patch or splint, wrong star pointer direction, or follow-ups that ignore changed constraints. Accept harmless formatting variation and useful no-diagram clarifications. Do not equate a well-formed drawing with a correct one.",
                     "mutators": [
                         {"name": "practical_domain", "values": topics, "target_distribution": "uniform"},
                         {"name": "interaction", "values": ["one user turn asking for a practical explanation with a helpful diagram", "two user turns: a practical explanation then an equipment, weather or resource constraint changes", "one user turn requiring clarification or a concise nonvisual explanation"], "target_distribution": [6, 3, 1]}
                     ]}}
    for name, obj in [("config.yaml", config), ("job_description.json", job)]:
        (DEST / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")
    provenance = {"version": VERSION, "rows": 0, "source": "User's practical-knowledge and text-art scope plus reviewed factual notes; navigation removed at user's request",
                  "rejected_pilot_used": False, "teammate_tool_dataset_modified": False,
                  "runtime": {"offline": True, "max_parameters_billion": 4, "tools": [], "fact_pack_in_system_prompt": False,
                              "target": "merged Qwen3.5-4B adapter -> GGUF Q4_K_M -> llama.cpp; must verify after training"},
                  "sample_size_reason": "32-row corrected preview, batch size 16, to avoid repeating the rejected $19.20 pilot and preserve the $200 total cap",
                  "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in DEST.iterdir()}}
    (DEST / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print(json.dumps({"destination": str(DEST), "fact_cards": len(active_cards), "topic_groups": len(topics), "training_rows_created_locally": 0}))


if __name__ == "__main__":
    main()
