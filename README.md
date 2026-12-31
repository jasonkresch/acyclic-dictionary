# The acyclic dictionary · Mathematical edition

> **Evaluation and archival repository.** Anyone constructing the dictionary or writing its construction code must work in a separate, isolated environment. Do not give this repository, its history, or its links to the builder. See the [29 December separation policy](research/amendments/2026-12-29-isolation.md) for the exposure declaration and handoff procedure.

**Which meanings must a reader already know to learn the rest of a language from its definitions?**

A research project proposed by Jason K. Resch. The initial aim is an ordered dictionary of 20,000 common English headwords, with each occurrence linked to its intended meaning. The project will also ask what an unfamiliar reader can infer from relationships among words alone.

## Read the dictionary

**208 English starts now cover the full dictionary when paired with 83 model and grammar inputs.** The [category review](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-categories) shows how 239 of the 250 least-used former starts were defined. [Explore countries and continents](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-countries) or [inspect the results and limits](results/category/).

Try [sage](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#sage_s3) and follow its genus. The genus describes the flowers and shows sage as an optional example. [France](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#france_s1) links to the country category and Western Europe. The dictionary includes all 206,941 original sense labels plus three modern state entries.

**[Download the offline dictionary](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Shared.html)** · [How the reader works](reader/) · [Ranked starting senses](results/category/coverage.tsv) · [Definition and example audit](results/examples/) · [Sense-link audit](results/links/) · [Mathematical audit](results/formal-audit/)

[Explore all 208 starting senses](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-audit), [inspect 2,489 tagged forms](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-audit-grammar) or [test the effect of withholding a grammar-only input](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-audit-inputs). The mathematical audit records candidate readings separately from the published dependencies.

[Open the live reader](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#hops_s1) to inspect *hops*. Its definition identifies the plant. The use of its flowers in beer is an optional example. The [coverage table](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#coverage) now ranks 208 English starting senses. Rank zero supplies 52 model entries and 31 grammar-only entries.

Open the downloaded HTML file in a recent browser. Choose a meaning from the menu beside the headword. Select an underlined word to follow its sense, or use **+** to expand a branch in place. The tree shows prerequisites on the left and words using the selected meaning on the right.

In `addition_s2`, *act* opens the sense for an action. The brown dotted words *of* and *to* open grammar guides and examples. [See which links changed](results/links/changes.tsv) and [how the rankings shifted](results/links/reach.tsv).

Try *have_s2* and click *sense* to open the meaning of a word or expression. **Inspect sense links** distinguishes project inferences from Princeton tags and reviewed choices. Use the **Dependents** menu for representative examples, direct reuse, downstream reach, example frequency or alphabetical order.

Try *unpaired* to see how two items form a pair, or *water* to trace a physical formula. **Coverage** shows how much of the dictionary each additional starting sense unlocks.

<details>
<summary>Research archive and earlier readers</summary>

## Shared foundations · Study VIII

**[Download the dictionary](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/archive/Acyclic-Dictionary-Shared.html)** · **[Interactive coverage](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/archive/Acyclic-Dictionary-Shared-Coverage.html)** · [Results and caveats](results/kernel-8/) · [All starting decisions](results/kernel-8/audit.tsv) · [Shared inputs](results/kernel-8/payments.tsv) · [Methods and tests](kernel/shared/)

Open either downloaded HTML file offline. The new reader opens on *organism*. Follow *alive* to *have* and *life*, or select **Shared starting senses** to see why one sense of *stone* can stand in for both *cherry* and *plum*. Choose **Refined** to compare with the previous edition.

The 206,941-label graph now uses **600 English starts**, down from 1,233. Seven new inputs replace fifteen older ones beyond the gains from editing definitions. With 52 model stops and 31 unlinked entries also supplied, the first 300 English starts give **97.03%** coverage. Average longest chains grew from 297 to 340. This is a result for the linked definitions. A [single illustrative example](results/kernel-8/example.tsv) shows how a misleading link can inflate a sense’s apparent importance.

## From general to specific · Study VII

**[Refined dictionary](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Refined.html)** · **[Interactive coverage](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Refined-Coverage.html)** · [Results and examples](results/kernel-7/) · [All starting decisions](results/kernel-7/audit.tsv) · [Methods and tests](kernel/refine/)

Save either HTML file and open it offline. Start with **irritation**, then try **wheat** to see why cereal grass is the starting term. Under **Browse the evidence**, choose **Direction of the break** or **Broader replacements**. The previous editions remain available.

All 2,434 earlier starts were reviewed. The new ordering derives 1,254 of them and adds 53 broader or conceptually prior starts, leaving **1,233**. With the same 84 fixed entries available, the first **498** ranked starts cover 90% of the 206,941 senses. Chain lengths increased. These are experimental readings and the semantic audit remains open.

## Starting senses and cumulative coverage · Study VI

**[Interactive coverage table](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Coverage.html)** · **[Complete offline dictionary](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Compact.html)** · [Findings and tables](results/kernel-6/) · [Rebuild and test](kernel/compact/)

Open either file in a recent browser. Coverage ranks starting senses by distinct downstream reach and reports what can be derived using each prefix. Select a percentage to jump to the first matching rank. Compare five reading orders and download their tables. The full reader also includes original glosses, new readings, individual edit trials, dependency paths and remaining loops.

The most compact trial reduces 2,920 English starts to 2,434. The first 562 cover half the 206,941 senses. The first 989 cover 90% when supplied entries count as known, or 1,004 for derived definitions alone. The Balanced order keeps 2,528 starts and reduces average depth from 222.58 to 64.51. These are experimental graph results. The definitions still require semantic review.

## Grammar, particle equations and two observers

**[Download the Structure edition](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Structure.html)** · [What did Grammar hide?](results/kernel-5/) · [Form directory](results/kernel-5/grammar-forms.tsv) · [Rebuild and test](kernel/grammar/)

The new reader opens on the electron. Choose **Ψ Particles** to compare the field equations and move one observer relative to another. Choose **¶ Grammar** to inspect all 2,507 forms, search the actual uses of *without*, or review the 31 entries whose entire gloss received that tag. Both additions are inspection tools. All previous study data remain intact.

## Explore in both directions · Paths

**[Download the Paths edition](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Paths.html)** · [What reaches mathematics?](results/kernel-4/) · [Inspect all 54 cases](results/kernel-4/math-paths.tsv) · [Reader code and checks](kernel/paths/)

Open the HTML locally in a recent browser. Start at **pressure**. Prerequisites appear on the left and direct dependents on the right. Click either heading to search the full list. Choose **∑ Kernel** for the symbols and their uses, **NAND** for an interactive adder, or **Evidence** for a route from personal observations to shared measurements. Try `asleep_s2` at three levels to see where its two paths end.

Paths uses the same 206,941 senses and the same model as Study III. Its new reach counts and examples are exploratory.

## Recursive physical definitions · Study III

**[Download the offline dictionary](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Reduction.html)** · [Results and limits](results/kernel-3/) · [Ranked foundations](results/kernel-3/foundations.tsv) · [Replay](kernel/reduction/)

Open the HTML in a recent browser. **Reduction** starts at capillary action. Select an earlier input, follow a trail back, inspect the loop for `chalk_s1`, or compare **Physical** with **Ratios** in **Assumptions**. **Save order** exports every checked rank. The earlier Atlas, Kernel I and English views retain their own counts.

The full model brings the supplied vocabulary from **3,370 to 2,973**. The 206,941-sense order is acyclic. This is conditional on the stated physics, measurement, biological and functional assumptions. The [full report](results/kernel-3/) separates the effects and lists the cases left open.

## Physical and mathematical atlas · Study II

**[Download the offline Atlas](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Atlas.html)** · [Results](results/kernel-2/) · [First 481 steps](results/kernel-2/first-steps.tsv) · [Reproduce the study](kernel/atlas/)

Save the HTML and open it in a recent browser. Choose **Reading order** to start at water and follow its ingredients down to the physical inputs. The alternate order covers all 206,941 labels. In **Explore**, try `manner_s1` and select **Labeled** to see inflected words alongside their sense key.

The Atlas tests spatial relations, measurement, mathematical definitions, elements, molecules and particles. **Kernel coverage** shows how the results depend on the selected assumptions. Of 3,403 starting labels, 29 have mathematical candidates, another 104 have model-dependent readings and 31 have atomic number keys. In a separate graph experiment, 37 starting labels gain prerequisites at a cost of four supplied field identities. Physical interpretation, laws and conventions remain explicit assumptions.

## Mathematical kernel · Study I

**[Download the mathematical dictionary](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Kernel.html)** · [View file](dictionary/Acyclic-Dictionary-Kernel.html) · [English edition on main](https://github.com/jasonkresch/acyclic-dictionary/tree/main)

Save the HTML file and open it in a recent browser. It works offline. The **Kernel** tab opens first. Every starting sense retains its English definition. Select a sense to inspect its place in the original reading order, its source wording and its cycle. The other 203,538 entries retain the English reader's behavior.

**Of 3,403 starting senses, 19 have provisional derived definitions and 2 map directly to supplied operations. The reader also shows 102 proposals with external assumptions, 81 partial readings and 4 disputed candidates.**

- [Read the results](results/kernel-1/README.md) or [browse the English and symbolic readings side by side](results/kernel-1/catalogue.md).
- [Check all 3,403 starting senses](results/kernel-1/senses.tsv), including cases where no formula was proposed. The reader's **Save CSV** button exports the filtered selection.
- [Explore all 512 module combinations](results/kernel-1/subsets.tsv), [the effect of each omission](results/kernel-1/omissions.tsv) and [the range at each module count](results/kernel-1/envelope.tsv).
- [Read the study plan](kernel/PROTOCOL.md), [module definitions](kernel/construction/kernel.json) and [reproduction instructions](kernel/README.md).

All results are provisional. The switches count the expressions tried in this edition. A new derivation could change the results. This branch leaves the original English study and registered predictions intact.

## English comparison edition

**[Download the full WordNet dictionary](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/main/dictionary/Acyclic-Dictionary-WordNet.html)** · 13.6 MB · [View file on GitHub](dictionary/Acyclic-Dictionary-WordNet.html)

Save the HTML and open it in a current browser. The reader works offline without installation. Click a definition to follow its sense, expand a tree or compare the foundations of two meanings. Open **Revisions** to compare the original and edited wording. All 206,941 WordNet senses are present. The revised order supplies 3,403 starting senses, down from 5,041 on the same inventory. Eleven entries still have direct or inherited gaps. Independent semantic review is pending.

- [Full study, stage counts and reproducibility](results/wordnet-full-2/README.md)
- [First pilot and scorecard for the 13 registered predictions](results/wordnet-pilot-1/README.md)
- [Earlier 20,000-headword pilot HTML](dictionary/Acyclic-Dictionary-Pilot.html)
- [Source credits, citations and notices](dictionary/SOURCES.md)

This exploratory study uses **Princeton WordNet 3.0** and the **[Princeton WordNet Gloss Corpus](https://wordnetcode.princeton.edu/glosstag.shtml)**. The project is responsible for its readings, revisions and ordering.


</details>

## Begin here

- [The frozen predictions](research/prestudy/Predictions-v1.md) put the competing conjectures, prior exposure and scoring rules on record.
- [The protocol](research/Protocol.md) separates source selection, cycle elimination and learning tests.
- [Permanent sense labels and three views](research/amendments/2026-12-29-sense-identity.md) define the required outputs and acceptance checks.
- [The independent handoff](experiments/handoff.md) records the neutral assignment and the isolation checks required before construction.
- [The dictionary format](data/README.md) describes what must survive every revision.
- [The Iota experiment](formal/README.md) asks how much information a language can place in structure.
- [Run records](experiments/README.md), [evidence ledger](results/README.md) and [amendments](research/amendments/README.md) keep predictions, observations and changes separate.

### The construction principle

Treat each **meaning** as a node. Preserve every original definition. A new explanation is eligible only after review for meaning and clarity. A reader can use any complete eligible explanation once every meaning it relies on is available. Count every supplied starting meaning, including those outside the ranked vocabulary. Report assumed grammar separately.

No preference for mathematics, physics, computation, mental vocabulary or any other foundation enters construction. Classify concepts only after solutions are frozen. The original cyclic dictionary remains a control. **Anyone editing or judging definitions blind should receive only the assigned material, without access to the prediction register.**

### Try the evaluation prototypes

The author of these prototypes had seen the predictions. The code can select a base and an ordering for engineering tests. **It is excluded from constructing the dictionaries used to test the forecasts.**

Use Python 3.10 or later. The programs use only the standard library. From this directory run any of the following commands.

```sh
python3 -m unittest discover -s tests -v
python3 lexicon.py tests/fixtures/toy.jsonl --mode original
python3 lexicon.py tests/fixtures/toy.jsonl --mode reviewed
python3 compare.py tests/fixtures/toy.jsonl scratch/first-demo --seeds 3
python3 formal/iota.py
```

The demonstration uses six invented senses. The source requires two supplied meanings. The alternative explanation written for the fixture reduces that to one. This is a deliberately constructed unit test. The two counts have no evidential value for English. Each comparison needs a fresh output directory.

| Program | What it does |
| --- | --- |
| lexicon.py | Checks input coverage, finds groups of mutually dependent senses, compares lemma and sense cycles, chooses a base and ordered definitions, checks the order and reports bounds. |
| compare.py | Runs paired comparisons using the same inputs and seed range, records hashes and variation between bases, and preserves individual reports. |
| formal/iota.py | Evaluates a tiny one-combinator language with an explicit application rule and a contraction budget. |
| preserve.py | Creates a readable snapshot plus a Git bundle, clones it in isolation, checks history and reruns tests before delivery. |

For small inputs the solver searches all relevant smaller seed sets, with a default limit of 14 senses. For larger inputs its greedy order supplies an upper bound. Disjoint closed groups supply a lower bound. Only coincident bounds or exhaustive search establish the optimum for that snapshot. Completeness of the senses and semantic equivalence are separate human judgments.

## Reproduce the record

The [first GitHub commit](https://github.com/jasonkresch/acyclic-dictionary/commit/e784becfadf4f5a2f8bb0f15737a72104adb1e44) contains only the prediction register. GitHub recorded it on 29 December 2026 at 16:29:38 UTC. This is a public record before corpus work. It has no independent study registration or peer review.

```sh
git show e784becfadf4f5a2f8bb0f15737a72104adb1e44:research/prestudy/Predictions-v1.md
git diff e784becfadf4f5a2f8bb0f15737a72104adb1e44 HEAD -- research/prestudy/Predictions-v1.md
shasum -a 256 research/prestudy/Predictions-v1.md
```

The [original offline history](archive/README.md) preserves six commits and two annotated Git tags. The GitHub upload created a separate history. Both histories start with exactly the same file.

Expected SHA-256 of the file is `f872e8505b36d4186f145feabe26cbf12161b730bb4a9b6e45ffd2ae4ef66eee`.

### Preservation

Commit new work in small steps. Preserve dated amendments instead of revising predictions. Create a fresh versioned archive from a clean main checkout with `python3 preserve.py ../Acyclic-Dictionary-next.zip`. Preserve the archive and any restricted data that it omits in independent storage. The backup includes main and tags. Unmerged branches, ignored files and remote settings are outside the archive.

### Next milestone

The exploratory pilot used procedural isolation. Confirmatory experiments still require a separate environment, independent review and the registered controls. Retain the initial matched target separately from any full-inventory extension.

The repository has no public license selection yet. Source dictionaries retain their respective terms.
