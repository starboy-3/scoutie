"""Repair independently reviewed defects in existing platform-generated answers only."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path('synthetic-data-generation-train/iteration-3-kimi-smoke')
source = ROOT / 'output/train.jsonl'
rows = [json.loads(line) for line in source.read_text().splitlines()]
changes = []


def edit(row, turn, fn, reason):
    messages = [m for m in rows[row - 1]['messages'] if m['role'] != 'system']
    target = messages[turn]
    if target['role'] != 'assistant':
        raise ValueError('Repair must target an assistant answer')
    before = target['content']
    after = fn(before)
    if after == before:
        raise ValueError(f'Repair did not change {row}:{turn}')
    target['content'] = after
    changes.append({'row': row, 'turn': turn, 'reason': reason,
                    'before_sha256': hashlib.sha256(before.encode()).hexdigest(),
                    'after_sha256': hashlib.sha256(after.encode()).hexdigest()})


def replace(old, new):
    def apply(text):
        if old not in text:
            raise ValueError('Expected repair text missing: ' + old)
        return text.replace(old, new)
    return apply


guy_diagram = r'''```text
End view, schematic; ridge cord runs between the trees
               R
              / \
             /   \       roof panels
            E     E      tarp eaves
           / [bed] \     guy lines below E
__________S_________S__________ ground

R = supported ridge; S = stakes AT ground level
Two of four eave anchors shown. Bed stays inside the eaves.
Separate layer key, bottom to top:
ground -> tucked groundsheet -> foam pad -> sleeper
```'''

direct_diagram = r'''```text
End view along the supported ridge; not to scale
               R
              / \
             /   \
            /[you]\
           / [pad] \
__________S__=====__S__________ ground

R = ridge supported by the cord between the trees
S = tarp corners staked directly at ground level
===== = groundsheet under the pad, inside the roof
Two of the four corner stakes shown; no extra guys assumed.
Bottom to top: ground -> groundsheet -> foam pad -> sleeper
```'''

for number in (254, 260, 273):
    edit(number, 1, lambda text: re.sub(r'```[^\n]*\n.*?```', lambda _: guy_diagram, text, flags=re.S),
         'Put stakes on ground, eaves above ground, guys between them, bedding inside roof; separate layer key.')
edit(296, 1, lambda text: re.sub(r'```[^\n]*\n.*?```', lambda _: direct_diagram, text, flags=re.S),
     'Keep pad and groundsheet inside roof and depict the supplied directly staked corners without extra guys.')
edit(273, 1, replace('Add the foam pad, then your sleeping bag.', 'Put the foam pad above the groundsheet and sleep on the pad.'),
     'Remove unlisted sleeping bag.')

edit(164, 1, lambda text: 'You did not list a lid or suitable cover, or a way to measure liquid. Do you have those? The packet requires a covered rest. The corrected one-pot sequence below is conditional on having a suitable cover and a way to measure the packet amounts; do not assume an uncovered rest is equivalent.\n\n' + text.replace('cook the raw carrot, covered,', 'cook the raw carrot'),
     'Identify missing cover and measuring capability before prescribing packet-specific covered hydration.')

edit(202, 1, replace('1. Pitch on the existing surface without digging or cutting vegetation.\n2. Keep the groundsheet within the tent floor’s footprint; fold exposed edges underneath so rain cannot run onto it. Put your sleeping pad inside for ground insulation.\n3. Follow the campground’s food-storage rules, and seal scraps and the empty can rather than leaving them beside the tent.',
                    'Use the established pad without digging or cutting vegetation, and follow the campground’s food-storage and waste rules. You did not list shelter or sleeping equipment, so this site choice does not establish that you have a suitable overnight sleeping setup.'),
     'Remove invented tent, groundsheet and sleeping pad from constrained inventory.')
edit(202, 1, replace('chopped raisins', 'raisins'), 'Avoid assuming an unlisted cutting tool for raisins.')

equipment_note = ('\n\nYour inventory does not establish that you have a torque wrench and a pressure gauge. '
                  'A wheel wrench alone cannot verify the specified torque. Obtain the required measuring tools '
                  '(and an inflator if pressure needs adjustment), or arrange roadside assistance; do not treat '
                  'the wheel as ready to drive on while these checks remain unresolved.')
for number in (178, 200, 212, 215, 230, 252):
    edit(number, 1, lambda text: text.replace('Your conditions and equipment are suitable for a wheel change, provided the ground remains stable.',
                                           'Your location sounds suitable if the ground remains stable; completing the change also requires the measuring tools noted below.')
                                  .replace('Your site and equipment sound suitable, but change that plan:',
                                           'Your site sounds suitable, but the equipment checks below still need resolving. Change that plan:')
                                  .replace('No change is needed.', 'The sequence is correct; the measuring tools still need checking.') + equipment_note,
         'Explicitly resolve missing torque and pressure measuring equipment without changing correct lug sequence.')

edit(184, 1, replace('Yes—your plan is sound, and moving the vulnerable refrigerator food now is better than waiting.',
                    'The transfer plan is sound only while the food is still safely cold. What time is it now? The fridge’s approximate four-hour closed-door window runs from 9:15 a.m. to 1:15 p.m.; the half-full freezer’s 24-hour window runs to 9:15 a.m. tomorrow. If it is still before 1:15 p.m. under the stated conditions, transfer the perishables promptly. After that window without reliable safe cooling history, do not assume moving them into a cold fridge restores safety.'),
     'Do not certify transfer safety when current time and elapsed outage time are missing.')
edit(216, 3, replace('With one pot and no bowl, also avoid a method that requires draining the couscous or holding the vegetables elsewhere.',
                    'With one pot and no bowl, do not assume a separate holding vessel. If the packet requires draining, first establish whether your actual lid or other supplied equipment can drain safely while retaining the grains; do not assume every one-pot draining method is impossible.'),
     'Avoid categorically equating drainage with an unavailable second vessel.')
edit(268, 1, replace('then fluff with a fork.', 'then fluff with a suitable clean utensil if available.'),
     'Do not claim an unlisted fork is available.')

edit(292, 1, lambda _: '''Cook the raw carrot before the zucchini; heat the already-cooked chickpeas near the end. The instant couscous then hydrates off the heat, not during a ten-minute simmer.

Do your bottle or pot have measuring marks, or do you have a suitable measure? Knowing the bottle originally holds 2 cups does not by itself let you measure the remaining liquid accurately after cooking. The packet method below requires a way to measure its grain and liquid amounts.

1. Drain the chickpeas; optional rinsing would use some of your limited safe water. Slice the carrot small and cook it in the pot with enough of the measured water to prevent scorching.
2. Add zucchini when the carrot is nearly tender, then add chickpeas to heat through. Keep the food in the pot.
3. Count residual cooking liquid toward the packet's total 1 cup for 1 cup grain. Add only the measured shortfall from your remaining water; do not pour in the entire unused bottle automatically.
4. Once that liquid just boils, turn off the heat, add the instant couscous, cover for 5 minutes, then fluff.

```text
measurement available?
    yes -> raw carrot first -> zucchini later -> chickpeas warm
             -> 1 cup TOTAL liquid -> just boil -> HEAT OFF
             -> instant couscous -> cover 5 min -> fluff
```

If you cannot measure, resolve that before promising the packet ratio; the drained canned chickpeas are already ready to eat.''',
     'Resolve absent measuring capability and avoid wasting the limited water by pouring all of it back in.')
edit(292, 3, lambda text: 'The measurement question still applies: confirm markings or a suitable measure before using the packet quantities below. Do not assume extra water or measuring equipment appeared.\n\n' + text.replace('drained canned carrot and rinsed chickpeas', 'drained canned carrot and drained chickpeas'),
     'Carry unresolved measurement constraint through the follow-up and avoid unnecessary rinsing water.')

edit(303, 1, lambda _: '''Reverse the sleeping layers: ground, groundsheet, foam pad, then sleeper. The sheet blocks moisture; the foam pad provides ground insulation. Fold excess sheet underneath, entirely inside the roof coverage.

How long are the four short guy lines, and where are the tarp's attachment loops? The 3 m tarp itself does not span the 5 m tree gap. Short ties might bridge the remaining distance with suitable attachment points, but their unspecified lengths do not establish a workable pitch. Do not assume missing cord is available or that every tied pitch is impossible.

For the A-frame drawn below, first obtain a suitable continuous ridgeline cord between the sound trees, while retaining the four short guys for the lower corners. Center the tarp on the cord; it need not reach the trunks. Tension the roof so it slopes, with no sagging water pockets and the whole bed inside the eaves.

''' + guy_diagram.replace('End view, schematic;', 'CONDITIONAL end view after obtaining ridge support;') + '''

Choose level ground outside drainage channels and inspect overhead limbs. Without verified supports and sufficient coverage, this diagram is not an instruction to pitch using nonexistent cord.''',
     'Separate conditional ridge support from actual inventory, acknowledge unknown tie lengths, and fix ground-anchor geometry.')
edit(306, 1, replace('then let the area dry completely.',
                    'then remove the soapy residue using the patch kit’s compatible cleaning method and let the area dry completely. If the listed rag cannot remove the residue, obtain the necessary cleaning supplies before applying the patch; drying soap onto the tube is not cleaning it.'),
     'Explicitly remove soap residue before drying, abrasion and adhesion.')
edit(308, 1, lambda text: text.replace("Yes—your one-pot order is sound, and you don't need a second container.",
                                      "One pot works without a second container. Since the carrot and potato are already cooked, they do not need a raw-root head start; cook the fresh zucchini and warm the precooked ingredients near the end.")
                                 .replace("1. Heat the precooked carrot and potato only until hot; they don't need the extended cooking raw roots would need. If they were raw, you would cook them until tender before adding the zucchini.\n2. Add the zucchini later so it can become tender without receiving the roots' extra heating time. Add the canned chickpeas near the end; they are already cooked and only need warming.",
                                          "1. Cook the fresh zucchini in the pot with enough of the measured liquid until nearly tender.\n2. Add the precooked carrot, potato and canned chickpeas near the end and heat them through. If the roots were raw instead, they would need the earlier cooking step."),
     'Distinguish raw-root head start from warming already-cooked roots.')

output = ROOT / 'corrected-train.jsonl'
output.write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows))
(ROOT / 'repair-provenance.json').write_text(json.dumps({'source': str(source), 'output': str(output),
    'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'edits': changes,
    'edited_turns': len({(x['row'], x['turn']) for x in changes}),
    'no_user_messages_added_or_changed': True}, indent=2) + '\n')
print(json.dumps({'edits': len(changes), 'edited_turns': len({(x['row'], x['turn']) for x in changes}), 'rows': len(rows)}))
