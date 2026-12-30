# What reaches mathematics?

30 December 2026 · Exploratory inspection of Study III · A project proposed by Jason K. Resch

[Download the standalone reader](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Paths.html) · [Review the 54 cases](math-paths.tsv) · [Replay the audit](../../kernel/paths/)

**“Lacking sensation” gives us a useful test.** Open `asleep_s2` and choose **3 levels**. One branch of the definition ends immediately at `sensation_s1`. The other takes us through `lack_s2`, “be without,” to `be_s2` and the kernel’s predication operator. The reader tagged “without” as grammar. Predication by itself cannot supply the missing idea of absence.

That example shows why the direction of a link matters and why a complete path through the graph can still miss part of a meaning.

## Counts in the full model

All counts below are distinct sense labels in the **206,941**-sense Study III inventory. Some labels share a gloss. The rows overlap.

| Question | Senses |
| --- | ---: |
| How many have active notation of their own? | 1,081 |
| How many reach some notation by any path, including their own formula? | 201,883 |
| How many reach only notation and model assumptions, with no ordinary start or unlinked endpoint? | 1,482 |
| How many also avoid all recorded nonmathematical assumptions? | 54 |
| How many of those 54 have a formula of their own? | 41 |
| How many of those 54 have English readings? | 13 |
| How many directly use `sensation_s1`? | 115 |
| How many have any nonempty path to `sensation_s1`? | 179,861 |
| How many reach both mathematics and `sensation_s1`? | 179,861 |

The overlap has a simple explanation. Every one of the 115 immediate users of `sensation_s1` also has a path to notation through a different input. The remaining downstream entries inherit both paths. Sensation itself has no active inputs in either view. The neural detection proposal remains excluded. No causal or philosophical conclusion follows from that shared reach.

The all-path count uses the assumption declarations in the archived data. It does not prove that every formula can be mechanically parsed using only the nine displayed modules. The Atlas prefix supplies explicit module tags for 481 entries. Study III specifies a general math package for another 600. Even the 41 formulas may narrow a meaning, introduce an idealization or take a mathematical object as primitive.

The 13 English entries deserve particular scrutiny. In `pay_s8` the grammar annotation absorbs “worth it.” In `head_s35` it absorbs “in charge of.” The table lists these spans alongside each gloss and its active sense links. Some dependencies may be missing even where no token was marked unresolved.

### Why the number of starts stays the same

Among the 3,004 entries without earlier lexical inputs are 2,920 retained English starts, 32 formulas declaring mathematics alone, 21 formulas with outside inputs and 31 other unlinked senses. The first three groups make up the published 2,973 charged starts. The 32 include the earlier 29 mathematical candidates plus `area_s6`, `toroidal_s1` and `wave_s7`. These three were already present in Study III. No starting sense was eliminated in this audit.

## Three things to try

1. Open **∑ Kernel**. Select **Logic** to see the symbol key and the 466 explicitly tagged entries. Use **Dependents** for direct uses and **All downstream** for the full reach. Switch back to the kernel for the four lists comparing any path with all paths.
2. Open **NAND** and follow XOR, the half adder and the full adder. Flip the carry input. The gates evaluate a finite Boolean construction. To specify a general computer one must also describe the wiring, the step rule, data representation and an extensible store. See [MIT Computation Structures](https://live.ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c10/c10s1/) and [The Modern History of Computing](https://plato.stanford.edu/entries/computing-history/).
3. Open **Evidence** and follow sensation, alignment and a repeatable unit toward a length ratio. One observer measures 6 and 4 units, another 12 and 8. What they can share is the ratio 3/2. Their units differ. They must still agree about which spans they compared. The warmth example separates an experienced ordering from a calibrated scale.

## Hypothesis for a later test

Can primitive meanings be accounted for by formal structure and first-person experience? Leave room for cases that need both, a further ingredient or a repaired annotation. A blinded reviewer could first record the minimum assumptions needed for each example in free text. Separate reviewers could then classify those answers. Cases involving recognition across time, pointing to a particular object, goals and shared conventions would help distinguish competing accounts.

A minimal language experiment should keep two scores. Count the primitives, then measure the size of everything needed to use them, including decoding rules, examples and external anchors. Test whether an independent learner can choose the intended referent and generalize to new cases. Two symbols can index a vast vocabulary once a decoder is shared. The cost of sharing that decoder is part of the question.

This is a post hoc question for a future study. The examples are isolated from the evaluated graph, and the original registration remains unchanged.

## Verification

The packaged reader was checked in Chromium by opening pressure, following the kernel link, filtering direct users, inspecting all downstream entries, selecting Logic, toggling the full adder, changing the observers’ counts and tracing both paths for `asleep_s2`. The Node tests additionally compare the complete reverse index with all 1,126,372 ordered sense links and check the 54-row export. [Digests](SHA256SUMS) cover the reader and the audit table.
