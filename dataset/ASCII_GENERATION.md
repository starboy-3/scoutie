# Teacher-generated ASCII training data

Generation specification. This document is not generated training data. The first paid pilot uses the versioned contract in `dataset-uploads/ascii-pilot-v2/`, derived from the teammate's tool-oriented dataset. The original four seed conversations remain unchanged. Pilot job status and costs are in `log.md`.

## Objective

Train the student to create useful ASCII diagrams as part of scout answers, explain their labels, and revise them coherently on follow-up. Diagram retrieval remains useful, but calling `get_diagram` alone does not demonstrate ASCII generation.

User clarification: physical scenes should contain recognizable object silhouettes, such as trees, tents and pots, with arrows and labels explaining their relationships. Include sequential instructional panels, before/after comparisons and cutaways of supplied internal arrangements. Unicode arrows and line symbols are allowed by default; also cover explicit ASCII-only requests. The pilot targets these rendering behaviors with fictional facts while the factual reference pack is prepared.

Diagrams express facts from a supplied reference or scenario. They may introduce layout and labels, but not new procedural, medical or navigation claims. Distinguish an illustrative layout from a measured map. Complex instructional geometry needs reviewed references; visual plausibility alone is insufficient.

## Proposed first 1,500 accepted conversations

| Conversation type | Rows |
|---|---:|
| Generate an explanatory ASCII diagram from supplied facts | 450 |
| Revise a diagram after a changed constraint or requested viewpoint | 300 |
| Repair a deliberately flawed diagram using an explicit correct specification | 150 |
| Ordinary scout help, tool use and follow-ups without a diagram | 450 |
| Clarify missing diagram-critical information or explain unavailable references | 150 |

This gives 900 conversations with diagram production. Spread these across the product topics: camp and shelter layouts, packing and equipment, cooking sequences, repairs and reviewed knot stages, outdoor learning, and route schematics from supplied route facts. Include diagrams only when they help or the user requests them.

Begin with 128 rows in approximately the same proportions. Inspect rendered outputs before expanding. These counts are initial design choices, not claimed optimal ratios.

## Teacher input packet

Each generation request must receive:

- The frozen scout system prompt and exact tool schemas.
- A reviewed reference excerpt or explicit scenario facts with real source/fixture IDs.
- Consistent tool-result fixtures for any calls in the conversation.
- A diagram specification: required objects, spatial relationships, labels, viewpoint and whether it is schematic or to scale.
- A target behavior, topic and number of turns.

Keep the diagram specification and evaluator metadata outside the student's visible messages unless the user would actually provide that information. Everything needed to answer must nevertheless be available through the user messages or tool results. Never let synthetic source names masquerade as verified handbook citations.

## Teacher prompt to incorporate into generation instructions

> Write a realistic scout conversation using only the supplied scenario facts, source excerpts and tool-result fixtures. Follow the supplied tool schemas. Do not invent reference content, source IDs, live conditions or physical measurements.
>
> For a requested visual answer, produce a text-art diagram inside a fenced `text` code block in the assistant message, followed by a short explanation of its labels. Use printable ASCII and optionally these Unicode annotation symbols: ─│┌┐└┘├┤┬┴┼←→↑↓↔↕◄►▲▼≥≤°. Honor explicit ASCII-only requests. Use spaces for alignment, never tabs, emoji or ANSI escape codes. Limit each line to 96 columns and each diagram to 36 lines. Draw recognizable physical objects when a scene illustration is requested; named boxes alone are insufficient. Mark diagrams as schematic when they are not to scale.
>
> Match every required object and spatial relationship in the supplied facts. Distinguish top, side and front views. Arrows must agree with their labels and the accompanying explanation. Do not imply distances or directions absent from the inputs.
>
> If a vetted diagram is needed, use the provided retrieval result. Its ASCII payload must actually be present in the conversation; an ID and caption alone do not give the student the diagram. Explain or adapt it only as supported by the source. Simple diagrams can be composed from supplied facts without a diagram retrieval call.
>
> For follow-ups, keep unchanged facts and labels stable while applying the requested change. Ask a concise question if a missing fact prevents a correct diagram. For repair examples, include the flawed diagram only as user-provided material and return a corrected diagram grounded in the supplied specification. Do not label a faulty diagram as a good assistant answer.
>
> Return one complete conversation in the platform's messages-format JSON. Preserve whitespace and use JSON newline escaping correctly. Tool-call arguments must be JSON objects. Do not add evaluator metadata to the training conversation.

## Validation before accepting a row

Automated checks: parse JSON; validate message/tool-call structure and IDs; check balanced code fences, allowed characters, line width, line count, required labels and absence of tabs/escape codes. Preserve whitespace through JSONL serialization, loading and display. Check that any reference/diagram IDs exist in the supplied fixtures.

Semantic review: compare objects, arrow directions, connections, step order and spatial relationships against the specification and references. Check agreement between prose and diagram, and verify follow-up constraints. A row that is pretty but wrong fails. A language-model validator can help flag mistakes; inspect actual monospaced renderings, especially for procedural diagrams. Retain only accepted rows and log rejection reasons.

Do not use exact character-for-character match for open-ended diagrams: multiple layouts can express the same correct relationships. Reserve exact checks for tasks explicitly asking to reproduce a supplied diagram unchanged.

## Evaluation of lift

Include at least 60 diagram tasks in the approximately 120-case iteration benchmark, plus diagram tasks in the separate final unseen set. Keep remaining cases to detect loss of ordinary scout capability. Separate scenario families and diagram layouts across train/test; do not use cosmetic variants as independent held-out examples.

For each ASCII task report formatting validity, required-content coverage, spatial/procedural correctness, explanation agreement and constraint retention. Define success as passing all applicable criteria. Report ASCII task-success lift in percentage points alongside overall scout task-success lift.

Give the base and fine-tuned models the same references, tools, prompt, output budget and inference settings. Keep their output budgets large enough for the required diagrams. Evaluate the actual quantized laptop models as well as platform checkpoints.

## Required integration before generation

1. Add the ASCII response rules to the shared system prompt and judge rubric. Allow code blocks in addition to the existing six-step/three-sentence limits.
2. Define an ASCII payload in relevant diagram tool-result fixtures; current generation instructions specify only ID and caption. Keep existing tool names unless a change is necessary.
3. Update the generation mix and validator to cover production, revision and repair. Ensure revised response rules do not conflict with the current tool-only grounding contract.
4. Synchronize the system prompts and tool definitions embedded in existing seed rows, then add reviewed ASCII seeds. Preserve the teammate's other scenarios.
5. Review held-out examples and freeze the contract, then run teacher checks and the 128-row smoke within the confirmed credit cap.

The teacher must produce the actual synthetic data. This specification and any hand-written seeds must not be described as teacher-generated output.
