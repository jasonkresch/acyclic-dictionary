# Which starting meanings can mathematics express?

30 December 2026 · Exploratory edition 1 · A project proposed by Jason K. Resch

[Open the download on GitHub](../../dictionary/Acyclic-Dictionary-Kernel.html) and use **Download raw file**. Save and open the HTML locally. Or read the [208 side-by-side proposals](catalogue.md) directly on GitHub.

**The first pass produced 19 provisional derived definitions and 2 direct mappings.** These 21 senses represent 21 distinct WordNet concepts among the 3,329 concepts that account for the English dictionary's 3,403 starting senses. Accepting all 19 derived candidates would leave 3,384 supplied English senses. Including the two direct mappings would leave 3,382 plus the entire kernel. This is a conditional accounting exercise. No English definition, prerequisite or starting status changed.

## What we found

| Assessment | Senses | Interpretation |
| --- | ---: | --- |
| Derived | 19 | An expression combines declared operations and types without additional anchors. |
| Direct mapping | 2 | `same_s3` uses identity. The copula `be_s2` uses predication. The learner already has the relevant operation. |
| Conditional | 102 | An external fact, scale or relation is needed. The assumptions appear alongside the notation. |
| Partial | 81 | A useful part of the meaning has a formula. |
| Held for review | 4 | A second reading identified a counterexample or a scope issue. |
| Individually deferred | 146 | The builder inspected the sense and recorded a reason for deferral. |
| Automatically screened only | 3,049 | No formula was entered. Further review may yield more definitions. |
| **All starting senses** | **3,403** | **3,329 distinct WordNet concepts** |

The [complete ledger](senses.tsv) preserves both the builder's proposal and the assessment. The builder tagged 25 candidates as exact under its stated mathematical interpretations. The [second reading](../../kernel/evaluation/audit.json) retained 21 provisionally. Four were held. Perfect semantic equivalence has not been certified, and coverage is not an upper bound on what these modules can express. The fraction of starts with any recorded expression is 208/3,403 (6.11%). The fraction with a retained self-contained candidate is 21/3,403 (0.62%).

### Three distinctions worth testing

- **Structure can replace a verbal circle.** The sense `reciprocal_s2` describes two numbers whose product equals one. The condition `x · y = 1` picks a unique real y for each nonzero real x. It correctly yields no solution for zero. Multiplication and the number one have already been supplied.
- **A relation can leave its scale undetermined.** For `are_s1`, the equation `u = 100 · m²` supplies the conversion once the length of a metre is available. Without that reference, the same formula fits many physical scales. Similarly, the position of yesterday depends on a calendar and on which day is today.
- **A precise test can still be too broad.** The proposed test for `parallel_s7` accepts any two separated singleton sets. The everyday alignment of rows or lines needs more structure. Other held senses are `circular_s2`, `straight_line_s1` and `differentiation_s2`.

Derived here means a compound expression under the chosen conventions. The arithmetic package already includes multiplication, division and both rational and real domains. The inverse-operation formulas and the two number-domain characterizations use that prior knowledge. They provide no independent construction of those operations or domains from scratch. Module count is not a measure of information content.

## What happens when we change the kernel?

The nine modules are identity, logic, predication, membership and sets, relations and tuples, arithmetic, order, real analysis and Euclidean geometry. The [module key](../../kernel/construction/kernel.json) gives their interpretations. Type declarations and hidden costs matter. For example, using a set of real scalars invokes both sets and arithmetic.

| Modules in the selected cumulative order | Derived | Direct | Conditional | Partial |
| --- | ---: | ---: | ---: | ---: |
| None | 0 | 0 | 0 | 0 |
| Identity | 0 | 1 | 0 | 0 |
| Add logic | 0 | 1 | 0 | 1 |
| Add predication | 1 | 2 | 0 | 7 |
| Add sets | 1 | 2 | 3 | 12 |
| Add relations | 3 | 2 | 40 | 19 |
| Add arithmetic | 13 | 2 | 71 | 39 |
| Add order | 16 | 2 | 100 | 65 |
| Add real analysis | 17 | 2 | 100 | 69 |
| Add geometry | 19 | 2 | 102 | 81 |

