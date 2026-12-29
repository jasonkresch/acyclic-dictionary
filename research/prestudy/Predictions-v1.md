# The acyclic dictionary
## Predictions before the first experiment

29 December 2026 · Version 1 · Research question proposed by Jason K. Resch · Forecasts and testing criteria drafted by ChatGPT

**What would we learn about meaning if every definition had to build on earlier meanings?** And would a reader unfamiliar with our language learn most readily from the words we put first?

This is a dated prediction register. The numerical bets below are my forecasts as the assistant. They do not imply that Jason endorses those numbers. No project corpus has been downloaded, ranked or analyzed at the time of writing. The accompanying tag is a version marker. Independent public registration has not been performed.

### What we already knew

The question arose from the circularity of explaining awareness by consciousness and consciousness by awareness. Jason suggested constructing a dictionary without cycles, speculated that chains might lead to physics and mathematics, and asked how much an alien could recover from text alone. He also suggested that fewer than 373 starting meanings may suffice and raised NAND as a possible ultimate computational primitive. We discussed a one-combinator basis as a second route.

We have seen published numbers, proposed semantic primes and examples from dictionaries. In particular, Vincent-Lamarre et al. (2016), table 1, report 373 starting meanings for a particular Cambridge graph with 25,132 first meanings. Their approximations include dropping function words. We also saw an exploratory cross-language analysis and inspected individual entries concerning awareness, consciousness, time units and lunar periods. The astronomical example was selected with knowledge of the answer. Exclude those examples from confirmatory alien tests. The 373 figure is context, never a matched control for a different dictionary.

**Construction rule.** Preserve ordinary meanings. Give editors and optimizers no domain targets, expected endpoints, semantic prime lists or reward for first-principles explanations. Keep domain labels from scoring and selection until dictionaries and runs are frozen. Retain rejected versions. Prior involvement makes the project authors unsuitable as blind raters.

### Predictions inherited from the conversation

Jason's conjecture is that physics and mathematics could emerge spontaneously. My competing forecast is that ordinary relational senses will dominate, with some mathematics and very little specialized physics. A useful mathematical vocabulary might be more prominent in successful interpretation than in the foundations.

Here is the full earlier shortlist, preserved so we cannot cherry-pick examples later. It belongs only in the evaluation record.

| Family | Earlier candidates |
| --- | --- |
| Logic | not, same, different, if, or |
| Mathematics | one, many, more, less, part |
| Space | near, far, inside, outside |
| Time | before, after, now, change |
| Physics | move, cause, object, interact |
| Mind | know, feel, experience, want |
| Ontology | exist, thing, property, relation |

Earlier we also suspected a steep rise in explanation length under severe vocabulary reduction, that cycles might sometimes help interpretation, and that an ordered dictionary might accelerate learning. These are open empirical questions. Neither a particular endpoint nor the existence of a sharp threshold is a project requirement.

### Three primary bets

The thresholds below are deliberately risky, fixed before data collection and chosen for practical interest. Scores are descriptive tests on a fixed corpus. Do not interpret them as statistical significance. Report the actual values and uncertainty as well as pass, miss or unresolved.

**P1 · Could two dictionaries share a foundation without sharing its words?** I predict that independently produced, comparably small bases will differ much more in their members than in the kinds of meanings they contain.

* Freeze one reviewed pool of equivalent definitions. Generate 30 solutions on the same 20,000-headword target using tie-breaking seeds 0 through 29. Keep all solutions within 5% of the smallest complete base found. Keep repeated solutions. Fewer than ten eligible runs leaves P1 unresolved.
* Use the median pairwise Jaccard similarity of the stable sense IDs in the bases. Separately calculate the median pairwise total variation distance between their distributions over the domain bins below. Include each sense once, exclude the fixed grammar inventory and publish its cost separately.
* **Prediction** — Jaccard below 0.70 and total variation below 0.10. Either threshold missed counts as a miss. Compare with size-matched random samples to show how much agreement coarse bins create by themselves.

