# Finding a joint starting set

This exploratory experiment uses the archived grammar-senses branch at [72c70e8](https://github.com/jasonkresch/acyclic-dictionary/commit/72c70e8dff04d76c8748226a04be261cfd3eb979). The unit of cost is a **meaning**. A word's spelling never buys all its other readings. Ordinary entries retain their s numbers, grammar entries their g numbers. The published dictionary is a fixed input to this experiment.

## Scope

All 206,954 ordinary senses and 703 grammar readings participate. This covers the 163 spellings selected by the existing grammar directory. The 93 earlier ordinary starts are candidates for further definition. The 52 terminal model entries, covering mathematical meanings and physical or conventional inputs, remain givens. Their count is reported separately. Formula entries with their own ordinary prerequisites retain those links.

The previous experiment supplied the archived classifier and its full ledger. Replaying its rules against the pinned reader must reproduce the same decisions. Shared definition records count once in that ledger. A lesson uses the record for its own sense. Formula explanations and supplied descriptions do not add grammar links. Examples do not add dependencies. See the [original method](../METHOD.md) and [sample review](../review.md).

Each explicit analysis lists the **semantic constituents** proposed by its author. English explanations illustrate the proposed meaning and are not restricted-vocabulary sentences. The prerequisite list, the context of use and the notes all matter. It would be circular to infer that a reader understands every word of a starting description because they understand what it denotes. Interpretation, role binding, reference resolution, morphology and word order still require background abilities. The present task defers the construction of a syntax.

## Comparisons

Every comparison is run twice. In **matched**, active reader definitions require each grammar meaning selected by the archived classifier. An unassigned occurrence remains open. In **all_readings**, an undecided occurrence of a listed spelling requires all of that spelling's readings. This is deliberately demanding. Tags outside the inventory remain open in both. These are sensitivity conditions, not statistical confidence limits.

| Variant | Permitted changes |
|---|---|
| baseline | Use the existing dictionary and its grammar analyses |
| grammar | Include the new grammar analyses and remove disallowed analyses |
| ordinary | Include the new ordinary definitions |
| both | Include both sets of changes |
| guarded | Include both, and prohibit obtaining an active entry solely by ignoring every tag in its definition |

The displayed kernel uses **guarded / matched**. In this variant an active entry without any named prerequisite because all its tags were left open must be supplied or taught using a licensed alternative. As a result every terminal in the displayed order is an explicit paid meaning or a declared model input. A partly interpreted definition can still involve open tags. The reader shows the effect of excluding those paths entirely. The unguarded baseline and both rows measure changes under identical handling of open tags.

## Construction

1. A clause in the original [grammar table](../senses.tsv) is a conjunction of required IDs. The vertical bar separates alternatives. A dash means no analysis. The new tables contain one additional complete option per row, with a note for assumptions. [Excluded routes](exclusions.tsv) preserve their reasons.
2. The solver holds fixed lexical explanations outside the set of entries given choices. It projects the fixed DAG onto the variable meanings and preserves every available alternative. Each original starting sense, grammar meaning and ordinary entry receiving a choice is eligible as a paid seed. The guarded comparison also prices entries with only open tags. Each additional seed is charged at the same cost and identified by ID.
3. A meaning can be learned once all members of one of its alternatives are available. To certify a lower bound, consider a set in which every route to every member requires some member of the set. At least one member must be supplied. Disjoint sets give independent requirements. The solver also uses bounded search. Report an interval whenever the lower bound and verified solution differ. Several different starting sets and orders may achieve the same minimum.
4. Restore every ordinary link, choose the first original route matching the solver's projected witness, and count depth by the longest chain. Check every prerequisite at a strictly lower depth. The [independent audit](audit.py) verifies the alternatives, projected edges, seed cost, original links, disjoint witnesses, tags and unprojected order anew. When disjoint certificates do not suffice, the optional SciPy check attempts to disprove a solution costing one less input.
5. The offline reader stores the selected explanations, IDs, links, partial annotations and model statements. It computes downstream reach on the selected graph and lets a reader follow the lessons. Its starting-set slider uses descending reach, with ID as a tie-break. Coverage includes supplied meanings. The second count rejects any path containing unresolved or unlisted grammar tags. It still assumes the correctness of the semantic analyses. The teaching order is a witness to acyclicity, not an ordering that minimizes the length of a course.

## Reproduction

Run the following from the root of the branch. Use Python 3.11 or newer and Node 20 or newer. Budget several GB of memory for the large graphs. The main process needs no network or third-party package. The last command additionally requires SciPy.

```sh
cd grammar/kernel
sha256sum -c INPUTS.sha256
work=$(mktemp -d)
sh run.sh "$work"
python3 audit.py "$work/source" "$work/run" --check-lower
```

The temporary run directory preserves a full schedule, bounds and candidate projections for each condition. The public results include both guarded proofs, the matched order, comparison statistics and an offline HTML decoder. The test decodes the HTML payload, checks the whole graph against the saved order and exercises navigation logic using Node with simulated controls. It does not measure browser layout or comprehension.

## Independence

Three independent model contexts, without inherited conversation, handled ordinary explanations, grammar analyses and optimization code. The authors were told to avoid project history, prediction material and outcome targets. Inputs were restricted by instruction to the archived tables, the extracted reader, its grammar occurrence ledger and supporting code. Contexts could use their own scratch data. The code author tested synthetic inputs. The authors could use local checks for sense fit and circularity. The coordinator wrote the evaluation and presentation, saw work in progress, reproduced the existing baseline and requested an explicit accounting for active definitions whose only content was unassigned tags. The coordinator received no independent human validation of these definitions.

The shared working environment did not enforce isolation at the filesystem or tool level. This work does not qualify as a blinded confirmatory test under the [separation protocol](../../research/amendments/2026-12-29-isolation.md). It supplies a reproducible set of candidate analyses for criticism and further experiments. The code, proposed alternatives and source checksums are committed before the joint scoring run.
