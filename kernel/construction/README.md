# Mathematical edition • construction notes

This is an exploratory, sense-level proposal. Read every formula together with its original English and its `reason`. A successful formula describes an interpretation in a declared mathematical model. The classifications are editorial judgements, open to correction. The syntax audit establishes structural conditions only.

## Rebuild and verify

Use Python 3.10 or later with its standard library and assertions enabled. In the directory containing these scripts, run the following commands, substituting the location of the original file as needed. Omitting the argument uses `../input/starts.jsonl`.

```sh
python build.py ../input/starts.jsonl
python test_edition.py ../input/starts.jsonl
```

- `mapping.py` maps exact sense labels to formulas, explanations and typed anchors. It includes hand-selected groups of senses with a shared pattern.
- `build.py` contains the cue rules and explicit negative triage. It emits `rows.jsonl`, `kernel.json` and `screening.json` beside the scripts. The input is read only.
- `kernel.py` parses a restricted expression grammar, checks scope and arity, renders notation and collects operator families. `sorts.py` independently checks the sorts of operations and of the final truth-valued expression.
- `test_edition.py` checks source preservation, full replay, accounting, omission of anchors, malformed syntax, switch combinations and worked examples. The finite interpreter covers only the tested fragment.

The input file is the sole source for the senses, IDs, wording and examples. The constructions use mathematical conventions and stated modeling choices. No external dictionary, standards table, source correction, graph result or target coverage was used.

## What the counts mean

There are 3,403 distinct IDs and labels. Records stay in input order, and all input fields are copied unchanged, including `english`, `original` and `examples`. Repeated concepts retain distinct labels. No result propagates through synonyms, concept identifiers or words appearing in a gloss.

| Status | Basis | Senses | Interpretation |
|---|---|---:|---|
| exact | derived | 23 | Self-contained candidate under the chosen semantics, with a construction beyond direct application of one primitive |
| exact | primitive | 2 | Direct interpretation by a paid primitive, identity or predication. Neither is a reduction to simpler terms |
| conditional | anchored | 102 | The proposed relation depends on every named external interpretation listed for that record |
| partial | partial | 81 | A fragment, example, necessary condition, or narrower or disputed reading. It cannot replace the whole gloss |
| none | none | 3,195 | No formula entered. Review depth is recorded separately |

A conservative derived-only count selects `basis == "derived"`. The 25 exact candidates include the two direct interpretations. No candidate is a proof that a speaker, a different semantics or a different formal language would accept the equivalence. External anchor lists are local to one formula. An anchor remains a cost even if it shares a spelling with another row. For example, feet and yards cannot ground each other without an independent scale.

### Screening and review depth

The construction used a full inventory of spellings by part of speech, searches of spelling and gloss text, inspection of selected glosses and examples, and manual selection of promising constructions. The final reproducible cue pass applies case-insensitive regular expressions to every spelling plus its English gloss. Cue groups overlap. `cues` stores all hits, including on rows reviewed by hand. The rules summarize discovery and residual routing. They were developed while reading the source.

| Review | Rows | What happened |
|---|---:|---|
| formula | 208 | Sense-specific entry or reviewed template instance |
| triage | 146 | Gloss examined and deferred with a stated reason |
| screen | 3,049 | No individual semantic decision claimed. These are unreviewed residuals |

All 176 direct mathematical cue hits received a formula or explicit triage. They include 15 exact candidates, 39 conditional readings, 38 partials and 84 deferrals. Other candidates came from wider inspection, including senses missed by that cue. For example, the English spelling “addition” in this source denotes a component added for improvement. Its mathematical spelling was insufficient.

For screen-only rows, the first matched queue gives the residual category. Where no cue matched, capitalization and then part of speech provide a fallback. The 3,049 residuals comprise 418 taxonomic, 565 quantitative or relational, 238 historical or named, 229 natural science, 131 capitalized, 739 remaining nouns, 469 verbs, 230 adjectives and 30 adverbs. These are triage queues. Their names can be misleading for individual senses. The method has no measured recall and does not establish impossibility. `screening.json` gives the residual breakdown and file hashes.

## Reading a formula

For example, `λ a:ℤ, b:ℤ. ∃k:ℤ. a − b = 2 · k` is a binary test of equal parity. The lambda binds every listed argument. The existential binds the witness k. An odd difference fails. A negative even difference succeeds. Every operator and sort is charged through `requires`.

The relation `λ m:ℝ, s:ℝ, d:ℝ. d + s = m` tests whether d is the difference. The output argument is part of the relation. A procedure is represented by its input–output graph in the mathematical rows. Mathematical examples and use notes are explanatory. Substantive additional qualifications affect the assessment of completeness, as explained in each record.

### Machine syntax

`syntax` is a sequence of space-separated `name:sort` declarations, a vertical bar and one restricted expression. It uses Python expression parsing without running the source as code. The ASCII syntax is authoritative when a font makes the mathematical rendering ambiguous.

