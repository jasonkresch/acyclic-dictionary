# From definitions to a reproducible experiment

**Stage of work** · Design and software validation. No English corpus, experimental findings, independent review or external registration yet. This protocol fixes a workflow. The specific sources, language ratings and reader models still need to be frozen before their respective tests.

## Three questions with different answers

1. For a specified set of definitions, how many meanings must be supplied in advance?
2. If we permit faithful alternative explanations, how far can we lower that number while keeping the dictionary useful?
3. Which relations can an unfamiliar reader recover, and how much do they help with new material?

The first two concern the existence of an order. The third concerns learning from evidence. Never score the third by counting cycles.

## Build a corpus without steering the result

### 1 · Rank and freeze

Start with a 20,000-lemma English target. Preserve nested 2,000 and 10,000 subsets as diagnostics. Prefer a pinned edition of [wordfreq](https://github.com/rspeer/wordfreq) for ranking. Before fetching outcome measures, document normalization, inflection aggregation, ties, contractions, names, hyphenation, numeric strings, grammatical words and missing entries. Record a deterministic selection script and an exclusion table. A missing source entry stays visible. Avoid selecting the easiest 20,000 to define.

### 2 · Preserve the sources

Use the [Princeton WordNet Gloss Corpus](https://wordnetcode.princeton.edu/glosstag.shtml) aligned to WordNet 3.0 as the first candidate. Other sources include [Open English Wordnet](https://en-word.net/downloads), [Simple English Wiktionary](https://kaikki.org/simplewiktionary/English/index.html) and [Webster's 1913](https://www.gutenberg.org/ebooks/673). Record edition, digest, terms and transformations separately. WordNet derivatives share a lineage. Treat them as related even if the software packages have different names.

Preserve an unrestricted copy only when the source terms allow it. Keep [Princeton notices](https://wordnet.princeton.edu/license-and-commercial-use), [Open English attribution](https://en-word.net/) and [Wiktionary terms](https://en.wiktionary.org/wiki/Wiktionary:Copyrights) with the relevant editions. Keep the raw archive, extracted text, annotations, gloss revisions and published exports distinct. A public code license would not grant rights to upstream data.

### 3 · Resolve meanings

Apply the [sense identity decision](amendments/2026-12-29-sense-identity.md) before freezing the original graph. Each lexical sense has a permanent ID, a stable readable label and an explicit part of speech. Every word occurrence requires an intended sense, including grammatical words. Track additional grammatical conventions separately.

Freeze a rule for retaining common meanings by part of speech before counting cycles. Retain alternate senses needed to interpret definitions even if they are rare. Preserve syntax and word order even when the solver uses only the dependency sets. Include phrasal verbs and idioms as units where warranted. Log annotation source, uncertainty, separate readings and human adjudication. Resolve dependencies outside the target vocabulary recursively. Report unresolved tokens, boundary growth, omitted entries, lexicalized multiword expressions and grammatical assumptions.

### 4 · Establish the original graph

Draw an edge from a sense to each sense required for a complete definition. A single self-reference counts as a cycle. Strongly connected components locate the regions needing attention. The proportion of vertices on cycles differs from the number of meanings needed to break the cycles. Count both. Compare the sense graph with a deliberately collapsed lemma graph.

Define the baseline on the same inventory as the rewrite. Freeze an original source candidate for every sense. Keep an additional control allowing other equivalent source definitions. Never compare two baseline sizes with different coverage and claim a reduction in the minimum.

### 5 · Propose and judge alternatives

Editors receive an opaque ID, the intended reading, positive use cases, confusable senses and the original source gloss. They may receive the local blocked dependencies but never a requested endpoint, cost score or list of privileged words. Produce candidate alternatives in ordinary English. Preserve rejected suggestions with their source.

Ask two independent reviewers to judge both directions of meaning preservation using fresh contexts, plausible counterexamples, distinctions between neighboring senses and clarity. Randomize candidate labels. A third reviewer resolves disagreements. Any unresolved change remains ineligible. Freeze review instructions, reviewer identities or pseudonyms, agreement statistic and acceptance thresholds before the first review. Rerun blind checks on the selected dictionary to detect selection bias. An adjective defined as “having the quality of X” can conceal the same dependency under a related form. Audit derivations and synonyms explicitly.

### 6 · Eliminate cycles with a certificate

For each meaning v, retain a set of candidate prerequisite sets. A given choice requires **all** its prerequisites. Learning v needs **one** valid choice. A learner starts with a base B and repeats the following step until no new meaning can be added.

```text
Known at time 0 = B
Known at time t+1 = Known at time t plus each meaning with
                     a complete candidate supported by Known at time t
```

A successful construction returns a concrete order and definition for every non-base meaning. That order proves an upper bound. A set of senses in which every candidate for every member refers to at least one member of the same set must contain a base sense. Disjoint sets with this property give a lower bound, even with rewrites. An optimizer can leave a gap between these bounds. Report the gap.

The included solver uses mandatory edges, disjoint cycles, residual closed groups, a deterministic greedy construction and exhaustive search for very small inputs. Its answers are relative to the eligible candidate pool. A base choice does not prove that a particular word is intrinsically indefinable. Future work can use branch-and-bound or an integer model to narrow the intervals. Never optimize over predicted domains.

### 7 · Assess the result

Measure coverage, retained and auxiliary senses, base size, token count, prerequisite depth, distinct transitive reach, self-loops, grammar assumptions, editor labor and independent quality judgments. Compare fixed originals, existing alternatives and reviewed rewrites. Compare multiple near-minimum solutions. Keep analysis labels in a separate file inaccessible to optimization. The toy code reports only structural diagnostics and does not yet compute all these measures.

Freeze a separate independent replication using different source definitions and review teams. Share a new dated analysis plan for each experiment before running it. Retain the original [predictions](prestudy/Predictions-v1.md) and all deviations.

## The reader experiments

Complete the [independent handoff](../experiments/handoff.md) before making reader inputs. Generate each anonymous view after the construction freeze from the same sense inventory as the readable and labeled views. Verify its permitted projection using a withheld inverse mapping.

Run the progression discussed at the outset. In each case give baseline and intervention the same evaluation material and compute budget. Avoid answer leakage via spelling, stable ID order, punctuation, cognates, identical glosses, source numbering, tokenization or a pretrained reader's access to the exact dictionary.

| Condition | Available information | Example question |
| --- | --- | --- |
| A | Anonymous dependency graph only | Which concepts play similar roles? |
| B | Anonymous ordered definitions | How much does composition add? |
| C | Same text with number notation recognizable | Does numerical structure help identify referents? |
| D | Ten independently selected meanings supplied | How many new correspondences become recoverable? |
| E | One hundred supplied meanings | Does the ranking of dictionaries reverse? |
| F | Additional books in the unfamiliar vocabulary | Do recovered meanings predict new uses? |

Distinguish a reader with no labeled examples from a reader with no background concepts. For alignment tests the independent reference system is prior knowledge. For a reader trained from scratch, score held-out relation prediction separately. Retain realistic text and sample-size controls. Compare with degree-preserving rewiring, shuffled order, lexical-frequency baselines and rewrites selected irrespective of cyclicity. Freeze semantic-family splits and the full metric definitions before evaluation. Record more than one valid answer for locations that are structurally interchangeable. Restrict results to the observable task.

## Separation of work

The formal language experiment has its own [specification](../formal/README.md). Never import its interpreter into the English editor or use its primitives as a definition prompt. If an evaluator must know how to interpret a symbol, make that cost explicit. The word “understanding” here can refer to prediction, discrimination, grounding or subjective experience. Define the particular outcome before drawing conclusions.