**P2 · Does writing better definitions really buy fewer starting meanings?** My bet is that a substantial fraction of the apparent need for primitives reflects how the source was edited.

* Compare the original fixed graph against the eligible alternative-definition graph on exactly the same target senses, auxiliary senses and grammar policy. Only reviewed equivalents can substitute for an original. All content dependencies must resolve. Compare with a control allowed to choose among existing dictionary glosses alone.
* **Prediction** — a validated rewritten base at most 75% as large as the minimum original base. A sufficient certificate is an upper bound for the rewrite at most 0.75 times a lower bound for the original. A miss requires the lower bound for the rewrite to exceed 0.75 times the upper bound for the original. Otherwise leave the claim unresolved and report the bounds.
* Report whether we get below 373 as a separate milestone, including all assumptions and coverage. A smaller graph, a discarded sense or a newly free grammar rule cannot establish P2.

**P3 · The alien may learn our “last” words first.** I predict that some of the most readily identified meanings will be far from the foundation. Rich patterns of relationships may leave few possible interpretations even for a highly derived term.

* Use an independent lexicon with independently written definitions as the reader's reference. Exclude WordNet derivatives as the second source when WordNet is the first. Reserve adjudicated one-to-one correspondences solely for scoring. The reader receives two unlabeled graphs with no paired examples, spelling, numbers, gloss text, part-of-speech tags or shared identifiers. This tests transfer with prior concepts, not learning from a blank slate.
* For each non-base target use longest dependency depth in the frozen acyclic solution. Use the first complete minimum-size candidate by run number. Compare top-1 correspondence accuracy in the deepest and shallowest quartiles, within matched frequency, part-of-speech and total-degree strata. Use 20 fresh permutations per reader. Require 200 matched pairs and a reader above shuffled chance.
* **Prediction** — the deep group leads by at least 5 percentage points. A smaller or reversed difference misses. Report unmatched results too. Depth is measured by the evaluator and withheld as a feature.

### Further forecasts

These are secondary bets. Record every outcome, including failures. Lock detailed task materials and model choices in a dated supplement before the corresponding run.

| ID | Prediction | What would count |
| --- | --- | --- |
| S1 | Relations will be more central than specialized scientific terms. | Of the 50 most widely required base senses, at least 25 are everyday relations, space, time or quantity, and at most 5 are technical mathematics or physics. Also report the exact earlier shortlist and the unfiltered top 50. |
| S2 | The strongest evidence for Jason's conjecture may be distributed. | The union of mathematics and physics has at least 1.5 times its background share in the base, even if it is a minority. Report both narrow and broad readings below, with the narrow reading determining the call. |
| S3 | Ambiguity manufactures circularity. | On the same fully resolved original edges, merging senses by lemma puts at least 10 percentage points more original sense IDs on cycles. Count self-loops and assign each original ID its merged status. |
| S4 | A short loop helps an outsider but impedes a beginner who knows the base. | With zero cross-language pairs, the original cyclic graph beats the rewritten graph by at least 3 points on top-1 alignment. With the same 100 revealed pairs, the rewritten graph leads by at least 3 points. Both signs must hold. Repeat with equalized edge counts and an edit control to separate cycles from lost evidence. |
| S5 | Removing a primitive can cost more explanation than the primitive itself. | Across the feasible budgets 1,000, 500, 373, 250, 100, 65, 50, 25, 10, 5, 1, the largest per-primitive increase in reviewed definition tokens is below 100 and at least triple the median increase above 250. Require two comparable intervals in each range. No extrapolation from infeasible budgets. |
| S6 | A word's importance to a teacher differs from its importance to a learner. | Under a fixed reader, ten disclosed meanings selected for high structural distinctiveness outperform the ten widest-reaching base senses by at least 5 points on unseen correspondence accuracy. Use an identical evaluation set excluding both sets. |
| S7 | Ordering buys early progress more reliably than lasting improvement. | At 10% of a fixed training budget, prerequisite order leads shuffled order by at least 5 points on held-out use in new contexts. At 100%, the absolute gap falls below 2 points. Use identical texts, optimizer, model and total exposure. |
| S8 | A small formal vocabulary can hide a large interpreter. | On held-out compositional tasks, a one-combinator representation with all definitions, runtime rules and interfaces charged will use more total bits than a shared library of reusable expressions on the same interpreter. Report both costs including the library. Require identical outputs, finite resource caps and separate timeout counts. |
| S9 | Some distinctions survive as pairs long before their orientation can be inferred. | In at least 100 independently selected opposing pairs, zero-anchor recovery of the correct unordered pair exceeds exact recovery of both orientations by at least 15 points. Test again after adding independent asymmetric contexts. |
| S10 | The most useful word to teach next depends on what the learner knows. | Over 100 disclosures, recomputing the next choice from the remaining candidate correspondences beats the best fixed structural ranking by at least 10% in area under the learning curve. Compare like-for-like remaining evaluation items. |

