# Scout model: training plan

Current scope (2026-11-28): a tool-free offline practical tutor, maximum 4B parameters, with instructional text diagrams. Navigation is excluded at the user's request. The v3 preview was already queued when navigation was removed; its navigation rows must be excluded before use. The v4 configuration in `dataset-uploads/practical-knowledge-v4/` supersedes the earlier tool-oriented proposal below. No model-training job has been launched. See `training-status.json` for job status and spending.

The v4 fact pack covers seven topic groups: shelter building, fire, cooking, car-wheel problems, tent-pole/bicycle-tube repairs, water, and household outages. Source facts guide the teacher only. Runtime needs the trained model, its short system prompt, and conversation history; it must work without internet, tools or injected reference passages.

The original $19.20 pilot was rejected. The corrected 32-conversation preview costs a quoted $2.88. Subsequent generation, evaluation and training must all fit the user's $200 total. Do not launch the legacy 1,500-row target by default. The active free-text recipe uses batch 1, accumulation 1, learning rate 5e-5, 3 epochs and a 2,048-token completion limit; dry-run actual jobs before submitting.

Local delivery acceptance: download the adapter and exact base weights, merge, convert to GGUF, quantize to Q4_K_M and run with llama.cpp. Preserve the trained prompt, chat template and thinking setting. Evaluate base and tuned models at the same quantization, then verify the final model with networking unavailable. Record model hashes, artifact size, peak memory, latency and diagram quality. Conversion requires roughly 25 GB temporary free disk for a 4B model according to the hackathon guide; current local free space is about 30 GiB and `llama-server` is not yet installed. Downloading/conversion is not complete and local performance is not measured.

## Historical proposal — superseded by the v4 scope above

The remainder preserves the earlier tool-oriented draft for context. Its retrieval, navigation, tool metrics, 1,500-row default and batch-4 training choices are not the active configuration.

## Primary objective: lift over the base model

The user clarified the intended workflow: select a base model on Distil Labs, use a larger teacher to prepare supervision, fine-tune on GB200 hardware, and evaluate the improvement over that same base model.

Primary result: **lift in percentage points = trained task-success percentage − base task-success percentage**. For example, 60% to 80% is +20 percentage points (illustrative numbers, not measured results). Report the underlying counts and both scores. Keep other quality metrics visible to detect regressions.

Use the same frozen held-out cases, system prompt, reference pack, tools and inference settings for both models. Record the exact base checkpoint, adapter, dataset versions and run settings. For the delivered laptop comparison, quantize both models the same way. Report platform and laptop results separately.

The teacher supplies supervision and a useful comparison; beating the teacher is not the primary selection criterion. Choose a legitimate baseline suitable for the task rather than weakening its prompt or access to make lift appear larger. Any organizer-provided scoring protocol takes precedence over our internal task-success rubric.

GB200 is a requested training requirement, not a verified property of the Distil run. Before launch, confirm with the mentors or platform whether GB200 is the assigned backend or a selectable resource, and how to obtain evidence of the hardware used. Do not assume the public training configuration exposes GPU selection. Do not provision separate infrastructure without establishing how it fits the Distil workflow and budget.

## Model decision

Start with Qwen3.5-4B, the agent baseline recommended by the downloaded Distil hackathon guide. Adapt it with Distil's supervised LoRA training, then merge and export to Q4_K_M GGUF for laptop inference. This adapts an existing model rather than training one from scratch.

Use one model across scout topics. Do not train a separate cooking, navigation or knots model. A 2B student is an optional comparison if budget permits; the primary target remains 4B. Quantization changes storage and numerical precision, not the parameter count.

Use the guide's `chat-completion` task because the assistant needs multi-turn context, reference retrieval and optional tool calls. Text and tool calls are the model inputs/outputs for this version; image understanding and voice are outside this training run.

## What the model learns

ASCII graphics are a core output skill: generate, explain and revise diagrams from grounded facts, alongside ordinary scout answers. The [ASCII dataset specification](dataset/ASCII_GENERATION.md) defines the teacher prompt, proposed data mix, validation and diagram-specific lift metric. The teammate's current dataset contains four tool-oriented seeds and needs the listed integration changes before ASCII generation.

Given a question, conversation history and available local context, produce the right next step: a practical answer, a relevant tool call, or a focused clarification.

The training should improve:

- Practical explanations across cooking, camp setup, knots and repairs, packing, navigation concepts and outdoor learning.
- Adaptation to available equipment, ingredients, experience and user-provided conditions.
- Continuity when a follow-up changes one constraint.
- Accurate use of supplied reference excerpts, without inventing source IDs or claims of current conditions.
- Generation and revision of ASCII diagrams from supplied facts, plus retrieval and explanation of vetted diagrams where procedural precision requires them.
- Recognition of consequential missing information, unavailable references and tool errors.

Training can reinforce outdoor knowledge, but it is not a reliable way to store every fact. Include the relevant reference passages in grounded training examples and make comparable references available at inference. The model should still handle ordinary conversational follow-ups directly when it already has the needed information.

## Training examples

