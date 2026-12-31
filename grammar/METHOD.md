# Grammar sense experiment

## Question

Given a list of meanings and proposed ways to explain each one, which meanings must a learner bring to the first lesson? Keep the entry for every meaning, even when two entries share a spelling, definition or source concept. A lesson may use an earlier lesson. A definition may have several competing explanations. The learner needs one complete explanation.

This study covers the 163 spellings with a suggested grammatical role in the reader at [6fcdca3](https://github.com/jasonkresch/acyclic-dictionary/commit/6fcdca326c91124a0d0daab28ac15c431dbcb361). It holds the published lexical links fixed. The other tagged forms include names, numbers, notation and possible grammatical expressions. The spelling list is a sampling frame. New senses can be added, but identifiers already issued should remain stable.

## Separation and scope

This is an **exploratory extension**. The coordinator had access to project discussion and prepared the measurement, checks and presentation. Three new model contexts without inherited conversation were assigned the grammar inventory, occurrence classification and optimization respectively. They did not receive the prediction register, numerical objectives or earlier trial results. The inventory and usage authors could coordinate sense IDs. The optimizer worked from an abstract graph interface.

The contexts shared a workspace and had tools available. They were instructed to limit inspection to specific inputs. This is weaker than the isolated handoff in the [separation protocol](../research/amendments/2026-12-29-isolation.md). No claim of independent confirmatory evidence is made. Previous training exposure is unknown. A commit preserves the analyses, classification code, optimization code and evaluation procedure before the full production measurement. The coordinator saw work in progress, including examples and inventory sizes. The builder contexts received no scores. Code and inputs can be replayed without a model.

### Inputs

- The exact source is the self-contained reader in `dictionary/Acyclic-Dictionary-Shared.html`. The extraction script checks its SHA-256 before running its offline decoder.
- The inventory and usage authors could inspect the displayed sense rows, the reader's grammar code, `reader/category/view.js`, the tables in `results/category/starts.tsv` and `results/category/inputs.tsv` and the new grammar materials. The displayed row export used for inspection had SHA-256 `34c1f57ca28cf82400e17b4e4ef92c72948f6b629877eadd835506fb6207048a`. It includes examples for reader context. The evaluation extraction omits example sentences and adds stored record IDs and reader status.
- The solver received the abstract interface and could inspect its own code. The evaluation and presentation programs were prepared outside the builders' working directory.
- The three source files are `senses.tsv`, `usage.py` and `solve.py`. Each entry has a unique grammar ID, form, reading, definition, illustrative example, prerequisites and optional qualification. The letter g distinguishes grammar readings from the ordinary s numbers. Apostrophes may be omitted in IDs. Distinct IDs are retained even when analyses coincide.

## Semantics and bookkeeping

**Read the requires column as a proposal.** In a group of space-separated IDs the learner needs all those senses. A vertical bar separates complete alternatives. A dash indicates that no analysis has been offered. Natural-language explanations and examples are for inspection. Their surface words do not silently generate links. The count therefore measures the explicit semantic analysis, not the number of words a child could read without help. Discourse context, reference resolution, morphological conventions, syntax and the ability to combine meanings are outside this phase. Missing distinctions can make a small set look better than it is. A graph proof cannot certify semantic completeness.

A stored definition can serve several senses. The ledger records each tagged occurrence once per stored definition, using lowercased spelling and zero-based Unicode character offsets with an exclusive end. Only the reader's type-3 tags enter this study. It does not catch a grammar word mislabelled as a lexical sense or a missing tag. Separate the number of occurrences with a single listed reading from those selected by a contextual cue. An assignment is a hypothesis. An unassigned use stays open. Examples never create prerequisites.

## Four conditions

1. **Grammar alone** (`separate`). Keep only complete analyses composed entirely of grammar IDs. A reading that needs an ordinary concept in every analysis must be supplied.
2. **Ordinary meanings supplied** (`given`). Give the learner all ordinary senses at the outset, counting the additional grammar required.
3. **Follow word definitions** (`matched`). Retain every lexical edge and add each proposed grammar link to the active definitions that use it. Unresolved tags are external assumptions. This is the main exploratory condition.
4. **Require all uncertain readings** (`all_readings`). Repeat the third condition, requiring all senses of a listed form on each unresolved occurrence of it. This stress test deliberately overcharges ambiguity. Unlisted forms are still outside the inventory. The difference is a sensitivity test, not a confidence interval.

For conditions 3 and 4 the ordinary inputs consist of the 93 English starts and the 52 terminal formula or model senses. As in the reader, a start's descriptive text and a formula's English gloss are explanations. Their grammar tags are inactive. Explicit word prerequisites of a formula remain in force. The 31 entries with only grammar tags in the old graph now obtain their requirements from those tags. An open tag is *not* evidence of a successful reduction. A separate diagnostic propagates the presence of any undecided or out-of-inventory tag through the final chosen graph. It credits only nodes free of such gaps. That diagnostic is still conditional on the annotations and analyses.

## Two costs

- **Sense cost** charges every starting meaning separately. The teaching order uses this metric.
- **Spelling cost** pays once to supply all readings of a spelling. This is a deliberately generous comparison. Its best starting spellings need not be the ones occurring in a minimum set of starting senses. Neither calculation merges dictionary entries.

For each ordinary entry, compute the union of its direct grammar requirements and those of its lexical predecessors, in order of lexical depth. Substitute those requirements for each ordinary ID in a proposed analysis. This projection is exact for the specified dependencies because the lexical graph is acyclic, the ordinary entries have fixed definitions and their starting inputs are supplied. It retains paths that return from an ordinary word to a grammar meaning.

The optimizer seeks the smallest seed set from which repeated application of complete alternatives adds every meaning. A circular component in the union of all choices need not force any seed if another analysis can enter it. A group of meanings does require a seed if every alternative of every member uses a member of that group. The first member learned would otherwise need a previous one. The solver records sets of this kind and also uses bounded exact search. Its deterministic work limit applies separately to each cost. If the bounds fail to meet, report both bounds.

## Verification

The evaluator checks both solutions by closure, validates disjoint lower-bound witnesses, checks the selected alternatives against the input, and rebuilds the full graph with the actual lexical links in conditions 3 and 4. Every edge must point to a strictly earlier level. The optional independent check uses SciPy and HiGHS to ask whether even necessary constraints can be met with one fewer input. It adds constraints proved by the same first-member argument until infeasibility or a contrary witness. The verification program does not provide definitions to the builder.

`teaching-order.tsv` records one order for each condition. Its levels count grammar stages after projecting ordinary dependencies. The full graph also counts individual lexical steps. Starting rows have no active prerequisites, while the original proposals remain in `senses.tsv`. In the status column, *given* means no proposed analysis, *forced* means no eligible analysis escapes its own sense, and *cycle* identifies an additional selected start. Multiple optima can exist.

For a small quality check, sample 60 assigned occurrences without replacement by ordering the SHA-256 digest of `occurrence/{record}/{start}/{end}`. The reviewer can see the proposed reading. Record agreement, clear disagreements and uncertainty separately. This convenience check is neither blind nor a validation of rare readings. Unassigned occurrences are excluded from this particular check.
