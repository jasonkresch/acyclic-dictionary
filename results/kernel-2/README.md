# Can we teach water before density?

**Yes, given a model of matter.** When the dictionary identifies hydrogen and oxygen by proton count and water by molecular structure, its English description of a nucleus introduces a loop. Calling the nucleus dense brings in specific gravity, which uses water as a reference. Defining the nucleus by its constituents and binding, and then following those constituents down to physical fields, lets us give every one of the **206,941** labels a place in an acyclic order.

[Download the offline Atlas](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Atlas.html) · [First 481 steps](first-steps.tsv) · [All 3,403 starting senses](starting-senses.tsv) · [Reproduce the study](../../kernel/atlas/)

In the Atlas, choose **Reading order**. It opens at water. Select an earlier input to walk backwards, or use **Save full order** for a table of all ranks and prerequisites. The English definition remains visible. Use **Explore** for the English links and **Kernel I** for the earlier study.

## Where the loop came from

A proposed dependency points from a subject to something the reader needs first. The following is a witness from the proposed chemical reading combined with English links. The original dictionary was already acyclic.

> water_s1 → hydrogen_s1 → nucleus_s2 → dense_s3 → specific_gravity_s1 → water_s1

We tested several ways of connecting the same vocabulary. See the [paths](bridges.json), [graph checks](verification.json) and [all 16 field combinations](field-subsets.json).

| Change to the English links | Can every entry be ordered? | Supplied labels, including new physical inputs |
| --- | --- | ---: |
| Original English, or English with the link repair below | Yes | 3,403 |
| Link 31 element starts to the English entry for atomic number | No | — |
| Link those starts to atom, nucleus and proton directly | Yes | 3,372 |
| Use this rule for all 376 element labels and add 68 molecular identities | No | — |
| Supply nucleus as a physical input while retaining English atom and proton | Yes | 3,367 |
| Trace atom, nucleus and nucleons down to four supplied fields | Yes | 3,370 |

The shortcut through *atomic number* introduces historical dependencies through Mendeleyev. The dictionary eventually gets back to carbon, hydrogen, iron and oxygen. Counting protons directly avoids all four paths. In the combined molecular test, supplying the nucleus alone is sufficient and minimal **among the eight subsets of atom, nucleus and proton**. It saves three more labels than the detailed route. We chose the longer account for the reader because it exposes what a nucleus is made of. The physical order is a design choice made after inspecting the loops.

### From fields to water

| Step | What the reader meets | What the model supplies |
| ---: | --- | --- |
| 1–29 | Mathematical candidates | Kernel operations and their domains |
| 30–33 | Up quark, down quark, electron, gluon | Field identities and interactions |
| 34–35 | Proton and neutron | Ground-state baryon model with valence content uud and udd |
| 36 | Nucleus | Proton and neutron counts, including a single proton, with a binding condition |
| 37 | Atom | One nucleus and its bound electrons in the neutral reading |
| 40 and 62 | Hydrogen and oxygen | Atomic numbers 1 and 8 |
| 479 | Water | A neutral H–O–H molecular graph |

The [field and composite formulas](physical-route.json) give the lexical inputs. See [particle conventions](../../kernel/atlas/particles/) for the interpretation of their symbols. Ranks include synonyms. Atomic numbers sort element labels, then labels sort within a species. The molecular block is alphabetical. Water could appear earlier in a different valid order. Rank 479 is not a minimum.

This route lets 31 starting element labels and six starting molecular labels acquire prerequisites. The six are benzene, carbamic acid, naphthalene, salicylic acid, sulfur dioxide and water. That leaves **3,366** original starting labels. Counting four new field references gives **3,370**, a net reduction of **33**. A further 31 English entries lack lexical links without having been selected as starts. Counting all zero-dependency entries gives **3,401**, down from 3,434. The 29 mathematical candidates still occupy starting positions in this comparison.

In this particular wiring, retaining the English definitions for even one of the four fields leaves a cycle. This is a statement about the graph. Binding, the physical laws, the choice of a theory and its empirical parameters are additional inputs. We did not derive the spectrum of bound states from the equations, calculate the properties of bulk water or show a decrease in total information cost.

## How much can the notation express?

We counted each starting label once using the strongest available assessment. These are candidate readings. An element identifier answers which species a name denotes. A model may capture only a specified interpretation. Neither warrants credit for every statement in the English text.

| Additional credit admitted | Added starts | Cumulative | Outside that total |
| --- | ---: | ---: | ---: |
| Derived mathematical expressions | 27 | 27 | 3,376 |
| Direct mappings to kernel operations | 2 | 29 | 3,374 |
| Readings conditional on a model or convention | 104 | 133 | 3,270 |
| Atomic number keys | 31 | 164 | 3,239 |

The graph experiment and this table answer different questions. **Do not subtract 164 from the graph result.** Another 79 starts have only partial proposals and six are held for review in this comparison. The present ledger combines the new work with the 21 mathematical candidates retained from [Study I](../kernel-1/). All earlier conditional proposals remain in that reader. Across both studies, including partial and disputed proposals, 361 starts have received some notation, 153 of them for the first time here.

The eight additional mathematical candidates are `angle_s1`, `differentiation_s2`, `frustum_s1`, `magnitude_s2`, `mantissa_s1`, `moment_s6`, `order_of_magnitude_s2` and `parallel_s7`. Changing what the kernel supplies matters. Disabling arithmetic reduces the mathematical count from 29 to 6. Disabling Euclidean geometry reduces it to 24. Among all 164 readings including keys, removing the frame assumption alone leaves 105. A disabled expression might have an alternative formulation.