Each row is a complete conversation, not just a question and a polished answer. Include user turns, assistant turns, tool calls and results where applicable. Tool-call arguments use JSON objects in the Distil dataset format.

Three seed scenarios to specify first:

1. **Constrained cooking:** the person provides ingredients and equipment; the assistant consults a relevant recipe reference and proposes a compatible meal. A follow-up removes one ingredient and the answer adapts without forgetting the equipment.
2. **Campcraft and diagrams:** the person asks how to perform a skill; the assistant selects a relevant reference and diagram, explains the steps and adapts its explanation when the person says they are a beginner.
3. **Missing navigation information:** the person asks how to return to a saved campsite; route context lacks a current position. The assistant identifies the missing information rather than inventing a direction. A subsequent supplied position permits a grounded answer from calculated route facts.

These seed scenarios establish behavior; they do not limit the topic coverage. Write exact expected outputs after the source passages and tool schemas are chosen.

## Dataset construction

1. Assemble a small reviewed reference pack covering all six topic groups. Record sources, reuse permissions, section identifiers and available diagrams. Synthetic examples must be grounded in these materials or explicit scenario facts.
2. Define consistent tool schemas and result fixtures. Generate scenario variations from those fixtures; reject conversations with impossible state changes, unknown IDs or inconsistent tool results.
3. Build approximately 120 evaluation conversations and review 15–20 together. Include different equipment, experience levels, follow-up corrections and absent information.
4. Calibrate the teacher prompt and freeze the prompt, schemas, rubric and benchmark. Reserve an additional 30 unseen cases for final evaluation, separate from the benchmark used to choose iterations.
5. Generate a 128-row smoke batch, inspect topic/behavior coverage and correct generation problems before expanding to about 1,500 accepted training conversations.
6. Reject unsupported instructions, contradictions, invented context, invalid tool calls and diagrams inconsistent with the reference. Check diagram formatting programmatically and inspect spatial correctness in monospaced renderings. A second model's approval is not a substitute for reviewing the underlying references.
7. Deduplicate and separate scenario families across training and evaluation. Cosmetic rewordings of evaluation conversations must not appear in training.

Start with roughly even topic coverage, then adjust based on reviewed test needs. Independently vary behavior: direct explanation, reference lookup, constraint adaptation, clarification, diagram use and failed tools. Include one-, two- and three-user-turn conversations; avoid a dataset dominated by single-turn answers or mandatory tool calls.

## First training run

Settings taken from the official hackathon agent recipe; validate with the Distil CLI skill before execution:

| Setting | Initial value |
|---|---|
| Student | `Qwen3.5-4B` |
| Task | `chat-completion` |
| Teacher and judge | `zai.glm-5.3-low-thinking` |
| Training examples | About 1,500 accepted conversations |
| Epochs | 3 |
| Per-device batch / accumulation | 4 / 4 |
| Learning rate | `2e-4` |
| Teacher request concurrency | 32 |

Record dry-run cost estimates before spending. Exact job commands and supported configuration must follow the installed Distil CLI skill. The guide reports about 50 minutes for a 4B training/evaluation run in preparation; queueing and our conversation lengths can change that substantially.

## How we establish improvement

Evaluate the base model, trained model and teacher with identical reference access, tool behavior and prompts. A stronger retrieval pack only for the trained model would invalidate the comparison.

Report separately:

- Correct tool choice and arguments, accepting equivalent valid call sequences.
- End-to-end task completion, including state changes where requested.
- Reference-grounded correctness and absence of invented context.
- Compliance with user constraints across follow-ups.
- Appropriate clarification instead of unnecessary questions or guesses.
- ASCII generation, spatial correctness, label/explanation agreement and revision quality, with selection and preservation checks when a reference diagram is requested.

Use deterministic checks for structured outputs and a reviewed rubric for prose. Report counts as well as percentages and inspect regressions by topic. The teacher is a comparator, not ground truth. Do not report the benchmark repeatedly used for iteration as an untouched final test.

Measure laptop time to first token, full-answer latency and peak memory separately from quality. Repeat representative cases after quantization, then run the final unseen cases on the delivered local model. Keep quality and latency goals provisional until the base run establishes a baseline.

## Iteration and stopping

After the first run, inspect the largest failure category. Add 300–700 targeted examples only if they address a demonstrated gap; change one training-data factor at a time. Keep the original training data, frozen benchmark and rubric intact. Cap cumulative training data at 3,000 conversations.

Select the checkpoint by held-out improvement over the base, while checking topic-level regressions. Stop when improvement is within evaluation noise, two iterations do not improve results, the credit cap is reached, or another run would threaten export and final evaluation. If training does not beat the base, report that honestly and examine the data before adding more epochs.

## Next concrete deliverable

A reviewed model contract: system prompt, tool schemas, three exact seed conversations with source fixtures, evaluation rubric and 15–20 sample test cases. Finalize that before paying for data generation. Then create `config.yaml`, `job_description.json`, `train.jsonl` and `test.jsonl` in the platform's expected format.

Source: [Distil Labs hackathon workflow](https://github.com/distil-labs/hackathon/blob/main/hackathon.md), with the downloaded `examples/personal-agent` configuration as a format reference.
