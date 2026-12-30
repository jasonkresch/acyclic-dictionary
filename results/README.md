# Evidence ledger

Synthetic fixtures are for engineering only. Keep numerical findings out of the original prediction file.

| Run | Plan commit | Inputs | Code commit | Artifacts | Decision and limitations |
| --- | --- | --- | --- | --- | --- |
| [Pilot 1](wordnet-pilot-1/README.md) | 649558f, procedural deviations documented | [Digests](wordnet-pilot-1/inputs.sha256) | Frozen inputs and separate builder, evaluation scripts alongside results | [Offline reader](../dictionary/Acyclic-Dictionary-Pilot.html) | Exploratory S3 support. Confirmatory tests unresolved. |
| [Full WordNet 2](wordnet-full-2/README.md) | Exploratory extension, no new registrations | [Source digests](wordnet-full-2/construction/inputs.sha256) | [Construction snapshot](wordnet-full-2/construction/) and independent checks | [Standalone reader](../dictionary/Acyclic-Dictionary-WordNet.html) | Same-inventory reduction of 32.49%. P2 lacks independent review, unchanged grammar and complete coverage. |
| [Kernel 1](kernel-1/README.md) | [Plan before scoring](../kernel/PROTOCOL.md), exploratory | [Neutral extraction](../kernel/evaluation/extract.cjs) | [Frozen construction](../kernel/construction/) and [evaluation](../kernel/evaluation/) | [Mathematical dictionary](../dictionary/Acyclic-Dictionary-Kernel.html) | Fixed formulas, conditional assumptions and semantic review limitations documented. |
| [Kernel 2](kernel-2/README.md) | [Plan](../kernel/atlas/PLAN.md) and [addendum](../kernel/atlas/EXTENSION.md) | [Digests](kernel-2/SHA256SUMS) | [Frozen proposals, evaluation and replay](../kernel/atlas/) | [Offline Atlas](../dictionary/Acyclic-Dictionary-Atlas.html) | Exploratory coverage and alternative physical order. Semantic and model assumptions recorded separately. |
| [Kernel 3](kernel-3/README.md) | [Plan](../kernel/reduction/PLAN.md) | [Digests](kernel-3/SHA256SUMS) | [Proposals, comparative tests and replay](../kernel/reduction/) | [Physical reduction](../dictionary/Acyclic-Dictionary-Reduction.html) | All ranks checked. Model coverage is conditional. The ratio test and two geology intermediates followed initial inspection. |
| [Paths](kernel-4/README.md) | Exploratory reader audit | Frozen Study III bundle | [Reader and tests](../kernel/paths/) | [Two-way reader](../dictionary/Acyclic-Dictionary-Paths.html) and [54-case audit](kernel-4/math-paths.tsv) | Recorded reach, with examples of missing meaning in grammar annotations. The two illustrations do not change the graph. |

Every empirical run, even a failure, gets a new entry. Include an archive digest and retrieval location if the evidence is too large for Git. Check source terms before transferring any text. Never replace a previous run with its correction.
