# Dictionary coverage

[Open the reader](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html) · [Interactive coverage](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#coverage) · [Countries and continents](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-countries)

The dictionary has 206,954 senses and 1,140,892 prerequisite links. The graph is acyclic. Its 185 terminal senses consist of 102 English starting senses and 83 inputs supplied at rank zero.

## What rank zero includes

Expand **83 model & grammar inputs** in [Coverage](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#coverage) to inspect the 32 mathematical senses, 20 meanings that also use physical models or conventions, and 31 senses whose definitions contain only words marked as grammar. Each link opens the exact meaning. The numbers beside them count other senses that depend on that input. These sets overlap.

The 83 supplied inputs unlock 1,358 additional definitions for a total of 1,441 senses. Choose **Rank all terminals** to see what happens when the starting count includes every one of those inputs. Rank zero then covers zero senses.

## English starts in order of downstream reach

| English starts | Senses covered | Fraction covered |
|---:|---:|---:|
| 0 | 1,441 | 0.70% |
| 100 | 55,119 | 26.63% |
| 101 | 64,916 | 31.37% |
| 102 | 206,954 | 100% |

The 50%, 90%, 95% and 99% thresholds all occur at rank 102. The last sense, [offspring](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#offspring_s1), has 142,037 downstream senses. Every prerequisite must be available recursively. Examples and optional lookups do not count. The mean longest path is 325.68 edges and the maximum is 532.

The English starting senses belong to 101 WordNet synonym groups. Each sense counts separately, including *knowledge* and *cognition*. The ranking measures the structure of these definitions. It does not prescribe an order for learning English.

## Explore the data

- [Rank zero inputs](inputs.tsv) lists the 83 senses with their groups, spellings, sense IDs, counts and definitions.
- [English starts](starts.tsv) lists every starting sense and its reading, direct users and total downstream reach.
- [Coverage](coverage.tsv) gives the cumulative total for every prefix of the ranking.
- [Grammar sensitivity](grammar.tsv) tests 38 ways of supplying the grammar-only senses.
- [Geographic index](../../reader/category/countries.tsv) associates 195 countries and seven continents with their senses. All mapped country labels, including aliases, require `country_s1`. Each continent requires `continent_s1`. Historical names and other meanings of the same spelling require care.
- [Summary](summary.json) gives totals and the immediate inputs of selected entries. [Reproduction and data credits](../../reader/category/) describe the method.

A starting sense is an unresolved input under these definitions. Neither the graph nor its rankings establish a minimum vocabulary. WordNet contains ambiguous groupings, and some definitions are approximate. Dates, grammar, names and models carry information beyond the number of starting senses.

The distribution SHA-256 is `f8f061c9593e26540299cbcc0475d41285b7d0dd13f3058fea1715a8021fcbb6`.
