# Run records

Copy [the plan form](plan.md) to a new study-specific name. Commit the completed plan before testing. Record the version identifier in the run ledger. An exploratory run stays exploratory if the plan came later.

Use an immutable ID for each run. Save inputs and manifests first, then outputs, logs and failed attempts. For a structural comparison on one already audited table, run the command below from a clean checkout. Replace the example snapshot paths with real frozen inputs once available.

```sh
python3 compare.py data/revisions/r0001/senses.jsonl results/r0001-run01 --grammar data/revisions/r0001/grammar.json --seeds 30
```

The runner checks the prediction digest, uses the same snapshot in all three conditions, refuses an existing output directory and records independent reports, file digests, interpreter version, commit and dirty status. Only a completed run writes summary.json. A dirty tree requires preserving the changes alongside the run. Individual seeded reports are reproducible for a fixed engine and inputs. Timestamps change on replay.

Use an independent source of blinded domain judgments to finish P1. Use adjudicated eligibility and the matched bounds to finish P2. P3 and the later reader studies require separate task construction. A CLI result alone does not establish any of them.
