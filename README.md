# Scout Offline

A general offline practical-skills companion that teaches shelter construction, cooking, fire, repairs, roadside tasks, water treatment and household disruptions with clear instructions and text diagrams.

The broader application draft also includes packing, outdoor learning, first aid and species identification through local content tools. Those modules are preserved in `dataset/` and `content/`; the current knowledge-training pilot is focused on direct practical instruction.

Built for the BIG BERLIN HACK Distil Labs challenge. The hackathon target is a laptop application powered by a language model no larger than 4B parameters.

## Status

Corrected teacher-data generation is in progress. The earlier layout-focused pilot was rejected. No model training has started and no trained weights exist. See [training status](training-status.json) for current job IDs, review outcomes and the $200 budget ledger.

The active preparation bundle is [practical-knowledge-v5](dataset-uploads/practical-knowledge-v5/job_description.json), supported by [12 factual reference cards](research/practical-fact-pack-v4.json). It teaches answers directly without tools or retrieval at inference. Navigation was removed from the training focus because offline maps already address it. The teammate's original tool-oriented draft remains in `dataset/` for reference.

Read [the project plan](PLAN.md) for scope, architecture, training, evaluation and the demo.

The [model training plan](MODEL_PLAN.md) details the student model, training examples, dataset construction and evaluation.

## Proposed architecture

- A local browser interface and Python backend.
- A Distil-trained Qwen3.5-4B model, exported to GGUF and served locally with llama.cpp.
- A monospace renderer for the model's generated diagrams.
- A short system prompt and conversation history; the teacher-only reference pack is not supplied at inference.

The teammate's application proposal additionally includes an offline handbook, SQLite trip state, and local tools for handbook search, trip updates, camp-setup pictures, species identification and first aid. These local extensions do not require cloud inference; they are not dependencies of the current tool-free knowledge pilot.

Training takes place online through Distil Labs. The delivered application is intended to work without internet or a cloud fallback.

## Development

Setup and run commands will be added with the implementation. Keep credentials, downloaded weights, generated model artifacts and personal trip data out of Git.

The training workflow follows the official [Distil Labs hackathon starter](https://github.com/distil-labs/hackathon), which remains a separate reference repository. No starter code has been copied into this repository.

## Evaluation

Compare the untrained base model and trained student on the same held-out tasks, prompt and settings. Measure factual instruction quality, constraint retention, diagram correctness and multi-turn adaptation. Verify both equally quantized models on the actual laptop with networking unavailable. A teacher answer is supervision, not proof of correctness.

Results will be published after measurement; no performance claims are made yet.
