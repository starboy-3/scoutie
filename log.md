# Scout Offline — model run log

## Header

Backend: CLI (user requested Distil CLI setup).
Task type: `chat-completion` (draft dataset).
Student: `Qwen3.5-4B` proposed; maximum 4B confirmed.
Teacher/judge: `zai.glm-5.3-low-thinking` proposed in the hackathon configuration.
Objective: lift over the same base model, including ASCII generation quality.
Budget: $200 total for generation, evaluation and training, explicitly authorized by the user on 2026-11-28 ("we have 200 for everything"). Price each job and keep cumulative charges within this cap. No paid infrastructure outside this cap.
Committed/reserved by this workflow: $22.08 ($19.20 rejected pilot + $2.88 corrected preview). Remaining uncommitted cap: $177.92. Latest platform balance displays $200; debits are not verified. No training charges yet.
Setup: complete. Phase 0: draft ASCII pilot uploaded. Scope follows the user's scout/ASCII instructions; full generation budget and final rubric are not frozen. No test set or trained model yet.
Draft pilot Dataset v2: `23241562-0446-4cd5-91a2-106b50cf49e3` (supersedes v1).
Scope: `PLAN.md`, `MODEL_PLAN.md`, `use-case.md`, `dataset/ASCII_GENERATION.md`; reconcile the ASCII specification with the current executable dataset before generation.
Base score, teacher score, evaluation noise and best model: not measured.

## Rules

- 2026-11-28: Include project status in every user-facing update and final response: dataset state, whether training has started, and relevant budget/local-export status.
- 2026-11-28: Final model must run locally on a laptop, entirely offline. Revised v3 is tool-free chat completion; teacher-only source notes are excluded from runtime system prompt. Download, merge, GGUF conversion and offline evaluation remain required after training.
- 2026-11-28: laptop deployment, language model no larger than 4B.
- 2026-11-28: teacher-generated training data, with ASCII generation as a core capability.
- 2026-11-28: GB200 requested; platform hardware assignment remains unverified.
- 2026-11-28: use the installed `distil-cli` skill and hackathon workflow for platform jobs, respecting the user's instructions. Price paid jobs before submission and record their inputs, IDs, costs and outcomes here.

## Lineage

| Entity | ID | Parent | Inputs | Cost | Status |
|---|---|---|---|---|---|
| Draft ASCII pilot Dataset | bc9ef451-4eae-4b99-9b74-6a5f4753d25a | None | `dataset-uploads/ascii-pilot-v1/`, zero data rows | $0 | JOB_SUCCESS |
| Draft text-art pilot Dataset v2 | 23241562-0446-4cd5-91a2-106b50cf49e3 | None | `dataset-uploads/ascii-pilot-v2/`, zero data rows | $0 | JOB_SUCCESS |
| Text-art test smoke | d250a24e-6e96-4230-922a-3f6234ae2544 | 23241562-0446-4cd5-91a2-106b50cf49e3 | 130 returned conversations; v2 config and teacher | $19.20 quoted/reserved, debit not verified | JOB_SUCCESS; REJECTED for project training and benchmark; see review/AUDIT.md |
| Practical knowledge v3 root | 822253b5-1f89-47b7-86b4-2511d4d8c8ad | None | Tool-free job, 15 reviewed factual cards in teacher-only instructions, 8 topic groups, zero data rows | $0 | JOB_SUCCESS |
| Practical knowledge v3 preview | 8f353f78-e918-41b1-be1b-3cb2dfa8ce9c | 822253b5-1f89-47b7-86b4-2511d4d8c8ad | 32 target train conversations; exact v3 root config | $2.88 quoted/reserved | JOB_SUCCESS; 38 raw candidates; not approved for direct training |

## Ledger

No training runs submitted.

## Log

