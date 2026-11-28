# Text-art teacher pilot

**Disposition: rejected for project training and benchmark use.** See `review/AUDIT.md` and `review/disposition.json`. Preserve the raw outputs as evidence; do not feed this batch into a training run.

Parent: `23241562-0446-4cd5-91a2-106b50cf49e3`
New Dataset: `d250a24e-6e96-4230-922a-3f6234ae2544`
Dashboard: https://app.distillabs.ai/datasets/d250a24e-6e96-4230-922a-3f6234ae2544
Teacher: `zai.glm-5.3-low-thinking`.
Split: test; target: 128 conversations; not a frozen benchmark.
Price: $19.20 dry-run quote; within the user's $200 total cap.
Status: JOB_SUCCESS. Downloaded 130 conversations, containing 253 assistant diagram blocks. Initial format review is in `review/format-report.json` and `review/review.html`. Balance still showed $200, but the quoted $19.20 remains committed until reconciled.

The exact config and job description are in `input/`. This is a side branch for direct teacher/format review. Do not continue full generation from this smoke Dataset; use the parent after reviewing results.

```sh
distil dataset generate-synthetic-data-test --dry-run --output json 23241562-0446-4cd5-91a2-106b50cf49e3
distil dataset generate-synthetic-data-test --output json 23241562-0446-4cd5-91a2-106b50cf49e3
```

Review pending: row count; diagram count; format errors; spatial/semantic correctness; recognizable silhouettes; preservation of constraints; coverage; and duplicate scenarios. Synthetic fixture consistency is not a validation of real-world outdoor advice.

Initial review: all 130 conversations contain diagrams. 127 rows violate at least the requested fence language; 17 rows have additional character/width issues. The teacher generally used unlabelled Markdown fences, which render but differ from the written contract. A sample campsite drawing also failed to clearly express a requested spatial relationship. Full semantic/coverage review and any normalization decision remain pending. Do not use this as an agreed benchmark yet.