The marginal effect depends on which other modules are enabled. The first four modules in that order support **one** derived formula. A different four, identity, logic, relations and arithmetic, support **ten**. Removing identity alone from the full kernel disables 18 of 19 derived formulas. Removing arithmetic alone disables 15. Those two losses overlap. The results concern the stored expressions. A second expression for the same meaning could change this picture.

Use **Compare sets** for one-switch changes, the range at fixed module count and a cumulative table. Choose a module row to inspect the affected senses, or a bar to try a set with the largest number of derived candidates at that size.

[All 512 combinations](subsets.tsv) · [Each removal](omissions.tsv) · [Cumulative order](ladder.tsv) · [Best and worst by size](envelope.tsv)

## Effect on other definitions

There are 203,538 nonstarting entries. An entry is counted once even when several paths lead to the same start. These results reference the English graph without reordering it.

| Candidate set | Uses at least one | Also uses other starts | Reaches only this set and at least one member |
| --- | ---: | ---: | ---: |
| 19 derived | 183,132 | 183,131 | 1 |
| All 21 | 199,342 | 199,334 | 8 |

High reach does not imply that a learner can decode a definition. Of the [eight apparent successes](endpoints.tsv), three have the gloss “be in charge of.” The English annotation treats “in charge of” as grammar. The only active link is the copula. The mathematical reading of the copula cannot supply the missing concept of authority. The case `continuously_s1` also deserves scrutiny because “at every point” leaves quantification to the grammar policy. The descriptive counts exclude 31 entries with no reachable starts. The earlier 11 incomplete entries remain in the inventory.

[Reading-chain totals](reading.json) · [All eight entries and unlinked spans](endpoints.tsv)

## Why do some meanings remain open?

The [category table](categories.tsv) separates different obstacles. Among the conditional proposals, 15 involve comparison or order, 13 involve measures and conversions, 12 involve calendars and time, 12 involve rank or succession, 11 involve participation or classification and 10 involve monetary scales. Categories group the chosen readings. They are provisional.

| Example | Missing information or limitation |
| --- | --- |
| `kind_s1` | A mathematical predicate picks out a set. Which properties mark a meaningful category requires a criterion of relevance. |
| `member_s1` | Membership in an arbitrary set leaves out what constitutes belonging to a social group. |
| `other_s1` | Taking the complement of a set requires the preceding discourse to fix its referents. |
| `number_s1` | Finite cardinality misses indefinite quantities allowed by this reading. |
| `not_s1` | Reversing a truth value leaves the scope of ordinary word and phrase negation unresolved. |
| `exist_s1` | Quantification presupposes a domain. Which objects count as actually existing needs an interpretation. |

I also examined a [reproducible sample of 60 automatically screened entries](sample.tsv). I found no clear additional self-contained formula in that sample. The cue category can be misleading. For example, `sector_s4` mentions 512 bytes, yet its intended meaning depends on how a storage device allocates space. `sergeant_s2` requires a rank in a particular institution. `open_s7` suggests a change of state, but a generic transition leaves the target state unspecified. The sample was exploratory and unblinded. No estimate of recall follows from it.

A useful next test would supply a small shared group of external references for one domain and ask how many conditional formulas that group makes usable. Count each interpretation and its rules, record distinct senses gained, and compare with a control that supplies those senses directly.

## Reproducibility and limits

The [protocol](../../kernel/PROTOCOL.md), [construction snapshot](../../kernel/construction/), [evaluation notes and replay instructions](../../kernel/README.md) and [verification report](verification.json) accompany this edition. All 15 construction tests passed. A separate implementation checked every module subset against the delivered annotations, and a clean replay reproduced all tables and the HTML byte for byte. The original English dataset is byte-identical in the two readers.

The builder worked in a fresh context without the prediction register. Runtime access was shared. The coordinator's second reading was unblinded. This study cannot confirm prior hypotheses. A future test of equivalence needs independent readers and difficult counterexamples, particularly for the four held senses.

This edition uses Princeton WordNet 3.0 and the Princeton WordNet Gloss Corpus. See [citations and notices](../../dictionary/SOURCES.md).
