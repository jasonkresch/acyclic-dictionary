# Beer, hops and circular explanations

[Published reader under test](https://github.com/jasonkresch/acyclic-dictionary/tree/4464ba69e03c406bd25df7107fea8aec2fa5c5ce/dictionary) · [Direct pairs](two-way.tsv) · [All English starts](returns.tsv) · [Trial results](loops.json) · [Diagnostic code](../../reader/loops.py)

**A reader can follow a circle from beer to hops and back.** The current dictionary's derivation order is acyclic because it takes some meanings as given. The prose can still refer back to those meanings.

| Where the reader starts | What the reader clicks | Target | Role |
| --- | --- | --- | --- |
| `beer_s1` | hops | `hops_s1` | Optional lookup in a supplied sense |
| `hops_s1` | beer | `beer_s1` | Required word input |

In **Inspect sense links**, the two roles are labeled *Lookup only* and *Prerequisite*. Beer has zero required word inputs, but its gloss has nine distinct linked word senses. The distinction is useful for modeling a reader who already knows beer. It leaves an explanatory gap for someone trying to learn both meanings from the dictionary. The two directions select the intended readings. Disambiguation alone cannot fix this example.

## Could the dictionary teach beer instead?

Only one of the nine linked targets leads back to beer along required edges. It is hops. Activating all nine as prerequisites leaves 142 entries unordered, including entries blocked by the cycle. The 142 are not all members of the cycle.

The plant description already identifies a twining perennial by its heart-shaped leaves and cone-like flower clusters. The beer reference describes a use of those flowers. A possible editorial split is to describe the plant and its bitter flowers first, and put their use in beer in an example. Then the beer definition can use hops. The reader still benefits from the example.

The first trial simulated that split by removing just the required `hops_s1` → `beer_s1` edge, retaining the other 16 inputs to hops and activating all nine lookups in beer. The complete graph sorted successfully, with hops at depth 433, beer at depth 434 and **597 English starts**. This is a graph test. It does not change the published reader or claim that the resulting plant description is sufficient for botanical identification.

## How common is this?

For each of 598 supplied English senses, the test followed each distinct optional target, then only required edges. The [table](returns.tsv) counts targets, not paths. Immediate returns are included in the last column.

- 415 starts have an immediate return. There are 603 such ordered pairs.
- Another 130 have a longer return only.
- For 53 starts no linked target returns through required edges. Each could take all its existing lookups as prerequisites in isolation, as far as cycle detection is concerned.

Cycles containing two or more optional links can escape that test. For example, `cast_away_s1` and `throw_away_s1` are two supplied labels from the same synonym set. Each points to the other. Neither label has required edges. Activating both lookups makes a cycle.

## Joint trial

With the beer change in place, promoting all 53 other candidates at once failed. The [connections table](connections.tsv) records which candidates can reach which others by adding one candidate's lookups and following required edges. Keeping `cast_away_s1` supplied and promoting the other 52 allowed all 206,941 entries to sort with **545 English starts**. The 52 formula terminals and 31 grammar-only terminals remained fixed. The mutual reference above proves that at least one exclusion is necessary for this particular set of proposed links.

The 545 figure describes a possible word graph. The trial includes a synonym standing in for another synonym. Some lookups can be missing, incorrect or insufficient to teach the intended meaning. Accepting changes requires separate review of the prose and its inputs. Neither a globally minimal vocabulary nor semantic independence follows from successful sorting. The published coverage table continues to use 598.

## Reproduction

After the [reader build](../../reader/README.md#rebuilding), run the following from the repository root. The diagnostic uses the original snapshot and the final edit plan checked against the packed reader. It does not write to either.

```sh
python3 -B reader/loops.py work/current work/loop-check
for f in work/loop-check/*; do cmp "$f" "results/loops/${f##*/}"; done
sha256sum -c results/loops/SHA256SUMS
```
