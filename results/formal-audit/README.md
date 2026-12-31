# Mathematical audit of the starting senses and grammar

30 December 2026 · Exploratory review of [the frozen reader](https://github.com/jasonkresch/acyclic-dictionary/tree/1027fc28cd87bcb8544777a43c78771ca275d42a). All counts concern this WordNet edition. No study prediction, definition, supplied input or graph edge changed.

[Browse the 500 starts](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-audit) · [Browse the grammar forms](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-audit-grammar) · [Test coverage](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-audit-inputs)

## How much does a single link matter?

In this edition, *personally* means “as yourself.” Just one definition uses that sense directly. The entry [go_through_s1](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#go_through_s1) reads “experience personally what happens during an event or period.” Its dependents carry that requirement to 193,163 other senses in total, counting the direct user. Whether *personally* contributes something essential here merits close review.

The experiment keeps all 52 model inputs, the same English ranking and every definition. It changes which of the 31 entries made entirely of grammar tags the reader receives. For each sense we require every recorded prerequisite, without allowing alternative definitions. Percentages count supplied and derived entries among all 206,941 labels. The test leaves the language's ordinary grammar in place.

| Grammar-only senses supplied | With 300 English starts | With all 500 |
| --- | ---: | ---: |
| All 31, the published basis | 204,026 · 98.59% | 206,941 · 100% |
| All except personally_s1 | 13,505 · 6.53% | 13,777 · 6.66% |
| All except alone_s6 | 43,807 · 21.17% | 44,136 · 21.33% |
| All except first_s13 | 81,158 · 39.22% | 81,588 · 39.43% |
| Only personally_s1, alone_s6, first_s13 | 201,679 · 97.46% | 204,466 · 98.80% |
| The same three plus thereof_s1 | 203,927 · 98.54% | 206,842 · 99.95% |
| None of the 31 | 13,474 · 6.51% | 13,746 · 6.64% |

Withholding an input tests the graph as written. It does **not** show that learners must already understand the word or that an alternative definition is impossible. The reach of different senses overlaps. The spectacular drop for *personally* comes from a single route, so its reach is weak evidence for semantic primitiveness. Twenty of the 31 have no downstream dependents.

Two further routes deserve scrutiny. In *sentence_s1*, “stand alone” concerns grammatical completeness. In *here_and_there_s1*, “first this place and then that” describes a sequence. The senses of *alone* and *first* selected in these phrases have 162,804 and 125,352 downstream users respectively. A phrase-level review could test whether these links preserve the right distinction. An illustrative phrase should move to an example only if its omission preserves the sense.

## What the kernel can specify

The 500 English labels correspond to 492 synonym groups. The 31 additional grammar-only labels correspond to 15 groups. Each label was evaluated against the nine existing modules. An arbitrary mathematical argument such as a set or a linear order is allowed. Giving a symbol to an interpreted concept does not eliminate the need to understand that concept.

| Assessment | English starts | Grammar-only inputs |
| --- | ---: | ---: |
| Full candidate accepted by both reviews | 2 | 12 |
| Reviews differed on full coverage | 0 | 4 |
| Needs an outside interpretation, scale or model | 110 | 2 |
| A formula captures part of the gloss | 156 | 1 |
| No useful formula identified in this review | 232 | 12 |
| **Total** | **500** | **31** |

The full candidates represent five distinct glosses across both inventories.

- **[previous_s1](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#previous_s1)** means immediately preceding. For x and y in a specified strict linear order D, require x < y and no z in D strictly between them. A dense order has no immediate predecessor. The choice of which time points or events to order still matters.
- **[number_s1](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#number_s1)** has the reading n = #U, the cardinality of a collection of distinct units. Both reviewers treated “indefinite” as an unspecified count. If the collection has no settled membership, the formula alone cannot select it. The older supplementary note in the reader preserves this caution.
- **100**, **144** and **first** account for five, two and five grammar-only labels respectively. Two products, 10 × 10 and 12 × 12, cover the numerical glosses. The first element of a specified order precedes every other distinct element.

Three readings of *alone* admit a singleton model, C = {x}. The question is who or what belongs in C. The fourth disagreement concerns the scale convention behind *milliard*. The supplied gloss says “a billion.” The competing assessments are retained.

For **not_s1**, ¬p correctly flips a proposition’s truth value. WordNet also includes negation of a word or group of words. Identifying the negated constituent and its interpretation is a grammatical task. The separate grammar tag **NOT** occurs in an example of a logical operator, where the Boolean reading applies. For *large_s2*, m(x) > a becomes meaningful only after a measurement and a reference population are chosen.

Full candidates are suggestions for a future test. Accepting an additional symbol or supplying an interpretation can shift costs out of English. No reduction of the 500 has been credited here.

## What “grammar” contains

There are 490,928 tagged spans counted once per stored gloss, or 843,893 after expanding shared glosses to every sense label. The reader groups 2,512 surface spellings into 2,495 lowercase keys. The following counts describe candidate readings of forms. The tag counts measure how often those spellings occur and **do not** assert that every occurrence has the same interpretation.

| Form assessment | Distinct forms | Stored tags for those forms |
| --- | ---: | ---: |
| Numeral syntax only | 1,494 | 10,050 |
| A formal reading for an observed use | 149 | 116,050 |
| Conditional interpretation | 173 | 285,440 |
| Grammatical function | 89 | 78,761 |
| Content word or name in the sample | 433 | 445 |
| Symbol, fragment or special notation | 155 | 180 |
| Uncertain | 2 | 2 |
| **Total** | **2,495** | **490,928** |

The 433 possible content words and names are a long tail. Their 445 tags constitute 0.091% of stored occurrences. They warrant review before relying on those tags as evidence of a grammatical dependency. For example, a brand name does not acquire a grammatical role because its source annotation placed it here. Likewise, 007 identifies a fictional operative, 9/11 names an event in context and 140/90 records a pair of measurements. A bare numeral can have a precise numerical value while its reference remains unsettled.

### Checking readings across contexts

The 100 most frequent forms account for 474,794 stored tags (96.71%). A second screen viewed 12 separate gloss contexts for each of these forms. A consistent formal role was found in 13 samples. Another 44 showed mixed uses, 21 performed grammatical functions and 22 required an external interpretation. These are sample judgments, not universal laws.

- *Some* could introduce a witness and *no* could exclude every witness in their samples. The stable group also includes literal numerals and truth-conditional simplifications. The contrast conveyed by *but* goes beyond conjunction.
- *And* can join two predicates or form a group. *Of* connects a material to an object in one phrase and a king to a place in another. A formula for “first of” models the whole construction. The ordering comes from “first.”
- A quantity or predicate can have a mathematical representation without resolving which grammatical construction surrounds it. Review actual uses before replacing a spelling throughout the dictionary.

## Evidence and limitations

- [All 500 starting senses](starts.tsv) and [all 31 grammar-only inputs](grammar-inputs.tsv) include glosses, formulas where available, reasons and downstream counts.
- [All grammar forms](grammar-forms.tsv) include observed spellings, counts, sample labels, assessment and limitations. [The second grammar check](scope-check.tsv) lists each of the 100 most frequent forms.
- [All 501 English prefixes in 38 scenarios](sensitivity.tsv) and [summary counts](summary.json) are machine-readable. [Reproduction instructions and review records](../../reader/audit/) describe the samples and tests.

This is an exploratory AI-assisted editorial audit. The reviewers ran with fresh conversation contexts and limited inputs in separate working directories on a shared system. They were not independently recruited human annotators or physically isolated systems. The 89-sense second pass deliberately included every initially successful candidate, duplicate glosses and selected difficult cases. The audit enumerates all forms and counts all tags. It does not individually adjudicate all 490,928 occurrences. Formal checks test mathematical behavior and graph arithmetic, not equivalence to human meaning.
