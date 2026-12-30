# Replaying the recursive physical study

[Study plan](PLAN.md) · [Construction instructions](BRIEF.txt) · [Report](../../results/kernel-3/) · [Reader](../../dictionary/Acyclic-Dictionary-Reduction.html)

## Rebuild

Use Linux, Bash, Python 3.12 and Node.js 24, with assertions enabled and the standard utilities sha256sum and cmp. The reference build used Python 3.12.16 and Node 24.24.0. The scripts use standard libraries and local inputs. From the repository root on the mathematical-kernel branch, choose an output directory that does not exist.

```bash
sha256sum -c results/kernel-3/SHA256SUMS
bash kernel/reduction/replay.sh ../physical-replay
```

The 206,941-row file `../physical-replay/order.tsv` is the same table available from **Save order**. The four tab-separated fields are one-based rank, label, route and the list of earlier ranks. The replay compares every study TSV and JSON with the archive and checks the packaged HTML for byte equality. Compression library differences can affect HTML bytes. The original Atlas, the WordNet unpacker, the Atlas annotation repair and the Atlas reader test harness are required. The replay does not edit any input.

## Separation of work

Three fresh construction contexts received [these instructions](BRIEF.txt) and the three files specified by [neutral.sha256](neutral.sha256). The [extraction script](extract.cjs) decodes the embedded dictionary, reapplies the Atlas link repair and exports the inventory, the remaining starting senses and the previous notation. Only the coordinator used the additional graph file. The domains were kinematics, matter and larger systems. Coordination included exact shared labels at domain boundaries. The builders did not receive the registered predictions, links, reach or evaluation repository. Contexts shared a runtime. This arrangement does not guarantee hardware isolation or independent training exposure.

The coordinator reviewed the outputs, saw the earlier results and wrote the evaluation and interface. The domain folders and their [checksums](handoff.sha256) preserve the returned definitions and tests. The [editorial decisions](review.json) are independent of those files. The geology supplement and the ratio comparison followed an initial inspection. The ratio comparison is an exploratory sensitivity test. No historical prediction is rescored.

## Implementation

1. [run.py](run.py) pins the 481-entry prefix and admits a batch only if every required lexical input appeared in a previous batch or the prefix. Ordered dependencies on the same concept are excluded. The mathematics package is implicit in all new formulas. Original physical assumptions inside the prefix are held fixed. New packages propagate through the new formulas. The published order uses standard units. The ratio run substitutes only [three entries](kinematics/relative.tsv) under the restricted physical assumptions.
2. [reach.py](reach.py) carries bit sets of starting labels along the graph in topological order. A bit is set once per descendant regardless of path multiplicity. Column sums exclude each label itself. For each ordinary remaining start, take the union of sets for its stored English inputs. Its own bit means that restoration would introduce a cycle. Try initially eligible labels alphabetically, substituting the accepted prerequisite sets into the other candidates, and repeat in reverse order as a check. All individually eligible restorations fit together in every configuration here. The fixed math inputs and active model entries retain their designated role.
3. A second traversal checks whether each sense reaches only modeled inputs. Ordinary entries need at least one linked prerequisite, no local gap and all inputs already accepted by this traversal. This is a graph property. The [English study](../../results/wordnet-full-2/) documents gaps, automatic annotations and other limitations.
4. [verify.py](verify.py) reconstructs dependencies from the exported ranks. It checks their identity against the active proposals or original links, builds the reverse index and independently runs Kahn's algorithm. It verifies all 2,920 remaining ordinary loops by exhibiting actual paths, rechecks ten reach counts by direct traversal, and exercises selected numeric examples. Each witness starts with a stored, currently suppressed edge. The other edges must all exist in the final DAG. The archived path need not be shortest. The browser finds a shortest return route on demand.
5. [package.py](package.py) verifies the source digest, embeds the new records, and checks all three previous encoded blocks for byte equality. [reader-test.cjs](reader-test.cjs) loads the packaged JavaScript with test doubles, exercises every proposed card, checks labels, presets, restorations and the inflected wording of *manner*, and compares the complete export with the checked order.

Source details and explicit idealizations appear in [mechanics](kinematics/), [relative measurements](kinematics/relative.md), [matter](matter/), [systems](systems/) and [geology](systems/supplement.md). The formulas are editorial and scientific proposals. The replay verifies structural consistency and selected calculations. It cannot establish that the notation exhausts the meaning of each word.
