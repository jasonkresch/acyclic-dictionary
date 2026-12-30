# What did the Grammar tag hide?

30 December 2026 · Exploratory reader audit · A project proposed by Jason K. Resch

[Download the single-file dictionary](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Structure.html) · [All forms](grammar-forms.tsv) · [Frequency coverage](coverage.tsv) · [31 cases](grammar-only.tsv) · [Particle entries](field-notes.tsv) · [Reproduction](../../kernel/grammar/)

**Try `144_s1` and `alone_s6`.** Both looked like terminal entries in the previous tree. One gloss says “twelve dozen” and the other says “without anybody else or anything else.” The annotation system assigned every token of each gloss to Grammar. The first admits an arithmetic reading. The second requires us to decide who or what would count as accompanying the subject.

## What we counted

The reader contains 206,941 sense labels and 1,126,372 ordered lexical links in the full model. Many labels share a gloss. A single indexed gloss can also use the same word more than once. We use three separate units to keep these effects visible.

| Unit | Count | Interpretation |
| --- | ---: | --- |
| Tagged spans | 482,688 | Each occurrence counted once per referenced stored gloss record |
| Gloss records with a tag | 110,865 | Each indexed gloss counted once regardless of synonyms or repeated words |
| Observed forms | 2,517 | Spellings as recorded, preserving case |
| Directory rows | 2,507 | Spellings grouped by lowercase text |
| Sense labels with a tagged gloss | 195,116 | Includes reference glosses |
| Tagged occurrences across sense labels | 848,661 | The original sense-weighted count, including repeated uses |
| Direct Grammar users in English | 191,798 | The tagged English gloss supplies the active reading |
| Direct Grammar users in Model | 191,199 | Active glosses after formula substitutions and restorations |
| Any path to Grammar in English | 203,013 | Distinct labels, including direct users |
| Any path to Grammar in Model | 202,410 | Distinct labels, including direct users |

A **Grammar** node means the active English text has at least one such span. Selecting a form reveals its tagged contexts, including uses in reference glosses. A spelling match alone cannot justify assigning every sense of that word to Grammar. In the model view, the English gloss of an electron remains available, while the selected model uses a mathematical expression. This distinction also keeps the reference gloss of `sensation_s1` from adding physical or grammatical prerequisites to that starting sense.

## How far does a short vocabulary go?

We ranked forms by count across gloss records, breaking ties by lowercase spelling. For each prefix we measured both individual occurrences and complete coverage of the tagged portion of a gloss. The denominator for the last column is the 110,865 gloss records with at least one tag.

| Most frequent forms | Share of tagged occurrences | Glosses with all their tagged forms covered |
| ---: | ---: | ---: |
| 10 | 73.759% | 45,709 |
| 32 | 90.725% | 81,222 |
| 64 | 95.196% | 95,032 |
| 100 | 96.779% | 100,731 |

The 32-form threshold follows the programming-language analogy suggested in the discussion. At that threshold, the set covers 73.3% of the tagged gloss records in full and all grammar forms of 138,067 active model labels. The test measures spelling coverage. It cannot tell us how many distinct operations those forms express, how much structure is carried by syntax, or whether an independent learner could reconstruct the meaning.

The most frequent forms are *a, of, the, or, in, and, to, that, an, with, by, for, as, from, who, on, is, any, one, which, at, something, into, especially, it, its, be, two, some, between, can,* and *are*.

### A first audit of meaning

- **37 forms** have a specific notation proposal, including schematic relations that still require interpretation. A separate rule handles 1,215 strings of decimal digits. A number can denote a year, an identifier or a quantity. Literal parsing cannot decide among these readings.
- **31 previously unlinked senses** use only grammar spans. They share 15 distinct gloss texts. Eight labels share three arithmetic readings. The other examples expose the work of context, reference, order and relations. See [the proposed interpretations and their assumptions](grammar-only.tsv).
- **54 previously identified cases** reached mathematics alone through the recorded lexical graph. All 13 English cases also require Grammar when we include this category. The stricter count is 41 formula entries. Their mathematical completeness remains open. These annotations leave the archived count of 2,973 supplied lexical starting points unchanged.

