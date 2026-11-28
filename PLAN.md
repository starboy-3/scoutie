# Offline scout companion — hackathon plan

Status: dataset preparation in progress; model training has not started. Laptop-only and a maximum 4B model are confirmed. Total authorized budget is $200. The $19.20 initial pilot was rejected; a corrected $2.88 teacher preview is running. See `training-status.json` for live job and spending records.

Current model scope (2026-11-28): direct practical how-to knowledge with generated text diagrams, running offline without tools or a handbook at inference. Navigation is removed from the training focus because offline maps address it. The active v4 preparation bundle is linked from `README.md`. The tool library and content design below are preserved as the teammate's application proposal; they are not requirements of the current model-training dataset.

## Product

A practical scout companion that works without internet: explain a skill, help solve a problem, adapt instructions to available equipment, and keep track of the trip.

The product spans cooking, camp setup, knots and repairs, packing and supplies, outdoor learning, and safety: first aid, wildlife and what is safe to eat. Navigation is out of scope, because GPS and offline maps already work without internet. A few demonstration scenarios show that breadth; they do not define the whole product.

Scope clarification (2026-11-28): practical help also includes roadside problems such as damaged car tyres, bicycle and clothing repairs, and household disruptions such as power outages. The shared capability is explaining what to do with the available information and equipment, using illustrated text art where helpful. The initial [source catalog](research/source-catalog.json) records reference candidates and their reuse status; it is not an ingested training corpus.

The central interaction is a conversation with follow-ups, supported by a local handbook, diagrams, inventory and trip notes. The assistant should explain what to do next and why, and ask a short question when a missing detail changes the answer.

## Hackathon implementation

- Local browser interface served by a Python backend. All scripts, fonts and assets bundled locally.
- Qwen3.5-4B as the primary model candidate, trained with Distil Labs and exported to Q4_K_M GGUF for llama.cpp. Validate hardware fit and latency before committing to it.
- Qwen3.5-2B as a comparison/fallback if credit estimates permit. Every deployed language model must remain at or below 4B.
- SQLite for handbook search, trip inventory and notes; no external database or embedding service required.
- A compact handbook drawn from reviewed, appropriately licensed sources. Preserve source identity and section references.
- ASCII generation is a core trained skill: the model draws and revises diagrams from supplied facts. A small vetted diagram library supports instructions requiring precise geometry. See the [teacher-generation specification](dataset/ASCII_GENERATION.md).
- Text interaction first. Voice is an optional extension after the trained model and offline demo work.

Distil training and teacher evaluation happen online. The delivered assistant runs locally with no cloud fallback.

## Local tools

The draft contract lives in [`dataset/job_description.json`](dataset/job_description.json), with the use case in [`use-case.md`](use-case.md).

| Tool | Purpose |
|---|---|
| `search_handbook(query, topic?)` | Retrieve up to 3 excerpts with source, section and an optional `diagram_id`. |
| `get_diagram(diagram_id)` | Return a known diagram and its caption; ids come only from search results. |
| `draw_scene(scene, variant?, items?, wind?)` | Render a labelled ASCII picture of a campsite layout, tent pitch, tarp shelter, fire lay, food triangle or food hang from vetted sprites; the model asks "Like this?" before giving steps. |
| `get_trip_context()` | Read gear, food, checklist, notes, conditions and group size. |
| `update_trip_context(action, category, item, quantity?)` | Apply one explicit user change; validate it in code. |
| `identify(kind, color?, shape?, size?, where?, smell?, other?)` | Match a described berry, fruit, mushroom, root, grass-like or leafy plant, or animal against the library; up to 3 candidates, each with two pictures (whole plant and close-up). |
| `species_info(species_id)` | The checked entry: green / red / unknown list, warnings, lookalikes and on-screen checks. |
| `first_aid(card_id)` | One of 23 checked first-aid cards, with urgency. |
| `encounter(animal)` | What to do now for one of 12 animal situations. |

A draft content library (12 species, scene drawings, sprites and diagrams: 49 ASCII pictures) is in [`content/`](content/README.md).

### Safety tools

Campers in trouble often have no signal, so the assistant also covers safety moments. All safety content is fixed, reviewed library content that the model selects by id. The model never writes safety content itself.

- **Edibility comes from the app, not the model.** The model may say "safe to eat" only when `species_info` returns `green`, and it always points to the on-screen identification checks. Mushrooms and anything with a dangerous lookalike are never green.
- **Life-threatening situations come first.** The model calls `first_aid` at once, with no clarifying question first, and tells the user to get emergency help when the card's urgency is `call_for_help`.
- **No facts from the model's own knowledge.** Medical and edibility facts only come from tool results.

Tool names and schemas are provisional until the training contract is frozen. Tool execution stays in application code, with validated arguments, bounded retries and an explicit tool-error path.

## What we train

Use Distil's `chat-completion` task for complete conversations containing tool calls, tool results and answers.

