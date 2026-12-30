# Numbers, mathematical structures and elemental identity

Run from the directory containing the supplied inventory and this build folder, using Python 3.8 or later and only its standard library.

```
python3 build/build.py all.jsonl output.jsonl
python3 build/test_build.py all.jsonl
```

The deterministic join uses reviewed WordNet concept IDs. It retains each matching label as a separate key and adds no new lexical senses. The file contains annotations only. Keep the source gloss and examples alongside them. The builder rejects missing reviewed concepts or repeated output labels.

## Reading the annotations

Each row proposes a reading of one synset. A formula may specify a value, a transformation, a predicate, a family of objects, or the role of one argument within a supplied expression. Apply the domain restrictions in its note. A formula for an operation also describes the input and mathematical result of performing it. A verb sense uses this operational reading.

* **Primitive** uses a supplied mathematical domain, operation or relation directly.
* **Derived** gives a candidate mathematical characterization under the stated typing and conventions. It does not certify a gloss or establish a unique analysis of English.
* **Model** identifies a referent within an externally interpreted model. In chemistry the target is atomic species identity.
* **Partial** flags missing information, disputed aliases, narrower readings or an illustrative special case.

The scope includes number words, ordinal positions, fractional shares, arithmetic, logic, functions, sets, matrices, analysis, statistics, Euclidean figures, and element identification. It excludes unit conversions, material constitutions and physical simulation. No new empirical properties are inferred. Some synsets conflate conventional terms, including open and unbounded intervals. Numeric readings use the value specified for each concept. Ambiguous large ordinals and shares default to the short scale. Tokens such as a Roman numeral may have a number sense even where the inventory spelling differs from standard notation.

The compact curated files are inputs to the builder. Each row of numbers.tsv lists a concept, role and value. The four roles are value, count, rank and share. Sections in math.txt give the family. Its three fields separated by spaced tildes contain the classification and concept IDs, the formula and the note. D, P, M and X mean derived, primitive, model and partial. Module letters i, l, p, s, r, a, o, c and g stand for identity, logic, predicates, sets, relations, arithmetic, order, analysis and geometry. Modules include mathematical types and operations used by the interpretation. They are dependency descriptions, without a claim of logical minimality.

## Notation

Free letters denote given inputs, parameters or the candidate to be tested as indicated in the note. Subscripts select entries, superscripts and ^ denote powers, and dots or juxtaposition multiply unless the operands indicate a vector dot product or a group operation. A comma joining conditions requires all of them. Parentheses can delimit an ordered tuple, function argument or grouped expression. An ellipsis continues the indicated pattern.

