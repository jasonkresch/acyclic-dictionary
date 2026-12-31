# Grammar in context

[Download Usage.html](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/grammar-senses/grammar/assignment/results/Usage.html) · [Learn from 137 English meanings](results/cues/Course.md) · [Compare the tentative course](results/proposed/Course.md) · [Counts by word](results/forms.tsv)

**Which meaning does a word have here?** This study examines every tagged use of 163 selected spellings in 119,300 stored definitions. A shared definition counts once. The [inventory](../senses.tsv) has 703 grammatical readings. Choosing the right one in a sentence remains the main difficulty.

Open the downloaded HTML locally with a current browser. Try *present moment*, choose *of* or enter a sense ID such as *april_s1*. Select a word in the definition to see its proposed reading, example and alternatives. Selecting another reading filters the examples. The dictionary links open online. All usage data are available offline.

## Coverage

| Treatment | Occurrences |
|---|---:|
| Contextual rule or previously recognized cue | 221,216 |
| Editorial reading | 1,096 |
| Tentative reading | 250,147 |
| Part of a larger phrase | 97 |
| Possible missing individual reading | 10 |
| Word mentioned by name | 111 |
| Symbol | 4 |
| Other uses or source errors | 7 |
| **All uses of the selected spellings** | **472,688** |

**472,459 uses (99.95%) have an individual candidate from the existing inventory.** In the archived pass, 188,825 uses (39.95%) had candidates. The new pass permits more tentative answers. The two percentages measure assignment coverage and cannot establish accuracy. The more selective policy accepts only the first two rows, or 222,312 uses (47.03%). Across 112,528 definitions containing these spellings, 112,322 have a proposed reading for every listed use.

The [229 exceptions](results/unassigned.tsv) deserve individual treatment. In a definition of *definite article*, the quoted word *the* is an example of a spelling. The capital *I* of an equation is a symbol. Six instances of *provided* function as a lexical verb. The archived entry for *celebrate* contains the malformed wording “during of holidays or rites.”

The [supplement](supplement.tsv) offers a reading and example for each of the 107 phrase and missing-sense cases. Four possible new word readings cover *on* as an axis of rotation, *in* as orientation, *to* introducing a standalone infinitive and *for* marking the object of attraction. Another 35 readings treat larger expressions as units. Even *in favor of* has several uses. Supporting a proposal, choosing one option over another, giving preferential treatment and ruling for a party in court differ. These are candidates for further study. They have no tested dependency analyses and are withheld from the course calculations.

The original source contains a further **19,013 tags** outside these 163 spellings. Its categories include 16,181 number tags, 263 notation tags and 2,569 other tags for review. The reader displays these too. Some number tags such as *one* may have a grammatical use. All these tags remain outside the measured vocabulary.

## How often did the proposed reading fit?

Before comparing results, we selected 300 uses from the listed population by a deterministic hash of record and character offset. Two separate model contexts each read half the examples. Another independent context read all 300. The reviewers saw the definitions and inventory without seeing the software's choices or one another's labels. The first review allowed one plausible alternative. The second chose a single preferred sense.

| Sample before further edits | Uses | First choice matched | First or alternate matched | Second reviewer matched |
|---|---:|---:|---:|---:|
| Contextual cues | 154 | 143 (92.9%) | 148 | 144 |
| Tentative readings | 146 | 95 (65.1%) | 110 | 92 |
| **All** | **300** | **238 (79.3%)** | **258 (86.0%)** | **236 (78.7%)** |

The reviewers chose the same named reading on 285 uses and both withheld an individual reading on two more. Of the 169 previously unresolved uses in this sample, 114 matched the first reviewer's primary choice. The automatic rules still confuse membership with composition and location with activity. In *an order of Eutheria*, both reviewers chose membership. The archived link implied that the named group was made up of Eutheria.

[Inspect all 300 decisions](results/sample.tsv) · [Agreement by group](results/agreement.tsv)

These figures apply to the initial proposals. The final edition incorporates the 287 agreements after measurement. Three additional contexts read 750 tentative uses in early prerequisites, excluding the sample. They selected 577 readings for the course, left 144 tentative and identified 29 phrase or inventory issues. Their final labels changed or withheld 279 of the 750 proposals. No second score on these same examples is claimed. Model agreement can reflect shared errors. Human validation and another unseen sample are still needed.

## What the learner must bring

The course must cover the original 93 ordinary starting meanings and all 703 grammar readings. A definition is excluded if any of its active grammar tags is unresolved under that policy. Only the 796 targets can be bought as English starting meanings. Both policies additionally supply **32 mathematical and 20 physical or conventional inputs**.

| Allowed readings | Ordinary starts | Grammar starts | English total | Total with models |
|---|---:|---:|---:|---:|
| [Cues and editorial readings](results/cues/Course.md) | 90 | 47 | **137** | 189 |
| [Also allow tentative readings](results/proposed/Course.md) | 85 | 29 | **114** | 166 |

The earlier [course](../kernel/README.md) required 157 English meanings. The revised main course teaches 656 of the 703 grammatical meanings and three of the ordinary starts through earlier concepts. Every prerequisite has a strictly lower level. A matching number of disjoint groups requiring a starting member certifies each minimum for the specified rules. A valid order alone cannot prove semantic sufficiency. The proposals still rely on context, symbolic interpretation and the ability to combine concepts.

The separate full-dictionary calculation allows open uses to remain assumptions. On the 207,657-node graph it uses 47 or 49 English starts respectively. Adding tentative links can introduce cycles and increase this count. Only 1,892 or 2,390 nodes respectively have no unresolved tag on the selected paths. This is why we report the stricter course separately. Neither result demonstrates reconstruction of all English from the listed inputs.

## Reproduction and evidence

The [source freeze](https://github.com/jasonkresch/acyclic-dictionary/commit/d9cd99ca60942710e15cd4c2984af240dec4a2d9) records the occurrence rules and independent ratings before comparing them. The coordinator had run development checks, counted coverage, selected priority contexts and reviewed examples. The score script subsequently needed its imports reordered to pick up the local sampler. The score calculation stayed fixed. The [later edits](edits.tsv) and supplement are separate from the initial measurement. Builders worked in fresh model contexts without the prediction register. The shared workspace did not enforce isolation. This is an exploratory study.

Use Python 3.11 or later with SciPy, Node 20 or later and a Unix shell. Run the following from this directory using an absolute path for the temporary directory.

```sh
sh run.sh "$(mktemp -d)"
```

The script checks the input hashes, replays the original reader, measures the pre-edit assignments, applies the editorial decisions and repeats both graph tests. The [solver](../kernel/combined.py) and [verification method](../kernel/METHOD.md) use the same original alternatives in both conditions. The temporary directory holds the full teaching orders. The offline test checks the decoded text offsets, all sense targets, counts and simulated navigation in Node. It does not test browser layout.

- [Final occurrence ledger](results/assignments.tsv.gz) · [Rule counts](results/reasons.tsv) · [Totals](results/summary.json)
- [Priority examples](priority.tsv) · [Exceptional uses](exceptions.tsv) · [Proposals for the inventory](supplement.tsv)
- [Main course order](results/cues/strict.tsv) · [Main lower bound](results/cues/strict.json) · [Full graph counts](results/cues/counts.json)
- [Tentative order](results/proposed/strict.tsv) · [Tentative lower bound](results/proposed/strict.json) · [Full graph counts](results/proposed/counts.json)
- [Princeton WordNet notices](../results/NOTICE.txt)
