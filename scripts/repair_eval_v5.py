"""Apply explicit review corrections to selected teacher-generated evaluation cases."""
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
RUN = BASE / "synthetic-data-generation-test/knowledge-v5"
KEEP = [1, 3, 7, 8, 10, 13, 14, 18, 19, 20, 22, 24, 26, 29, 31, 32]


def replace(text, old, new):
    if old not in text:
        raise ValueError(f"Expected correction target not found: {old!r}")
    return text.replace(old, new)


def art(text, new):
    text, n = re.subn(r"```[^\n]*\n.*?```", lambda _: "```text\n" + new.strip() + "\n```", text, flags=re.S)
    if n != 1:
        raise ValueError(f"Expected exactly one diagram, found {n}")
    return text


def main():
    raw = [json.loads(s) for s in (RUN / "output/new/test.jsonl").read_text().splitlines()]
    output, edits = [], []
    for i in KEEP:
        row = json.loads(json.dumps(raw[i-1]))
        row["messages"] = [m for m in row["messages"] if m["role"] != "system"]
        for turn, m in enumerate(row["messages"]):
            if m["role"] != "assistant":
                continue
            old = text = m["content"]
            if i == 1:
                text = replace(text, "it should hold the pole straight enough for a weekend", "it may provide a temporary support, depending on the damage and loads")
                text = replace(text, "the middle does nothing to stop the joint from hinging", "a middle wrap alone does not secure both ends")
                text = art(text, "Side view: X = break, T = tape binding both parts\npole:  ==========X==========\nstake:      [====|====]\n            T         T\nThe stake's center (|) aligns with the break (X).")
            if i == 3 and turn == 3:
                text = art(text, "Side view: stake parallel to the unloaded pole\npole:  ==========X==========\nstake:      [====|====]\n            T         T\nX = break; | = stake midpoint; T = tape around both parts.")
            if i == 7:
                text = art(text, "Order, not a scale drawing:\nCarrot + potato -> simmer -> fork-tender?\n                                | yes\n                                v\n                         add zucchini\n                                |\n                                v\n                      cook until tender")
            if i == 8:
                text = replace(text, "and the can liquid is where the tinny taste came from", "and draining and rinsing the chickpeas may improve their flavor")
                text = replace(text, "which is the source of the metallic flavor", "which may be contributing to the flavor")
            if i == 10:
                text = replace(text, "1. Let the pot of stream water sit undisturbed for 20–30 minutes so silt settles to the bottom.\n2. Pour or ladle the clearer upper water through your clean bandana into your boiling pot, leaving the muddy dregs behind. The bandana catches suspended particles; it does not kill anything.", "1. Pour raw water through the clean bandana into your pot to remove sediment.\n2. If it remains cloudy and you have another clean container, allow it to settle and decant the clearer portion, leaving sediment behind. Cloth clarification does not disinfect.")
                text = replace(text, "store it covered in a clean container", "store it covered in a clean sanitized container")
            if i == 13:
                text = re.sub(r"Fuel budgeting:.*?Boil stages at elevation:", "Save fuel by using a lid and treating the amount you need; do not shorten the three-minute rolling boil.\n\nBoil stages at elevation:", text, flags=re.S)
                text = replace(text, "if the stream ever smelled of fuel or chemicals", "if fuel or chemical contamination is suspected, even without an odor")
            if i == 14 and turn == 3:
                text = replace(text, "using your body weight on the wrench arm rather than a violent jerk", "following the vehicle manual's emergency wheel-change procedure")
                text = replace(text, "Firm means tight enough that the wheel won't shift — typically a solid pull with both hands on the wrench.", "Feel is not a measurement of torque. Follow the manual and arrange a torque check; if you cannot secure the wheel as instructed, get assistance before driving.")
            if i == 18:
                text = replace(text, "Half-full doesn't dramatically extend this — the fridge relies on cold air, not thermal mass, so don't count on extra hours.", "Do not extend this guideline based only on how full the fridge looks.")
                text = replace(text, "half the thermal mass, half the time", "a guideline for an initially frozen, closed freezer")
                text = re.sub(r"A freezer thermometer.*?Here's a way", "Use actual food-temperature measurements and official food-safety guidance when deciding what can be retained or refrozen; the clock alone is not a guarantee.\n\nHere's a way", text, flags=re.S)
            if i == 20 and turn == 3:
                text = replace(text, "Wire-brush the rust off the stud threads and the nut threads until they run more freely.", "Have corroded or damaged fasteners assessed before using the trailer; do not force gritty nuts onto studs.")
                text = replace(text, "If you have an anti-seize or light lubricant, a very thin coat on the threads helps—but note that a lubricated thread tightens more for the same effort, so if your manual gives a dry-thread torque value, a torque wrench matters even more now. If you don't know, a minimal coat is the safer choice.", "Do not add lubricant or anti-seize unless the manufacturer's procedure specifically calls for it. Lubrication changes the torque/clamping relationship; an unknown specification is a reason to get help, not guess.")
                text = replace(text, "full effort", "manufacturer's specified torque")
                text = replace(text, "after the final pass, re-check each nut in the same order once the trailer has been towed a short distance", "follow the manufacturer's re-check instructions after damaged hardware has been properly addressed")
            if i == 22:
                text = replace(text, "You can still build an A-frame without ridgeline cord by draping the tarp over a pole or by anchoring the tarp's own edge-line over a branch, but let me first show you the shape you're aiming for, then the no-cord workaround.", "An A-frame needs a supported ridge. You haven't listed cord or a suitable ridge pole, so first check whether either is available. Here is the shape and the procedure if you can provide a sound, stable ridge support.")
                text = replace(text, "or running the tarp's own edge over a low branch at the right height", "if the pole and supports are stable and suitable; otherwise obtain appropriate cord or choose another shelter")
            if i == 24:
                text = replace(text, "that's almost certainly the cause", "that can certainly channel rain underneath, although runoff from the site can also contribute")
                text = art(text, "Cross-section at ONE lower roof edge; slopes down to right\n\nBEFORE: exposed sheet catches roof runoff\n       roof \\\n             \\  rain\n              \\  v\n  [pad]__________________  groundsheet extends outside\n                       water can run under the pad\n\nAFTER: excess folded UNDER inside the covered footprint\n       roof \\\n             \\\n              \\  v rain reaches ground\n  [pad]_______|      .\n        <-----  excess folded beneath the sheet")
            if i == 29:
                text = art(text, "Cone fire, schematic side view\n             /|\\\n            / | \\\n           /  |  \\   small kindling, gaps for air\n          / tinder\\\n_________/_________\\_________ fire-ring ground\nAdd larger fuel only after the kindling burns well.")
            if i == 31 and turn == 3:
                text = replace(text, "You can work with close-together trees — just accept a smaller, lower shelter and keep the interior snug rather than spacious.", "First check that the tarp can actually fit and be tensioned between those anchors without folds that collect water. If it cannot, choose different supports or a different pitch. If it fits, keep the shelter low and adequately tensioned.")
            if i == 32:
                text = replace(text, "Your 10 liters should be plenty for a ring-sized fire if you pour gradually rather than dumping it all at once — a fast dump tends to run off instead of soaking in.", "Do not assume ten liters is enough: the quantity needed depends on the remaining fuel, embers and conditions. Pour carefully and repeat until every part is cold.")
            m["content"] = text
            if text != old:
                edits.append({"source_row":i,"message_index_without_system":turn,"before":old,"after":text})
        output.append(row)
    dest = RUN / "reviewed"
    dest.mkdir(parents=True,exist_ok=True)
    (dest / "test.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in output))
    (dest / "corrections.json").write_text(json.dumps({"source_rows":KEEP,"edits":edits,"use":"Small development evaluation; not an expert-certified or organizer benchmark. Rubric is reference-free; compare base and tuned identically."},ensure_ascii=False,indent=2)+"\n")
    print({"reviewed_cases":len(output),"corrected_messages":len(edits)})


if __name__ == "__main__":
    main()
