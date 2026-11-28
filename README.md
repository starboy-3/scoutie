# Scout Offline

A general offline scout companion for cooking, camp setup, knots, repairs, packing, outdoor learning, first aid and identifying what is safe to eat.

Built for the BIG BERLIN HACK Distil Labs challenge. The hackathon target is a laptop application powered by a language model no larger than 4B parameters.

## Status

Planning and repository setup. The application, training pipeline and model are not implemented yet.

Read [the project plan](PLAN.md) for scope, architecture, training, evaluation and the demo.

## Proposed architecture

- A local browser interface and Python backend.
- A Distil-trained Qwen3.5-4B model, exported to GGUF and served locally with llama.cpp.
- An offline handbook with source references and vetted diagrams.
- SQLite storage for trip context, equipment, food, checklists and notes.
- Local tools for handbook search, trip updates, camp-setup pictures, species identification and first aid.

Training takes place online through Distil Labs. The delivered application is intended to work without internet or a cloud fallback.

## Development

Setup and run commands will be added with the implementation. Keep credentials, downloaded weights, generated model artifacts and personal trip data out of Git.

The training workflow follows the official [Distil Labs hackathon starter](https://github.com/distil-labs/hackathon), which remains a separate reference repository. No starter code has been copied into this repository.

## Evaluation

Compare the untrained base model, trained student and teacher on the same held-out tasks. Measure tool use, grounded answers, constraint retention and multi-turn completion. Verify the exported model on the actual laptop with networking unavailable.

Results will be published after measurement; no performance claims are made yet.
