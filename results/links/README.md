# Which sense did the definition mean?

[Reader](../../dictionary/Acyclic-Dictionary-Shared.html) · [Edits](changes.tsv) · [Changes in downstream use](reach.tsv) · [Open lookups](unresolved.tsv) · [Coverage](../reader/coverage.tsv) · [Rebuild](../../reader/README.md#rebuilding)

This exploratory audit held the set of 598 English starts fixed. The most striking change was to *involve*. The reading that suggests implicating someone had been used for hundreds of descriptions of what something includes. For instance, in the description of *non-zero*, “involving zero” is about inclusion. Changing these links changed which starting senses appeared indispensable.

| Reading | Direct users before | Direct users after | Downstream before | Downstream after |
| --- | ---: | ---: | ---: | ---: |
| `involve_s1` · implicate | 946 | 13 | 203,517 | 52 |
| `involve_s5` · include as a part | 0 | 668 | 0 | 198,916 |
| `act_s1` · legal document | 2,513 | 7 | 200,539 | 44,392 |
| `act_s2` · action | 531 | 2,993 | 199,824 | 201,295 |
| `consist_s1` · originate in | 2,099 | 0 | 195,356 | 0 |
| `consist_s4` · be composed of | 68 | 2,167 | 195,005 | 195,353 |

Reach counts unique dependent labels, both direct and indirect, excluding the selected label. Sets overlap. A change in one prerequisite can change the reach of many others. For example, `addition_s2` uses the action reading, `statute_s1` still uses the legal one, and `attitude_s1` uses the verb for behaving in a specified way.

The [comparison](impact.json) shows that 11,448 labels changed their sets of required word inputs. Across 206,941 sense labels the graph lost 11,983 edges and gained 11,423. All 1,139,140 resulting word edges lead to strictly earlier senses. The mean depth, defined as the longest prerequisite path per label, rose from 339.63 to 349.84, with the maximum rising from 519 to 530. This audit used meaning as the selection criterion. Some correct readings cost more steps.

| Share available | English starts before | English starts after |
| --- | ---: | ---: |
| 50% | 208 | 202 |
| 90% | 262 | 261 |
| 95% | 281 | 280 |
| 99% | 370 | 370 |

Each column ranks its own starts by downstream reach. The count includes supplied labels. The same 52 model terminals and 31 grammar-only terminals are supplied at rank zero. The small shift in coverage despite large changes in individual rankings illustrates why these rankings alone cannot identify a minimal vocabulary. The [full comparison](reach.tsv) includes every label whose direct or downstream count changed.

## Scope of review

Depth was recorded in the [input reader](https://github.com/jasonkresch/acyclic-dictionary/tree/9ce8482e7015e6d4e39d431b49695c716597ecbc/results/reader/) before any changes. Depth zero means no required word inputs. Depth one requires only terminals. A definition with both a short route and a deep route is assigned the greater depth.

| Original depth | Sense labels | Targets examined | Labels edited | Edit records |
| --- | ---: | ---: | ---: | ---: |
| 0 | 681 | 4,934 | 381 | 688 |
| 1 | 362 | 779 | 120 | 131 |
| 2 | 168 | 589 | 61 | 77 |
| 3 | 183 | 709 | 75 | 112 |
| 4 and deeper | 205,547 | 1,170,928 | 11,343 | 11,954 |
| Total | 206,941 | 1,177,939 | 11,980 | 12,962 |

- Fresh-context AI reviewers examined the first 1,394 entries with their candidate meanings and surrounding text. They received neutral exports and no registered predictions. Their [proposals](../../reader/assessment.tsv) can differ from the final choices, particularly when a definition was rewritten. The 7,011 targets include 169 inputs without a printed span. This was an AI review with no independent human adjudication.
- All depths received a computational screen. It covered 1,175,780 inline target occurrences and 2,159 inputs presented separately. Multiple occurrences can point to one required input. For 922,842 targets with more than one reading of the spelling, the screen made 7,225,802 comparisons with alternatives, excluding self and synonymous or identical definitions. [Counts by depth](by-depth.tsv) and the [compressed inventory](inventory.tsv.gz) include every label.
- The [8,744 candidate discrepancies](context.tsv) are a queue for further review of the **input** edition. The score uses overlap of informative words with candidate glosses and examples, weighted by inverse frequency. See [the screen](../../reader/screen.py) for exclusions and thresholds. A high score can favor a word mentioned in an example over the intended meaning. The score never changes a link.
- Of the 12,962 edit records, 10,945 use [local rules](../../reader/contexts.py) on previously inferred links, 968 use individual assessments, 675 transfer matching decisions within a synonym set, 302 come from a [follow-up](../../reader/followup.tsv), 23 repair spans or local wording, and 49 are full rewrites. A transfer requires the same gloss, source target and character positions. The record count includes optional lookups, grammar reclassifications and removals. It is not an estimate of the number of proven errors. The overall number of labels with different wording is 54.
- The follow-up inspected remaining uses of the legal *act*, *consist* in the sense of originating, and the implicating sense of *involve*. Another repair splits “rock star and bass guitarist” into appropriate terms for all three McCartney labels. The old overlap had led to *rock bass*, a fish. The electrical entries now distinguish energy per unit charge from charge itself and from energy per unit time. The displayed equations retain their assumptions.
- A [trial before the final repairs](before-repairs.tsv) exposed ten cyclic substitutions in nine entries. For instance, changing *located* in `spot_s1` would have led directly back to `spot_s1`. The new gloss reads “a particular point on the surface of a region.” [Nine rewrites](../../reader/repair.json) allowed the graph to pass with [no deferred cyclic substitutions](cycles.tsv). Additional [wording decisions](../../reader/clarify.json) were made during review. The earlier trial is a diagnostic within this audit.
- In 42 places an optional lookup was withheld because no satisfactory target was identified. The [open list](unresolved.tsv) records each reason. Two further optional links to quoted words were removed separately. In the [change log](changes.tsv), offsets are zero-based in the input gloss. `GRAMMAR` marks a grammatical use, `REMOVE` a withdrawn lookup. Required inputs are recomputed for changed definitions. No terminal was added or removed.

## Grammar and verification

The earlier packer could align content words in a rewritten gloss while omitting grammar. In the revised reader, uncovered function words get their own buttons. This adds 11,476 tags across 2,728 labels, including 1,703 for *of* and 636 for *to*. These counts include the new wording and are separate from the edit table. A word inside a linked expression may still open the expression. Grammar annotations do not add lexical dependencies.

The reader test checks every definition for uncovered standalone *to* and *of* and checks the emitted grammar handlers. It opens both forms at two simulated widths, follows links and returns to the originating word. The tests also check every lexical edge, the menus, tree and coverage. The separate Python traversal recomputes all terminal reaches and coverage prefixes. A live browser layout check was unavailable in this build environment.

This is exploratory work on the existing reader. Editorial reviewers shared a workspace through neutral files. The integration, rule design and evaluation were done in the project session. No new blinded experiment is claimed. Many links came from project inference or alignment, so a bad link need not be a WordNet error. The review does not establish that every target is correct. Deep entries in particular still need contextual review. No accuracy rate follows from the number of corrections, and a cycle-free graph only guarantees termination for its recorded prerequisites.
