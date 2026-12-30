# Physical and mathematical atlas

[Study plan](PLAN.md) · [Construction brief](BRIEF.txt) · [Molecule and particle addendum](EXTENSION.md) · [Results and caveats](../../results/kernel-2/) · [Reader](../../dictionary/Acyclic-Dictionary-Atlas.html)

## Reproduce the archived edition

From the root of a checkout of the mathematical-kernel branch, use Bash on Linux, Python 3.12, Node.js 24 and the standard utilities sha256sum and cmp. Use a fresh output directory. Run with assertions enabled. The scripts use only standard libraries and local inputs.

```bash
sha256sum -c results/kernel-2/SHA256SUMS
bash kernel/atlas/replay.sh ../atlas-replay
```

The replay checks the frozen handoff files, extracts the inventory and generates the study tables. It verifies every dependency rank, compares the archived JSON and TSV files and standalone HTML byte for byte, and leaves the complete order in `../atlas-replay/reading-order.tsv`. The packaged reader test checks that its export produces that same file. Compression library versions can affect byte equality. The reference build used Python 3.12.16 and Node 24.24.0.

The English reader, the first mathematical reader, the unpacker in `dictionary/reader/unpack.js` and `results/kernel-1/senses.tsv` are required. [input.cjs](input.cjs) checks the English digest. [package.py](package.py) checks the earlier mathematical reader's digest and preserves both earlier embedded data blocks. The [checksums](../../results/kernel-2/SHA256SUMS) cover the new implementation, reader and results excluding the checksum file itself. Plans were archived separately before the relevant measurements.

## Who saw what

Three fresh construction contexts received a stable-ID-sorted inventory and neutral instructions. Their permitted input included labels, spellings, part of speech, concept, starting flag, English wording, original wording and examples. It omitted predictions, reference links, reach, prior annotations and scores. The assignments were [spatial language](spatial/), [quantity and physical laws](quantity/) and [mathematics with element keys](structure/). The last two contexts also supplied [particle](particles/) and [molecule](molecules/) proposals respectively. [Handoff checksums](handoff.sha256) record the five resulting directories. The scripts inside each directory use the neutral inventory, with their original handoff paths in the individual notes. Use the replay command above for the repository layout.

The construction contexts had separate instructions in a shared runtime. There was no hardware sandbox separating them. The coordinator knew the prior findings, joined the results, recorded [editorial changes](review.json), prepared the interface and examined alternative dependency graphs. A construction context also reviewed the intended sense of *done* without the graph. The resolution of the resulting loop was an editorial choice. None of these exploratory comparisons re-score the registered predictions.

## How to read the checks

* [score.py](score.py) joins by stable label, checks the earlier IDs and wording, preserves alternatives and selects one assessment per label for counts. Priority runs from derived, direct and model to key, partial and held. It imports only the 21 earlier mathematical candidates. Every model has at least one declared interpretation. The [starting table](../../results/kernel-2/starting-senses.tsv) also retains the prior assessment for other labels.
* [paths.cjs](paths.cjs) extracts paths in the original English graph. [links.js](links.js) applies the [wording decision](manner.json) to a working copy. [check.cjs](check.cjs) tests both versions, the element and molecule substitutions, and the constituent route. It uses a topological sort, constructs the chosen prefix and then verifies every input has strictly smaller rank. For the 16 field tests, it contracts paths between field labels, storing witnesses. A full sort checks both endpoints of this sweep. Every cycle must meet a field label because removing all four outgoing lists gives a DAG.
* [prose.cjs](prose.cjs) renders every definition in both English modes and checks text and the example's destinations. [reader-test.cjs](reader-test.cjs) loads the packaged script with test doubles, checks the formula cards, molecular and particle comparisons, order lookup and export. These are logic checks. They do not measure visual layout.
* [atlas.js](atlas.js) and [atlas.css](atlas.css) add the study to the reader. The order panel uses alternate lexical prerequisites only for the declared physical labels. Explore uses English links with the recorded repair. The original historical witnesses refer to the archival graph.

These checks establish reproducibility, structural properties and selected examples. They cannot prove that each formula is equivalent to a natural-language sense. The [English study](../../results/wordnet-full-2/) documents outstanding annotation gaps. Attribution and the source notices remain in the reader.