- 2026-11-28: User authorized proceeding to training; selected Qwen3.5-4B. Training has NOT been submitted yet: review found substantive preview defects that need fixing first. User also authorized pushing changes upstream.
- 2026-11-28: Second pull advanced 45bd461 -> e4ca496. Teammate independently removed navigation. Restored local PLAN/README changes and resolved README overlap by preserving the teammate's local-tool application proposal alongside the current direct-knowledge pilot. No unmerged paths remain; temporary backup stash retained until commit.
- 2026-11-28: v3 preview completed JOB_SUCCESS and downloaded: 38 conversations, 35 containing diagrams, 43 fenced assistant diagrams, no mechanical format failures. Full non-navigation conversations inspected. Five navigation rows must be excluded. Remaining output has repeated scenario families, inverted/mixed-projection shelter drawings, incorrect lug ordering, advice to drive on an underinflated spare, and an indoor-stove-with-windows error. Automatic teacher validation missed these. Raw preview is NOT approved for training. Filtering and source-backed corrections are required; do not train directly on this dataset ID.
- 2026-11-28: Pulled teammate updates 3a2f056 -> 45bd461 with `git pull --ff-only`. Temporarily stashed only PLAN.md, restored successfully and dropped the stash; all other local dataset files were preserved. New content includes 51 ASCII illustrations and updated tool-based seed data. Do not automatically treat plant-identification drawings or unreviewed procedural content as factual training labels.
- 2026-11-28: User removed navigation from the training focus because offline maps address it. Prepared v4 with 12 factual cards across 7 domains and no navigation mutator. The already-submitted v3 preview remains pending; do not spend on a duplicate run. Exclude navigation rows from its reviewed output and normalize any retained conversations under v4 before training. No trained model exists. README and MODEL_PLAN mark the earlier tool-oriented plan superseded. Local check: llama-server not installed; about 30 GiB free disk.
- 2026-11-28: Prepared `scripts/prepare_knowledge_pilot.py` and immutable `dataset-uploads/practical-knowledge-v3/`. Original factual paraphrases in `research/practical-fact-pack-v3.json`; reference URLs, boundaries and review method recorded per card. No downloaded training datasets or hand-written training rows. Core topics: shelter construction, fire, meals, natural navigation, car-wheel problems, gear repair, water, outages. Teammate's tools dataset preserved. Local runtime receives no fact pack or tools. Pilot target 32 with batches of 16 to preserve budget after rejected pilot. Dry run on root quoted exactly $2.88 / 144,000 billed tokens; reserved before submission. Free-text tuning defaults (batch 1, learning rate 5e-5), no training submitted.
- 2026-11-28: Installed the official Apple Silicon CLI at `~/.local/bin/distil`; verified version 0.43.0 and that it is current.
- 2026-11-28: Installed the official `distil-cli` skill at `~/.agents/skills/distil-cli`; verified version 16.4.0 and that it is current.
- 2026-11-28: Browser authorization succeeded; `distil whoami` confirmed the user's account, and `distil billing balance` returned $200.00. Session credentials remain outside the repository; restricted the session file to owner read/write.
- 2026-11-28: No dataset generation, training, deployment or paid job was launched during CLI setup.
- 2026-11-28: User said "lets go" after setup. Prepared and uploaded a free, versioned ASCII pilot derived from the teammate's task/tool definitions, preserving the original `dataset/` files. Added diagram generation/revision rules, a matching judge, generation mutators and a validator. Pilot content uses explicitly fictional fixtures, not invented citations to real manuals; it does not yet establish real-world scout correctness. No local synthetic rows were created. CLI validated the bundle and returned JOB_SUCCESS.
- 2026-11-28: Following the hackathon workflow, omit the blind subagent smoke review for the initial pilot; perform direct structural and rendered-diagram review. Training memory smoke decisions remain deferred until actual row lengths and hardware are known.
- 2026-11-28: v1's 128-row test-generation dry run quoted $19.20; no job was submitted. User then provided an illustrated scene with recognizable tent/tree/fire shapes and Unicode arrows, and authorized $200 for everything. Updated the pilot to v2: physical text-art scenes, sequential panels, before/after views, cutaways and redraws; optional Unicode arrows/lines, with ASCII-only request support. The earlier strict-ASCII/64-column/24-line defaults are superseded by this clarification and a 96-column/36-line pilot limit.
- 2026-11-28: v2 passed upload validation. Exact test-generation dry run quoted $19.20 for 128 target conversations (960,000 estimated billed tokens). Reserved $19.20 of the $200 cap before submission; $180.80 remains uncommitted. This pilot is for reviewing teacher capability and candidate test cases, not a frozen benchmark. No training job is authorized by the pilot submission itself; later jobs remain subject to total cap and test-set review.
- 2026-11-28: Submitted test smoke `d250a24e-6e96-4230-922a-3f6234ae2544`; platform accepted it as JOB_NOT_STARTED. Shared its dashboard URL with the user. `scripts/review_text_art.py` is ready to check formatting and render conversations; checked Unicode-arrow support and rejection of tabs, emoji, excessive width and unclosed fences using in-memory fixtures, not dataset rows.
- 2026-11-28: Status confirmed JOB_RUNNING; logs show generation of 128 test conversations from zero examples/context traces. No output batch was yet available at the status check. Billing still showed $200, so retain the $19.20 commitment when planning rather than assuming it remains spendable. Next action: poll this job, download completed output and run `scripts/review_text_art.py` before presenting reviewed samples. Do not submit a duplicate job.
- 2026-11-28: Pilot completed JOB_SUCCESS and downloaded to `synthetic-data-generation-test/smoke-1/output/new/`. It returned 130 conversations with 253 assistant diagram blocks. Format checker flagged 127 rows, predominantly unlabelled fences instead of `text`; 17 rows also had other issues (characters or width). All 130 rows contain diagrams, so the intended nonvisual/clarification balance needs review. Three conversations inspected provisionally; one campsite example's bag placement does not convincingly express the requested left-of-tents relation. No benchmark frozen, no additional paid job submitted. Do not confuse mechanical format checks with semantic approval. Balance still displayed $200 after completion; retain the quoted commitment until accounting is reconciled.
- 2026-11-28: User requested broader internet research, including destroyed car tyres rather than hiking alone. Saved 15 reference candidates in `research/source-catalog.json`, with original summaries, proposed visual tasks and source reuse status. iFixit explicitly prohibits AI-training use without a separate license; excluded from training candidates. Existing pilot is unchanged; future generation and evaluation coverage need to incorporate the broader scope after review.
- 2026-11-28: User challenged the generation. Audited all 130 opening requests and selected full conversations, submitted inputs and job logs. 49 packing + 33 campsite layout + 36 cooking/stove + 7 water setup + 2 routes + 3 other gear/repair. Main failures: narrow/repetitive drawing tasks, no reviewed factual sources, invented procedural fixtures and semantic diagram mistakes. The first upload and generation were prepared by the assistant, so these preparation failures are not attributed to the user. Marked the pilot rejected for training/benchmark use; preserved originals and wrote `synthetic-data-generation-test/smoke-1/review/AUDIT.md`. No new paid job submitted. Latest billing balance still $200; $19.20 remains a quote/commitment, not a verified posted debit.
