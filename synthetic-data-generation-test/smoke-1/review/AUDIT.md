# Text-art pilot audit: rejected for the intended project

Date: 2026-11-28. Trigger: user requested an audit of the generation run.

## Verdict

Do not use this batch as training data or as the project's held-out benchmark. It is a narrow synthetic drawing exercise, not a representative dataset of practical problems and illustrated solutions. Keep the original files for evidence; no replacement generation is launched by this audit.

## What was actually run

- Command: `distil dataset generate-synthetic-data-test`, not training-data generation.
- Parent: `23241562-0446-4cd5-91a2-106b50cf49e3`.
- Result: `d250a24e-6e96-4230-922a-3f6234ae2544`, JOB_SUCCESS.
- Teacher: `zai.glm-5.3-low-thinking`.
- Inputs: task and tool definitions; zero example conversations and zero reference traces.
- Target: 128 test conversations. Returned: 130 test conversations, zero training rows.
- Logs: 60/119 candidates accepted in the first validation batch, 70/115 in the second. This is 130 accepted of 234 validator candidates, not evidence of verified factual correctness.
- Quoted cost: $19.20. The latest balance check still reports $200. A final debit/refund has not been established; retain the commitment in the budget ledger rather than claiming a confirmed charge.

## Review method and limits

Read all 130 first-user messages to assess coverage. Categorized them by topic using keyword grouping, then manually moved row 5 from other to campsite layout. Inspected complete selected conversations including rows 1, 5, 20, 23, 31, 53, 92, 105 and 125. Ran formatting checks over all assistant messages. This is not a claim that all 130 conversations received a full semantic review.

## Findings

### 1. Wrong distribution for the product

| Topic in first user request | Conversations |
|---|---:|
| Packing/backpack compartments | 49 |
| Campsite layouts | 33 |
| Cooking/stove arrangement or sequence | 36 |
| Water/filter setup | 7 |
| Route diagrams | 2 |
| Other gear/repair | 3 |

Packing and campsite layout alone account for 82/130 rows. All 130 conversations contain assistant diagrams. The generation did not produce the ordinary nonvisual conversations requested in the mutators. Many prompts repeat a template with changed object positions. No claim of a measured near-duplicate rate is made.

The earlier run predates the user's explicit car-tyre clarification, but it was already too narrow for the broad scout/general illustrated-assistance goal. The scope expansion reinforces that this is not a final benchmark.

### 2. Drawing supplied arrangements replaces solving a problem

The typical request tells the model where every item goes and asks it to draw that. Such examples can test spatial rendering, but they do not teach the principal workflow: understand a real problem, identify needed context, explain an appropriate action, and illustrate the useful steps.

### 3. Invented tool results act as factual authority

The submitted prompt explicitly authorized fictional tool fixtures instead of supplying reviewed source material. Row 31 invents a stove handbook entry diagnosing a loose handle and gives equipment-specific repair instructions without a real manual or identified stove model. The teacher then repeats its own invented facts as grounded advice. Labelling a fixture synthetic does not establish the correctness of its procedure.

The original teammate seeds were not included. The user's visual example was translated into prose requirements but not provided as a concrete exemplar. These are preparation choices made by the assistant, not evidence that the platform refused supplied data.

### 4. Semantic and visual errors pass the validator

- Row 5 infers that a tent is sheltered from rain solely from its position relative to the fire; the scenario did not establish shelter.
- Row 20 does not clearly place the hanging bag to the left of both tents as requested, despite claiming it does.
- Row 53 labels two X marks at the ends of the sleeve while describing a single break centered inside it.
- Row 105 adds a right-pointing NEXT annotation beside a downward route segment, making the indicated movement ambiguous.

Some outputs have recognizable shapes, but others remain labelled boxes. These examples are insufficient to establish the intended illustrated explanation quality.

### 5. Format checks overemphasized cosmetic rules

127/130 rows were flagged by the strict checker, predominantly for unlabelled Markdown fences instead of fences tagged `text`. Those unlabelled fences still render in monospace; this is not a defensible claim that 127 drawings are unusable. Only 17 flagged rows also have character/width issues under the pilot's configured limits. Several excluded characters are ordinary drawing symbols, so the whitelist itself needs justification.

Do not distract from the real failures—coverage, grounded procedures and spatial meaning—by optimizing code-fence labels.

## Root cause and correction

The assistant submitted a zero-shot spatial-drawing test pilot before establishing representative, source-grounded practical examples. The prompt encouraged invented context and the distribution collapsed toward repeated packing/camp layouts. A teacher/validator pair accepted examples that still failed explicit rules.

Before another paid generation:

1. Agree a coverage table of practical problems spanning the broader product.
2. Assemble permitted, reviewed source facts and equipment-specific applicability for procedural examples.
3. Review a few concrete target conversations and rendered drawings with the user, including a real problem rather than an already-solved scene arrangement.
4. Freeze test coverage separately from training-generation coverage; keep the benchmark representative of the task.
5. Use budget-appropriate generation batches and review semantics and variety before scaling. Preserve the $200 total cap.

Existing artefacts remain unchanged. This batch is rejected in `disposition.json` and the project run log; no platform deletion, new generation or model training was performed by this audit.