- Bound arguments and local binders are the only variables. An external symbol is declared as `name:sort — explanation`. An external signature `U>U>R` takes two objects and returns a real scalar. A local declaration can never introduce a named domain-specific predicate as a free constant.
- Expressions use numeric literals, variables, calls, comparisons, parentheses and `and or not`. Arithmetic uses `+ - * / **`. Use only one comparison per node. Decimal literals denote their written rational value.
- `ALL(x,D,p)`, `EX(x,D,p)`, `ONE(x,D,p)` and `KEEP(x,D,p)` bind x in p over a sort or set D. These mean universal, existential, unique existential and filtering. The empty domain satisfies a universal, but fails both existential tests. `LIM(h,0,t)` binds h in a punctured real limit. A required limit must exist and be finite.
- `iff` and `imp` represent equivalence and implication. `atom(x,P)` constructs the ordered subject–predicate clause, with truth evaluated separately by P(x). `plus`, `minus` and `times` construct quoted arithmetic expressions, retaining the operand slots before evaluation. `⟦2 + 3⟧` and `⟦3 + 2⟧` occupy different syntactic positions even though their values agree.
- `cart`, `sub`, `size`, `diff` and `closure` express Cartesian product, non-strict inclusion, cardinality, set difference and positive transitive closure. R(x,y) means ordered-pair membership for a binary graph. `closure(R,x,y)` requires a finite path with at least one edge. Finite counts compare with integers. An infinite cardinal never equals a finite integer.
- `abs`, `floor`, `log`, `inf` and `sup` have their conventional scalar meanings. `log` is base ten. Division requires a nonzero divisor. Guarded cases use the operation only when the guard holds. `dot`, `norm`, `dist`, `edge` and `vec` give inner product, norm, distance, topological boundary and three-coordinate construction.
- Negation takes the immediately following proposition. Comparisons bind more tightly than conjunction, then disjunction, then implications. A quantifier extends rightward to its enclosing delimiter. The displayed middle dot denotes scalar multiplication, including scalar action on a vector.

### Sorts and modeling choices

| Code | Meaning |
|---|---|
| U | Arbitrary nonempty local universe of objects or indices. Its members carry no hidden facts |
| B, W, Prop | Two truth values, a nonempty set of admissible valuations, and truth functions on that shared set |
| Pred, Clause, Quant | Unary predicates on U, ordered copular clauses and truth-valued functions of a predicate |
| S, QS, RS | Sets of objects, rationals or reals |
| Z, Q, R | Integers, rationals and reals in their ordinary ordered fields or ring. Arithmetic widens scalars when necessary |
| Seq | Positions in one finite or countably infinite sequence, with its usual discrete ordering from the first position |
| Expr | Ordered arithmetic expressions over scalar operands with the stated operator tag |
| Rel, Map, Val | Binary graphs on U, total maps from U to U, and total real-valued maps on U |
| J, Fun | A common nonempty open real interval and real-valued functions defined throughout it |
| E, E2, E3 | A common Euclidean space of finite dimension at least two, or exactly two or three dimensions, with a chosen origin |
| Shape, Plan, Solid | Arbitrary point sets in the corresponding Euclidean space. The sort alone does not entail solidity or regularity |

Shape predicates operate on ideal mathematical loci. A geometric point uses singleton support. A circular outline is tested as a whole locus rather than by a few samples. Point-to-set distance is the infimum of distances to members of the nonempty set. A right angle is given by a vertex and directions to two other points. `parallel_s7` requires the same strictly positive distance in both directions, allowing concentric circles as the source example suggests.

The real number construction uses cuts over the already charged rational carrier. The rational number test separately identifies ratios in the real scalar carrier. The two constructions are local characterizations in a kernel that already supplies arithmetic. Likewise, division and multiplication can be characterized using each other only because the kernel supplies their field operations. They cannot jointly bootstrap arithmetic from nothing.

The function test reads “range” as actual image and enforces uniqueness. An alternative codomain reading would change the test. The calculus entries model a real derivative or an antiderivative on a common open interval. They do not purport to cover other mathematical theories of integration. The disputed “or” in the contradictory-proposition gloss is retained in English and the stronger conventional reading is only partial. The BMI multiplier is unfilled. No external constant was inserted.

For unit formulas a real argument represents the numerical size of one unit on a fixed coherent scale. Named unit sizes must be positive and dimensionally compatible. Physical dimensions, dates, currencies, appropriate reference objects, speaker conventions and empirical facts are external assumptions charged to the anchor descriptions. The static checker widens scalar sorts for operator checking. It cannot establish correct units, a valid social taxonomy, actual data, dimensional compatibility, positivity of supplied anchors or lexical equivalence.

## Switching families

For an active set of module IDs, a formula is syntactically available exactly when its `requires` set is contained in that active set. Changing a switch never resolves an anchor or upgrades a partial. Rows with no formula stay unrendered. `operator_ablation` counts the renderings that disappear on removing one family from the complete kernel. Counts overlap and should not be summed.

The switches charge the explicitly used sorts, constructors and operations. They describe this notation, without claiming that one family cannot be defined using another. The geometry metric, arithmetic field operations and analysis limits are substantial mathematical commitments. Variables, typing punctuation, application delimiters and the outer lambda are structural. Primitive equality and inequality share the identity switch. Unique existence charges logic and identity. A typed graph charges relations and sets. Auxiliary parser vocabulary unused in this edition is outside the audited formula set.

The tests run every switch combination and verify anchor removal failures. Worked examples exercise actual stored syntax on finite witnesses, including zero division, ordered operands, negative parity, repeated sequence values, empty and multivalued graphs, truth valuations and distance tests. The tests do not decide unrestricted quantification, real limits, source accuracy or the validity of the proposed readings.
