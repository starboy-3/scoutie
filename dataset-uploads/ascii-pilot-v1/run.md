# ASCII pilot upload

Dataset: `bc9ef451-4eae-4b99-9b74-6a5f4753d25a`
Dashboard: https://app.distillabs.ai/datasets/bc9ef451-4eae-4b99-9b74-6a5f4753d25a
Status: JOB_SUCCESS. Upload cost: $0. No generation/training job started.

Prepared by `scripts/prepare_ascii_pilot.py` from the teammate's task definition. Source checksum is in `provenance.json`. Only `config.yaml` and `job_description.json` were uploaded, using explicit CLI file flags. Train, test and traces were omitted, so all splits start empty.

This is a draft pilot, not the frozen production training contract. Its mutators target ASCII behavior using fictional scenario facts; it preserves the broader tool definitions but excludes unreviewed medical/edibility content from this pilot's generation.

```sh
distil dataset create --config dataset-uploads/ascii-pilot-v1/config.yaml --job-description dataset-uploads/ascii-pilot-v1/job_description.json --output json
```