[Selected comparisons](comparisons.tsv) · [512 mathematical subsets](mathematics.tsv) · [4,096 interpretation subsets](interpretations.tsv). Each sweep holds the other family fully enabled. The reader lets you change both. The reading order stays fixed at the full model.

### Scope of the five construction assignments

| Domain | WordNet labels | Distinct concepts | Starting labels |
| --- | ---: | ---: | ---: |
| Mathematical structures | 1,543 | 758 | 51 |
| Spatial language | 1,265 | 599 | 81 |
| Quantities and laws | 936 | 486 | 51 |
| Elements | 376 | 116 | 31 |
| Molecules and materials | 150 | 76 | 26 |
| Particles and interactions | 107 | 73 | 10 |

The mathematical assignment also supplied the element table. Rows can overlap. The new proposals cover 4,362 distinct WordNet labels across 2,099 concepts, including 248 starts. After including the 21 earlier candidates once, the totals are 4,363 labels, 2,100 concepts and 249 starts. The first three assignments plus the earlier candidates reached 149 starts through the element-key tier. Molecules and particles contributed 15 further model readings. The [summary](summary.json) separates the stages. The [proposal table](proposals.tsv) preserves alternatives, assumptions, proposed assessments and editorial decisions.

## What extra information buys us

* **Geometry.** The model distinguishes a region from its boundary, a path from a position, and a vertical axis from an observer's viewpoint. Try rotating the frame. The 34 [supplemental preposition readings](../../kernel/atlas/spatial/supplement.jsonl), including four for *around*, are outside all WordNet denominators.
* **Units.** The [SI metre](https://www.bipm.org/en/si-base-units/metre) uses exact assigned values of the speed of light and the caesium frequency. The relation ℓₚ = √(ℏG/c³) gives about 6.18714 × 10³⁴ Planck lengths per metre. The measured value of G contributes uncertainty. See [NIST CODATA](https://physics.nist.gov/cuu/Constants/Table/allascii.txt) and the [quantity notes](../../kernel/atlas/quantity/).
* **Elements.** The table contains [118 elements](https://ciaaw.org/atomic-weights.htm). WordNet 3.0 supplies 116 corresponding concepts, some under historical names. We retain the two missing table entries outside the WordNet counts. The 31 starting labels correspond to 29 concepts. See [element keys for the starting labels](element-projection.tsv) and [full mapping](../../kernel/atlas/structure/elements.tsv).
* **Molecules.** Among 76 selected chemical concepts there were 57 distinct atomic count vectors. Eleven vectors were shared by 30 concepts. Some collisions reflect state or use. [Propanal](https://pubchem.ncbi.nlm.nih.gov/compound/propanal) and [propanone](https://pubchem.ncbi.nlm.nih.gov/compound/acetone) both have C₃H₆O. Their carbonyl carbons have one and two carbon neighbors respectively. We deliberately included this example. There are 107 labels with explicit graphs, including partial readings. See [compositions](compositions.tsv), [bond graphs](bond-graphs.json) and [the 68 modeled labels](molecule-projection.tsv). Connectivity can still leave charge, stereochemistry, phase and mixture unspecified.
* **Particles.** A photon and a gluon both have spin one, zero electric charge and zero mass in the Standard Model. Their gauge interactions and color representations distinguish them. See the [particle table](particles.tsv), [model notes](../../kernel/atlas/particles/) and [Particle Data Group review of QCD](https://pdg.lbl.gov/2024/reviews/rpp2024-rev-qcd.pdf). Properties identify a species within a model. Measured masses carry uncertainty and can depend on convention.

## Read the word, follow the sense

In both Plain and Labeled mode, `manner_s1` now reads “how something is **done** or how it **happens**”. Labeled mode places the identifiers in a separate key. The word itself remains clickable.

The old inference for *done* was `do_s4` (engage in). We chose `do_s5` (perform an action). *Happens* retains `happen_s1`. The correction extends to the other labels sharing the same concept and wording, *fashion*, *mode*, *style* and *way*. The completion reading of *carry out* in `do_s5` would lead back to *manner*. Linking that phrase as a whole to the starting synonym `perform_s1` avoids the loop. The six changes are reversible annotations in the new reader. [Decision](../../kernel/atlas/manner.json) · [Checks of all 206,941 wordings in each mode](wording.json).

## Study status

This is an exploratory extension suggested by Jason K. Resch. See the [plan](../../kernel/atlas/PLAN.md), [molecular addendum](../../kernel/atlas/EXTENSION.md) and [construction and evaluation notes](../../kernel/atlas/). The particle route and wording repair followed observations during the study. The construction contexts did not receive the registered predictions. The coordinator knew the earlier results, reviewed proposals and designed the graph comparisons. The contexts used a shared runtime. This is neither a new test of old predictions nor an independent semantic audit.

The original Princeton WordNet 3.0 data, Gloss Corpus attribution, English study and first mathematical edition remain available. See the offline reader’s **Sources & licenses** and the [English study](../wordnet-full-2/). The symbols are supplementary readings. A successful ordering does not establish equivalence to a gloss, exhaustive chemical coverage or a unique minimal vocabulary.
