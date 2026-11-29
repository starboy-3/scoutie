# Scoutie

A general offline practical-skills companion that teaches shelter construction, cooking, fire, repairs, roadside tasks, water treatment and household disruptions with clear instructions and text diagrams.

The broader application draft also includes packing, outdoor learning, first aid and species identification through local content tools. Those modules are preserved in `dataset/` and `content/`; the current knowledge-training pilot is focused on direct practical instruction.

Built for the BIG BERLIN HACK Distil Labs challenge. The hackathon target is a laptop application powered by a language model no larger than 4B parameters.

## Run the chat app

The working demo uses a local iMessage-style interface and **our fine-tuned Qwen3.5-4B on Distil cloud**. It needs internet; fully offline inference has not been verified yet.

```sh
python3 app/server.py
```

Open **http://127.0.0.1:8765**. Python 3.10+ and an authenticated `distil` CLI are required. The app supports multiple saved conversations, search, follow-up messages, copy, retry, and monospace diagrams. Chats are stored in the browser. Prompts and conversation history are sent to Distil for inference.

The current deployment configuration is [app.json](deployment/scout-best/app.json). Its linked inference key belongs in the ignored `.secrets/scout-demo.json` as `{"secret":"YOUR_LINKED_KEY"}`; never commit it. The training prompt is loaded from [job_description.json](deployment/scout-best/model/job_description.json). The app appends a casual Scoutie voice instruction from [style-prompt.txt](app/style-prompt.txt); official evaluation scores were measured without this addition. A teammate needs their own authorized linked key or a securely shared team key to run the app.

Distil deployments last up to **six hours total or one idle hour**. The current session began at 11:27 CET on November 29, 2026. The app displays when the session ends. Renewing requires a new paid deployment and endpoint, linking the key, and updating `deployment_id` and `endpoint_name` in app.json. There is no fallback model: failed requests remain retryable rather than silently using a different model.

## Training status

Verified demo model: **43 → 86 (+43 points)** on the unchanged 16-conversation / 20-turn synthetic development evaluation. These are judge scores, not factual accuracy. The selected model is [iteration 4](https://app.distillabs.ai/slms/70b338e2-e978-47d0-925b-fcce6fcddcff), trained on 444 reviewed conversations. A seed repeat scored 46.25 → 76.75, so the maximum result is not a stability guarantee.

Iteration 5 finished on 569 reviewed conversations: **42.75 → 86.5 (+43.75 points)**. This is the highest reported lift, but the small gain is within observed run variability. Its predictions await audit; the verified demo still serves iteration 4. The [training status](training-status.json) records model IDs, evidence, review outcomes, and the **$82.18 reserved / $200 cap** ledger. Pending runs do not replace the demo model until evaluated.

The knowledge model teaches shelter construction, cooking, fire, repairs, roadside tasks, water treatment and household disruptions directly, without retrieval. Navigation is excluded. Teacher-generated training data is independently reviewed; the frozen evaluation is not copied into training.

## Implementation

- Python standard-library HTTP backend, bound to localhost.
- Distil-hosted fine-tuned Qwen3.5-4B with the training system prompt plus an app-only conversational style instruction, original sampling settings, and thinking disabled.
- Plain HTML/CSS/JavaScript interface, blue and gray message bubbles, and preserved text-diagram spacing.
- API credentials stay server-side. Model text is rendered using text nodes, not HTML.
- Model weights and LoRA adapter are downloaded locally for future offline deployment; a working local runtime is still pending.

The teammate's original tool-oriented proposal remains in `dataset/` and `content/`. [PLAN.md](PLAN.md) and [MODEL_PLAN.md](MODEL_PLAN.md) describe the original offline target; this cloud demo is the currently verified runtime.

The training workflow follows the official [Distil Labs hackathon starter](https://github.com/distil-labs/hackathon), which remains a separate reference repository. No starter code has been copied into this repository.

## Evaluation

Compare the untrained base model and trained student on the same held-out tasks, prompt and settings. Measure factual instruction quality, constraint retention, diagram correctness and multi-turn adaptation. Verify both equally quantized models on the actual laptop with networking unavailable. A teacher answer is supervision, not proof of correctness.

The current measured scores and their limitations are reported above and in training-status.json. Full offline evaluation remains pending.
