# How far can the dictionary follow a physical explanation?

30 December 2026 · Study III · A project proposed by Jason K. Resch

[Download the offline reader](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Reduction.html) · [Ranked foundations](foundations.tsv) · [All proposed definitions](definitions.tsv) · [Reproduce the results](../../kernel/reduction/)

The Atlas needed **3,370 supplied senses**. This extension needs **2,973**, a decrease of **397 (11.8%)**. Every one of the 1,126,372 links in the resulting graph leads to an earlier entry. The reader still contains the same 206,941 senses and English definitions.

This is a count of lexical starting points under specified assumptions. The most inclusive model uses physical laws, material parameters, reference standards, biological functions, intentions, perception and contextual judgments. Each can carry substantial information. The experiment does not establish that physics alone suffices, that the full English gloss follows from the formula, or that the information required by the whole dictionary has decreased.

## Try three entries

**Chalk.** Enter `chalk_s1` under **Reduction** and open **Show the previous loop**. Chalk used calcite and calcite used chalk. The new calcite entry identifies a calcium carbonate crystal structure. We could then turn the English links for chalk back on. The separate proposed formula for chalk was incomplete and received no credit. This is a useful distinction between supplying a new definition for a word and repairing a prerequisite further down the chain.

**Vocal resonance.** The last new model to become available was `resonance_s5` in round 21. One route passes through the true vocal fold and the larynx. Others pass through the mechanical resonance of an oscillator and the propagation of sound. Select an earlier input to walk down its branch. The assumption list includes the biology and signal model used here. These rounds measure dependency depth in the chosen notation. They do not measure the intrinsic complexity of the phenomenon.

**Sensation.** In `sensation_s1`, the proposed path goes from a stimulus through a neural response to a report of detection. The report can serve as an indicator. The proposal leaves the awareness specified in the gloss unexplained. It is kept as a partial reading. This is a limit of the proposal and offers no verdict on physical accounts of consciousness.

## Where the 397 came from

| Change | Effect on supplied labels |
| --- | ---: |
| Physical order from the Atlas | 3,370 |
| Previously supplied entries that gained earlier inputs | −397 |
| Additional entries whose English links could be restored | −5 |
| Formerly dependent labels now taken as inputs | +5 |
| **Full model** | **2,973** |

The five newly supplied labels are `entropy_s2`, `mole_s1`, `orbit_s1`, `signal_s3` and `thread_s4`. The latter denotes a screw thread. They have modeled descriptions but no earlier lexical inputs. Fifteen other starting senses acquired notation while remaining lexical terminals. We gave neither group credit for eliminating a start.

The full count includes 2,920 ordinary starts that would still close a cycle, 29 mathematical candidates retained as inputs, 15 other starting labels with zero-input models, the four Atlas field inputs and the five newly charged inputs. Another 31 entries have no linked words despite never being selected as starts. Thus **3,004 entries have zero lexical dependencies**.

### All starting senses were screened

We considered the stored English prerequisites of the 3,366 original starts that remained supplied in the Atlas. On the unchanged Atlas, 896 had a direct link to themselves. Eight could already be restored jointly. A control that performs just these restorations gives **3,362**. The full result improves on that control by **389**. In the full run all eight have new model readings, so they receive no second credit.

The full run freed five further English entries. Each in turn consumes English vocabulary. A return path is a diagnostic of the assigned links and can include sense errors.

| Restored English label | A changed prerequisite on its former return path |
| --- | --- |
| alcohol_s2 | hydroxyl_s1 |
| chalk_s1 | calcite_s1 |
| error_s2 | volume_s1 |
| power_s10 | watt_s1 |
| show_s13 | measuring_instrument_s1 |

[Compare both sets](english.tsv) and [inspect the prior paths](released.json). In particular, the result for *error* reflects an indirect route through *extent*, *volume*, *three-dimensional*, *illusion* and *erroneous*. It cannot establish an explanatory relationship between volume and mistakes.

Of the 2,920 ordinary starts still blocked, 781 have a direct self-link and 2,139 a longer return path. We recorded a [witness for each](cycles.json). Within these fixed links, none of those starts can individually have its English links restored without a cycle. The result does not rule out better definitions, alternative senses or replacing one start with another.

## What happens if we shrink the assumptions?

The [comparison table](scenarios.tsv) is generated from separate graph runs. All retain the Atlas's 481-entry prefix, including its model of matter. “Physical” restricts only the new assumptions beyond that prefix.

