# Learning grammar by meaning

**[Explore grammar in context](assignment/README.md)** for the latest usage study, independently reviewed examples and the revised 137-start course.

**[Explore the joint English kernel](kernel/README.md)** to see the results when the ordinary starting set can change too. The study below holds those 93 meanings fixed.

What must a reader know in advance to learn the other uses of a word? Each proposed reading has a stable ID, a definition, an example and one or more possible routes from earlier meanings. We keep the original dictionary intact. This branch explores the meanings of grammar words. Sentence order is a separate question.

**[Browse by meaning](results/Guide.md)** · **[Starting senses](results/Guide.md#starting-meanings)** · **[Download the offline reader](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/grammar-senses/grammar/results/Grammar.html)**

To explore offline, save `Grammar.html` and open it in a browser. Search for *to* and use the menu under the headword to compare *to the bridge*, *to Jo* and *to leave*. Switch between assumptions to see when the prerequisites change. Clicking a dashed link opens the corresponding sense in the online dictionary. The expandable ordinary meanings are also available offline.

## Starting with a meaning

The 163 spellings have **703 proposed readings**, 350 with alternative analyses. **144 spellings** have more than one reading. The inventory includes possibilities that were never assigned to a particular dictionary occurrence. We keep these visible for inspection.

- [Some](results/Guide.md#some_g1) supplies the idea of at least one. Given [negation](results/Guide.md#not_g1), we can teach [no](results/Guide.md#no_g1) by denying even one qualifying instance. [Every](results/Guide.md#every_g1) then excludes a counterexample. “Every cup is clean” means “There is no cup that is not clean.”
- [To](results/Guide.md#to_g1) has 16 readings. The selected order supplies destination (“walk to the bridge”), event complement (“hope to leave”) and resulting state (“turn to ice”) at the start. The recipient in “Give the book to Jo” uses [recipient](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#recipient_s1). The purpose in “I stopped to rest” uses [purpose](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#purpose_s1).
- [Who](results/Guide.md#who_g1) illustrates a cycle through the ordinary dictionary. The proposed explanation of the restrictive reading uses the ordinary human sense of [person](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#person_s1). Its definition is “a human being.” A [human being](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#human_being_s1) is “a person who is a human.” The latter *person* means an entity with a mind, but *who* returns to the grammar sense being explained. The chosen order supplies that use of *who* before the two ordinary entries.

## Results

The two cost columns represent separate experiments. One charges for each meaning a learner must know at the outset. The other gives the learner **every listed use** of a spelling for the price of one. The latter favors polysemous words. See [the method](METHOD.md) for the assumptions.

| What the learner can use | Starting senses | Starting spellings if all uses come together |
|---|---:|---:|
| Only grammar meanings | 364 | 114 |
| All ordinary meanings already understood | 1 | 1 |
| **Follow ordinary definitions and proposed readings** | **49** | **32** |
| Require every candidate at undecided uses of listed words | 153 | 49 |

The primary solution supplies **49 meanings across 35 spellings** and derives 654 more grammar meanings. The separately optimized 32-spelling solution grants every sense of each selected spelling. It gives the learner 218 meanings on day one. In the main sense solution, 27 starts have no available analysis avoiding their own sense. The remaining 22 break cycles involving more than one sense. All eight minima were checked independently. In each case the accompanying certificate also identifies as many disjoint groups requiring a seed as the solution pays for.

In the second row the single input is the support use of [do](results/Guide.md#do_g1). Its interrogative or negative environment supplies the content. The result depends on granting the ordinary vocabulary, which already encodes concepts such as condition, obligation and identity.

The main graph has 207,657 nodes and 1,450,117 links after selecting alternatives. Every link goes to a lower level. There are 145 pre-existing English and model inputs in addition to the 49 grammar starts. The total of 194 leaves open uses uncharged. It cannot serve as a self-contained vocabulary size.

These numbers measure a finite set of proposed analyses. A route can name a related concept yet omit a distinction the learner still needs. A mathematical minimum for this graph does not establish a minimum for English or a complete course for a learner with no prior knowledge.

## How much text has a reading?

Across 119,300 stored definitions there are 491,701 tagged occurrences. Shared definitions count once. Of these, 472,688 belong to the 163 selected spellings. Of those, **188,825 (39.95%)** have a proposed sense, including 184,559 contextual matches and 4,266 matches by sole listed reading. Another 283,863 remain ambiguous. The other 19,013 tags fall outside this inventory. In total, 372 proposed readings have at least one match. The remaining 331 have illustrative examples, with no assigned dictionary use so far.

A demanding diagnostic follows every dependency and flags any undecided or unlisted tag along the way. Under the chosen order, **1,236 of 206,954 ordinary entries** have no such gap, including supplied inputs. This is sensitive to long paths and to the chosen explanations. It does not test whether the reader understands the definitions. The gap between graph closure and complete annotation is the central limitation of this experiment.

The largest unresolved groups are *the* (51,128), *of* (40,375), *or* (36,974) and *a* (33,066). The next useful checks are recurring phrases, transitions between grammatical and ordinary meanings, and return paths through common definitions.

[Spelling counts](results/spellings.tsv) · [Examples from definitions](results/examples.tsv) · [Occurrence ledger](results/occurrences.tsv.gz) · [Sample review](review.md)

## Inspect and reproduce

- [Proposed readings](senses.tsv) preserve all proposed routes, including circular ones. Each example illustrates a meaning.
- [Teaching order](results/teaching-order.tsv) lists every selected route and the individual readings charged to the learner under each assumption.
- [Witnesses](results/witnesses.json) include both sets of starts, lexical inputs, circular components, return paths and lower-bound checks. [Summary](results/summary.json) gives counts and the digest of the uncompressed occurrence ledger.
- [Method](METHOD.md) documents the comparison, shared-workspace limitation and independent verification. The [source snapshot](https://github.com/jasonkresch/acyclic-dictionary/commit/f919559feebb40521e5ffe67e11d80803ee652e7) precedes the full measurement.
- [Notices](results/NOTICE.txt) include Princeton WordNet, the Princeton WordNet Gloss Corpus and upstream credits. The additional grammar readings and suggested links belong to this independent project.

Run these commands from the repository root using Node 20 or newer and Python 3.11 or newer. The main build requires no downloaded models or third-party packages. Allow several GB of memory for the offline reader. The final two commands are optional and use SciPy and Playwright with Chromium, respectively.

```sh
cd grammar
sha256sum -c INPUTS.sha256
scratch=$(mktemp -d)
sh run.sh "$scratch"
node test_reader.cjs
python3 check_minima.py "$scratch"
python3 browser_check.py results/Grammar.html
```

The scratch directory contains the projected alternatives for every scenario, original labels and offsets, a plain TSV copy of the ledger and the deterministic sample. The uncompressed ledger is the comparison target across gzip versions. The sample judgments are editorial and remain separate from regenerated output.