Train shared behavior across the scout domains:

1. Choose the relevant local source or tool.
2. Use supplied facts and retrieved guidance accurately.
3. Respect equipment, ingredient, time and other constraints through follow-ups.
4. Ask for consequential missing information instead of inventing it.
5. Give usable, concise steps and generate, explain or revise ASCII diagrams when helpful; retrieve reviewed diagrams when exact instructional geometry is needed.
6. Handle missing references and failed tools honestly.

Knowledge can grow through the handbook without retraining for every new topic. Training teaches the model how to use that knowledge and context reliably.

## Data and evaluation

Primary judging objective clarified by the user: measure lift from the selected base model to its fine-tuned version. The teacher provides supervision; the base is the primary comparison. GB200 is the requested training hardware; confirm platform assignment or selection and capture run evidence before claiming its use. See [the model training plan](MODEL_PLAN.md).

- Draft approximately 120 held-out conversations spanning all domains, ambiguous requests, changing constraints, absent information and tool failures.
- Review 15–20 representative cases with the user before treating the scores as meaningful.
- Establish teacher behavior, then freeze the system prompt, tool schemas, judge rubric and test set.
- Follow the starter's teacher and judge configuration: `zai.glm-5.3-low-thinking`.
- Validate a 128-row generation smoke before the first approximately 1,500 training conversations.
- Train a 4B student; train the 2B comparison concurrently only within the confirmed credit cap.
- If evaluation identifies a clear fixable weakness, add 300–700 targeted rows. Cap total training data at 3,000 rows and stop after two non-improving iterations or the deadline/budget limit.
- Obtain dry-run price estimates before paid jobs. Leave credit room for evaluation and one targeted improvement rather than spending everything on the initial run.

Compare the untrained base, trained student and teacher using the same information, tools and evaluation conditions. Record correct tool selection and arguments, successful end-to-end completion, grounding, constraint retention and appropriate clarification. Report these separately instead of hiding failures behind one average.

Use executable checks for tool calls and state changes, and a reviewed rubric for prose. Teacher agreement alone is not proof of factual correctness. Include fresh demonstration prompts that were never training examples.

After export, repeat a representative subset on the actual quantized laptop model. Measure response latency and peak memory, and test the full application with networking unavailable. The starter's simple exact-match scorer is insufficient for this multi-turn application.

## Demo story

Start with the laptop's network disconnected and a loaded trip pack.

1. Ask for a meal using the recorded ingredients and cooking gear. Change one constraint in a follow-up and show the plan adapting.
2. Ask for help with a camp setup or repair. Retrieve a relevant reference and diagram, adapting to the available equipment.
3. Describe berries found near camp. Show the two pictures of each match, the on-screen checks for the safe one, and the red-list warning for its deadly lookalike.

Choose two of these for the two-minute submission video; keep the third for the live demonstration. Show measured base-versus-trained results and the actual deployed model size. Demonstration prompts illustrate the broader assistant.

## Build order

1. Inspect laptop chip/RAM, verify disk headroom, and establish the training budget. The starter estimates about 25 GB transient storage for a 4B conversion. Recheck before downloads and convert one model at a time.
2. Finalize the tool contract, initial reference pack and evaluation rubric. Test a base model locally early to expose speed and deployment issues.
3. Install the Distil CLI and its required skill when moving from planning into implementation. Follow its job and run-log workflow.
4. Prepare and review the evaluation cases; run teacher checks, data generation and training.
5. While training runs, implement local tools, state persistence, diagrams and the interface against the same contract.
6. Export the first trained model as soon as it is ready. Run end-to-end evaluation before deciding whether another training iteration is useful.
7. Freeze the working application Sunday morning. Reserve the final two hours before the reported Sunday 14:00 Berlin submission deadline for offline verification, README, video and submission.

## Decisions and dependencies

- Confirmed: laptop only; language model no larger than 4B.
- Proposed: 4B primary, 2B comparison if affordable; text first; local browser UI; one shared model across domains.
- Pending: actual RAM, reference-pack sources and final tool schemas. Total budget is $200; adjust the proposed data volume to actual quotes while preserving funds for evaluation and training.
- Event eligibility: the previously reviewed event rules require four partner technologies. Distil is one. Confirm with organizers what counts before selecting the remaining integrations. Possible candidates are a pre-trip Tavily research/import step, Gemini comparative evaluation, and Gradium local voice if feasible. These are candidates, not verified eligibility or committed scope. Keep the offline runtime functional without any preparation-time cloud services.

## Definition of done

A trained model at or below 4B completes varied, multi-turn scout tasks on this laptop without network access; the application uses real local references and state; held-out results transparently compare base, trained and teacher behavior; and the public repository, setup instructions and demo video are ready for submission. Do not claim a training improvement unless the measurements establish it.

Workflow source: [Distil Labs hackathon starter](https://github.com/distil-labs/hackathon/blob/main/hackathon.md).