* The signs = and ≠ mean identity and its negation. The connectives ¬, ∧, ∨, ⇒ and ⇔ mean negation, conjunction, inclusive disjunction, implication and equivalence. Quantifiers ∀, ∃ and ∃! mean every, some and exactly one. Truth values are ⊤ and ⊥. Ω is a nonempty set of admissible valuations in classical logic, Γ a premise set, and P, p, q predicates or propositions subject to valuation. In statements about syntax, a negated formula is itself an object.
* Braces form sets. The bar ∣ in comprehension means satisfying. Between integers d ∣ n means n equals dk for an integer k. Membership uses ∈ and ∉. Inclusion uses ⊆, failure of inclusion ⊈ and strict inclusion ⊊. The empty set is ∅. Union and intersection use ∪, ⋃ and ∩. The power set 𝒫(D) contains every subset of D. Cartesian products use ×. A power B^A with set exponent is the set of functions from A to B. A natural exponent on a set gives tuples of that length. The map arrow ↦ specifies an output for an input. An inverse superscript ⁻¹ denotes an inverse or reciprocal. Single bars give set size, list length or numerical absolute value according to type.
* ℕ₀ starts at zero, ℕ₊ at one, ℤ denotes integers, ℚ rationals and ℝ reals. The symbol i in a complex number has square −1. In pair coordinates multiplication gives (a,b)(c,d) = (ac − bd,ad + bc). ℚ[X] denotes finite polynomials over the rationals. Order uses <, ≤, > and ≥. The symbol ≺ orders occurrences. Intervals include a square-bracketed endpoint and exclude a parenthesized endpoint. The floor ⌊x⌋ rounds down. The operation mod gives a nonnegative remainder for positive modulus. min and max require attained extrema. The functions √, exp and log denote a nonnegative square root, natural exponential and logarithm with indicated base. The circle constant is π. The symbols ∑, ∏ and ! indicate sums, products and factorials. Indices range over the stated entries. If only a lower subscript is available, the trailing superscript or ^ gives the upper bound.
* lim and → denote a limit and approach, with ∞ denoting an unbounded endpoint. A prime on a function denotes differentiation. The integral sign ∫ uses ordinary real integration or integration against a probability law μ. E and Pr denote expectation and probability under the specified distribution. The symbol ∼ means distributed according to. A gradient ∇f collects first partial derivatives. A curve γ is parametrized by real numbers.
* Euclidean formulas allow a choice of orthonormal coordinates and origin. The norm ‖u‖ is Euclidean length. Dot products sum coordinatewise products. [p,q] for points denotes the closed segment between them. The boundary of S is ∂S. A plane may be written Π. Angles are in radians and sin and cos are the unit-circle vertical and horizontal coordinates. In polygon formulas n is the number of sides, V the cyclic vertex list, vᵢ the ith vertex, eᵢ the edge vector to the next vertex, sᵢ its length and αᵢ the interior angle. Use simple polygons with genuine corners. Edge parallelism ∥ means proportional vectors and ∦ its failure. In solid formulas F is the face set and V the vertex set. The number deg(v) counts edges at v. The symbol ≅ means Euclidean congruence. R(p,s) is a regular p-gon of side length s, with equal sides and equal interior angles.

## Elements and sources

A is a domain of atoms in the particle model. P(a) is the finite set of protons in atom a’s nucleus. Atomic number Z equals |P(a)|. The class Eₖ contains exactly atoms for which Z = k. This model uses the species reading of chemical element. It groups isotopes even when their neutron counts differ. It does not establish phase, abundance, uses, stability, discovery, a sample’s purity or the accuracy of all historical descriptions. No extra anchor is needed for the number k itself.

The first three columns of elements.tsv give all 118 modern atomic numbers, symbols and names checked against the IUPAC commission table. The last columns record the inventory match. Each row for Z from 1 through 111 matches a current name, symbol and numbered alias together. The inventory has temporary names and symbols for 112 through 116. It has no corresponding element concept for 117 or 118. The join retains older aliases within each matched synset. It makes no claim that an old alias remains an approved name. The numeric Z field belongs only to the 376 labels identifying a single element. Group and series senses have separate rules.

* [IUPAC CIAAW, Standard Atomic Weights](https://ciaaw.org/atomic-weights.htm) supplies the first three factual columns. Atomic weights are unused.
* [IUPAC Gold Book, atomic number](https://goldbook.iupac.org/terms/view/A00499) and [chemical element](https://goldbook.iupac.org/terms/view/C01022) distinguish nuclear charge count and species identity from a substance reading.
* [IUPAC Red Book, 2005, Table II](https://publications.iupac.org/books/rbook/Red_Book_2005.pdf#page=262) lists temporary designations. Its periodic table also shows group positions. [IUPAC periodic table](https://iupac.org/what-we-do/periodic-table-of-elements/) discusses group numbering and the series conventions.

## Checks and limits

The tests verify every annotation join against the inventory, check source triples against a frozen digest, compare names and symbols to numbered aliases, and distinguish temporary and unmatched entries. They check selected formula strings and independent semantic examples, including a missing function value, joint falsehood versus contradiction, two undetected parity flips, negative logarithm rounding, two roots of nine, an excluded apex, a sphere’s center and isotope invariance. These witnesses check intended mathematics. They do not execute arbitrary Unicode formulas or prove lexical equivalence.
