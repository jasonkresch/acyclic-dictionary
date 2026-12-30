# Mathematical kernel · Edition 1

This branch stores a second reader for the full English dictionary and an auditable set of proposed formulas. The first tab explores the 3,403 starting senses. The other tabs use the unchanged English data. Select **Symbol key** to read the vocabulary, **Compare sets** to vary it, and **Remaining** to examine the senses outside the current candidate set.

[Study results](../results/kernel-1/README.md) · [All proposed expressions](../results/kernel-1/catalogue.md) · [Source credits](../dictionary/SOURCES.md)

## Recreate the edition

Use a clean checkout of the `mathematical-kernel` branch. Run the following from the project root. Choose a new output directory with space for the two projections, the retained copies and a new reader. The reference system used Linux, Python 3.12.16, Node 24.24.0 and standard command-line tools including Bash, sha256sum and cmp. No third-party Python or JavaScript modules or additional corpus downloads are needed. Allow several gigabytes of RAM for decoding and graph checks.

```sh
bash kernel/replay.sh ../kernel-1-replay
```

The script checks the SHA-256 of the English reader, extracts the neutral file and validates its digest. It reconstructs the formula mapping in the new directory, verifies the frozen handoff, runs the builder's tests, recalculates the measurements and compares the new tables to those committed here. The final checks compare the complete embedded English payload, the separately compressed overlay, and every combination of switches. Gzip library versions can affect HTML byte equality. All relevant comparisons of decompressed data must pass.

The HTML is self-contained and requires a recent browser with support for gzip decompression. The links at the top of the project README download the readers. Opening a file's source view on GitHub will not run it.

## Where each record comes from

| Path | Purpose |
| --- | --- |
| [PROTOCOL.md](PROTOCOL.md) and [BRIEF.txt](BRIEF.txt) | Exploratory scoring plan and assignment sent to the separate context |
| [construction/](construction/) | Frozen builder output, interpreter conventions, grammar, typed formula mappings, screening, tests and complete JSON Lines records |
| [handoff.sha256](handoff.sha256) | Digests recorded when the builder froze the data and code, before individual evaluation. The builder's explanatory README arrived separately. |
| [evaluation/extract.cjs](evaluation/extract.cjs) and [prepare.py](evaluation/prepare.py) | Recreate the input by reading the English dataset. Reach calculations stay on the evaluation side. |
| [evaluation/audit.json](evaluation/audit.json) | Reasons for retaining or holding each of the builder's 25 self-contained candidates. These are evaluation judgments. No alternative definitions were substituted. |
| [evaluation/coverage.py](evaluation/coverage.py) | Recalculate lexical and concept counts from module requirements and dispositions |
| [evaluation/reading.py](evaluation/reading.py) and [endpoints.cjs](evaluation/endpoints.cjs) | Measure English dependency paths and identify the eight cases that need extra care |
| [evaluation/verify.cjs](evaluation/verify.cjs) | Cross-check all 512 combinations independently from the packaged rows and module IDs |
| [reader/](reader/) | Attach presentation code and annotations to the unchanged compact English dataset |

## Separation and review

The construction agent ran in a fresh model context with a separate working folder and a neutral handoff sorted by stable ID. It reported using the supplied input and local build files only. Its assignment included no forecasts, example solutions, reach rankings, study links or suggestions about the outcome. The runtime was shared and the environment did not enforce access isolation. No independent record of training exposure is available. The coordinator was aware of previous predictions.

The [plan commit](https://github.com/jasonkresch/acyclic-dictionary/commit/321bc06a7869526b54f8b79cfb4eec8f7eb470c4) preceded new coverage measurements. The builder sent interim progress including examples and draft totals. The [measurement commit](https://github.com/jasonkresch/acyclic-dictionary/commit/8bcdf4c616b7b45190c88471d0cf2f32d2bde1c6) preceded inspection of the complete, frozen individual proposals. The 60-row residual sample was specified after interim counts. The manual second reading, the explanatory comparison of modules and the checks on eight endpoints are exploratory evaluations. No findings were fed back to the builder. These results leave earlier forecasts unchanged.

## What a module means

A module is a bundle of conventions. For example, arithmetic supplies scalar domains and ordinary operations. Disabling arithmetic removes terms that call on those conventions, including types. The reader uses the formula requirements extracted at build time. Turning a module off does not search for equivalent definitions in the remaining language. An operation supplied inside one module may already encode much of a word's meaning.

Each expression is a predicate over its displayed inputs. A functional result can be characterized by the relation between inputs and an output. The outer binder, ordinary application syntax, parentheses and typesetting conventions remain fixed. Review [the formal reference](construction/README.md) and the [module inventory](construction/kernel.json) before comparing kernels. The compact display and machine syntax are stored separately. They are checked against one another in the builder's tests.

These materials use Princeton WordNet 3.0 and the Princeton WordNet Gloss Corpus. WordNet terms and other source notices are retained in [dictionary/](../dictionary/SOURCES.md) and the standalone reader.