### How to score without moving the goalposts

1. Use the same source version and sense inventory across paired comparisons. The primary unit is one meaning. Track target lemmas, target senses, auxiliary senses, assumed grammar and missing links separately. A base is the set of meanings supplied without a definition in the selected reading order. Reach is the number of distinct target senses whose chosen definitions transitively require a base meaning. Do not count paths as people or occurrences.
2. Two independent raters, blind to graph position, classify senses into technical mathematics, technical physics, everyday logic or relation, quantity, space, time, mind, material object or process, social, other. Assign exactly one bin by the sense used. Resolve disputes with a third rater and publish agreement. Technical terms require the specialist sense. For S1 use the four everyday bins from logic through time. For S2 the narrow reading pools the two technical bins. The broad reading adds quantity, space and time to both numerator and background. Use all eligible lexical senses as background, report frequency-matched controls, and leave zero-denominator ratios unresolved. Break ties by stable ID.
3. Give every experiment a frozen specification before touching its test set. Log versions, input digests, seeds, failures, stopping rules, compute limits and changes. Use independently sampled items or semantic families as units for uncertainty. Repeated permutations of the same meanings do not create independent observations.
4. Keep exact symmetries visible. If exchanging two labels preserves all observations available to a reader, score correspondence up to symmetry as well as exact identity. Record any advantage from shared world knowledge or notation separately. A graph-only test cannot establish phenomenal understanding.
5. No additions to this file after freezing. Record corrections and new bets in separate dated amendments. If a change depends on observed results, mark it exploratory. A missed prediction is a result. An unavailable corpus, weak bound, failed validity check or insufficient sample is unresolved.

### Prior reading

- Vincent-Lamarre et al., [The Latent Structure of Dictionaries](https://doi.org/10.1111/tops.12211), 2016, especially Table 1 and notes 1–4.
- Levary et al., [Loops and Self-Reference in the Construction of Dictionaries](https://doi.org/10.1103/PhysRevX.2.031018), 2012.
- Harnad, [The Symbol Grounding Problem](https://www.southampton.ac.uk/~harnad/Papers/Harnad/harnad90.sgproblem.html), 1990.
- Craig, [A dictionary as a dynamical system](https://www.meteo.physik.uni-muenchen.de/~George.Craig/Research-notes/dictionary_dynamical_system.html), exploratory online note, 2026.
- [Natural Semantic Metalanguage and 65 proposed primes](https://researchportalplus.anu.edu.au/en/publications/anna-wierzbicka-words-and-the-world/). Do not supply these to editors.
- Roads and Love, [Learning as the unsupervised alignment of conceptual systems](https://doi.org/10.1038/s42256-019-0132-2), 2020.
- Edman et al., [Are BabyLMs Second Language Learners?](https://aclanthology.org/2024.conll-babylm.14/), 2024.
- [A one-combinator basis and the cost of application](https://www.cs.auckland.ac.nz/~cristian/crispapers/zeta.pdf), discussion of Iota.

**Interpretive limit.** A short program that generates a world does not by itself identify the thing an English word picks out. Record the cost of the question, pointer, observer, representation and evaluator whenever a formal reduction uses them.