A useful next test would assign a proposed operation to a particular occurrence and then try to construct a counterexample. For instance, “without” can negate a relation between two entities. The relation in “tea without sugar” differs from the one in “without delay.” The logic may be reusable while the relations still need grounding. Separately charging the reusable operator and the relation would tell us how much compression we achieved.

For the linguistic background, see [Essentials of Linguistics on inflection](https://ecampusontario.pressbooks.pub/essentialsoflinguistics2/chapter/5-6/), [WALS on word order](https://wals.info/chapter/s6) and [Quantifiers and Quantification](https://plato.stanford.edu/entries/quantification/).

## Can a particle be defined through its symmetries?

Choose **Ψ Particles**. The 24 annotated sense labels represent 15 concepts including aliases, six quark flavors, charged leptons, gauge bosons and two theories. The reader keeps historical WordNet wording separate from supplementary equations and flags outdated descriptions.

The Poincaré classification applies here to ideal massive positive-energy one-particle states. Their mass and spin label irreducible unitary representations of the covering group of the connected Poincaré group. The electron and positron share these labels and have opposite electric charges. The state representation and the spinor representation of the field components play different roles.

For charged spinor fields we display the Dirac equation with electromagnetic and, where appropriate, color couplings. In our convention the electromagnetic connection carries a plus sign and the color connection a minus sign. The curvature of the latter therefore contains the positive non-Abelian self-interaction term with the usual Hermitian generators. Quark labels refer to fields carrying color. Confinement rules out treating them as isolated free-particle states. We retain empirical masses and couplings as inputs. The examples omit weak interactions and gravity. A field equation also needs a physical interpretation and a state to predict particular observations.

### What could two observers agree on?

In **Two observers**, A measures energy 1.25 and momentum 0.75 for a free particle in units where its rest mass and the speed of light are 1. B moves with the particle and measures 1 and 0. Both obtain the same invariant, $E^2-p^2=1$. Move B in the opposite direction at 0.60 c and the readings become 2.125 and 1.875. The invariant survives again.

This illustrates two meanings of agreement. Observers may report the same number, or they may correctly predict how each other’s numbers change. An invariant supplies one test of that shared structure. Shared error remains possible. The example leaves open the ontological status of the structure and the nature of the experiences through which it was learned.

### Physics sources

- [Peter Woit, Quantum Theory, Groups and Representations, chapter 42](https://www.math.columbia.edu/~woit/QM/qmbook.pdf#page=461) and [EPFL lectures on massive representations](https://www.epfl.ch/labs/lptp/wp-content/uploads/2025/04/NewQFTLectureNotes_03_2025.pdf#page=116)
- [David Tong, The Dirac Equation](https://www.damtp.cam.ac.uk/user/tong/qft/qfthtml/S4.html) and [Quantum Electrodynamics](https://www.damtp.cam.ac.uk/user/tong/qft/qfthtml/S6.html)
- [Particle Data Group, Quantum Chromodynamics](https://pdg.lbl.gov/2024/reviews/rpp2024-rev-qcd.pdf) and [Quark Masses](https://pdg.lbl.gov/2025/reviews/rpp2025-rev-quark-masses.pdf)
- [CERN, Antimatter](https://home.cern/science/physics/antimatter/) and [The Standard Model](https://home.cern/science/physics/standard-model/)

## Verification and scope

The packaged tests recount the tagged spans, recompute reverse reach, check each category edge in both views, reproduce the four tables and test the invariant for all 191 velocity settings. Browser checks exercised particle selection, two boosts, the grammar directory, the all-grammar cases, the quantifier controls, the two reading layers and navigation back from `lack_s2`. The four original embedded data blocks match the Paths edition byte for byte. This is a post hoc audit and illustration. It makes no change to the preregistration or to any scored lexical edge.