| Additional assumptions or comparison | New model readings | Starts given inputs | English restored | New terminals | Supplied total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Restore only | 0 | 0 | 8 | 0 | 3,362 |
| Physics and mathematics | 83 | 44 | 10 | 2 | 3,318 |
| Same, using reference ratios | 143 | 81 | 10 | 2 | 3,281 |
| Standard formulas with units and conventions | 285 | 156 | 6 | 3 | 3,211 |
| Also allow observer and context | 423 | 270 | 7 | 4 | 3,097 |
| Full except four scientific corrections | 571 | 379 | 7 | 5 | 2,989 |
| Full including life, design and signals | 600 | 397 | 5 | 5 | 2,973 |

### Units can enter through the choice of formula

In the standard expressions, a calibrated kilogram enters the mass comparison, mechanical energy includes a joule reading and pressure includes a pascal reading. Removing SI and other human conventions therefore also disabled many further readings.

After observing this, we tried normalizing to arbitrary references. For an isolated pair of bodies exerting equal and opposite forces, one may express the mass ratio as

$$
\frac{m_B}{m_R}=\frac{\lVert a_R\rVert}{\lVert a_B\rVert}.
$$

The accelerations must be nonzero and measured in the same inertial frame. The common scale cancels. Normalizing an energy difference to a positive kinetic energy and a pressure to a nonzero reference load per area gives two further comparisons. No particular standard kilogram, joule or pascal is required for these ratios. A common scale and physical assumptions are still needed.

Under the restricted physical assumptions, substituting just these three readings made **60 additional formulas available**, including 37 more original starting senses. No formula was lost in this test. See [all gains](ratios.json), the [expressions](../../kernel/reduction/kinematics/relative.tsv) and [assumptions and references](../../kernel/reduction/kinematics/relative.md). This comparison was designed after seeing the unit dependence. Its gain is already within the full model's coverage.

In **Assumptions**, compare **Physical** with **Ratios**. The switches recompute which formulas remain available, including indirect dependencies. The independent graph checks below the switches include restorations and newly charged inputs. The order and the export always describe the full standard run. See [one-at-a-time omissions](assumptions.tsv).

## The reach of the model

The original Atlas prefix contained 481 labels. A further 14 English labels depended entirely on that prefix. In the new run, 481 fixed labels, 600 new readings and 401 ordinary entries make **1,482 labels** whose links terminate entirely inside the declared model, up from **495**. This stricter count excludes ordinary unlinked entries and paths with missing annotations. It is a structural test. An erroneous sense choice can also make a path terminate early.

Among the 3,366 original foundations in the comparison, the final graph's largest transitive reach belongs to `point_s1` (199,817), `space_s1` (199,790) and `location_s1` (199,786). The third now depends on the first two. A sense can be highly reused and still have a definition. The same downstream entry often uses all three, so these counts cannot be added.

## What the formulas mean

| Assignment | Proposals | Admitted | Original starts with models | Starts gaining inputs |
| --- | ---: | ---: | ---: | ---: |
| [Geometry, duration, mechanics and units](../../kernel/reduction/kinematics/) | 235 | 225 | 169 | 161 |
| [Particles, fields, materials and chemistry](../../kernel/reduction/matter/) | 198 | 191 | 117 | 115 |
| [Physical systems, life and signals](../../kernel/reduction/systems/) | 199 | 184 | 126 | 121 |
| **Total** | **632** | **600** | **412** | **397** |

The three initial assignments yielded 630 proposals. Two [geology intermediates](../../kernel/reduction/systems/supplement.md) were requested after inspection. The 632 proposals cover 626 distinct labels. The 600 adopted readings represent 589 concepts. Twenty-one readings are partial. Eleven were held because another reading was selected or the label was in the fixed prefix. The three ratio variants are a separate comparison. See the [21 rounds](rounds.tsv), [selected links](changes.tsv) and [editorial record](../../kernel/reduction/review.json).

The full run admits limited physical readings. For instance the three related motion senses include a metaphorical use that the spatial expressions do not capture. Mechanisms can depend on intended purpose, a mineral can depend on provenance, and a living structure on biological function. Some notation is a structured description in words and symbols. The tests do not parse those descriptions as formal proofs.

Four model readings explicitly correct scientific inconsistencies in the retained English. They concern electric potential, negative charge, the phot and simple sugars. The sensitivity run withholds these four formulas and everything needing them, then retries English restoration. This measures sensitivity to four recorded decisions. It is not a general audit of all source wording.

## Reproducibility

The [plan](../../kernel/reduction/PLAN.md) preceded scoring. The [construction and verification notes](../../kernel/reduction/) cover the shared runtime, blinded contexts, exclusions, reference sources and replay. The [independent verification](verification.json) includes an export digest. The reader’s **Save order** produces the full checked table. Original WordNet and Princeton WordNet Gloss Corpus attribution and source notices remain in the offline reader. This exploratory study leaves the original predictions and English graph intact.
