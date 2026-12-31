# Dictionary coverage

[Open the reader](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html) · [Interactive coverage](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#coverage) · [Countries and continents](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-countries)

The dictionary has 206,954 senses and 1,140,836 prerequisite links. The graph is acyclic. Its 176 terminal senses consist of 93 English starting senses and 83 inputs supplied at rank zero.

## What rank zero includes

Expand **83 model & grammar inputs** in [Coverage](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#coverage) to inspect the 32 mathematical senses, 20 meanings that also use physical models or conventions, and 31 senses whose definitions contain only words marked as grammar. Each link opens the exact meaning. The numbers beside them count other senses that depend on that input. These sets overlap.

The 83 supplied inputs unlock 1,358 additional definitions for a total of 1,441 senses. Choose **Rank all terminals** to see what happens when the starting count includes every one of those inputs. Rank zero then covers zero senses.

### Grammar in definitions

Every coverage rank assumes the reader can interpret grammar. The 31 grammar-only senses are dictionary entries with no lexical inputs or formula. The [grammar directory](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-grammar) lists the text tagged as grammar throughout the definitions. Its 2,489 distinct entries include 719 spellings made entirely of letters and 56 containing hyphens or apostrophes. The remaining entries include numerals, symbols and multiword expressions. Of the 775 word forms, 163 have a suggested grammatical role in the directory. A single spelling can have multiple uses. These counts do not measure the minimum number of rules a learner would need.

## English starts in order of downstream reach

| English starts | Senses covered | Fraction covered |
|---:|---:|---:|
| 0 | 1,441 | 0.70% |
| 10 | 1,838 | 0.89% |
| 30 | 2,331 | 1.13% |
| 50 | 5,499 | 2.66% |
| 70 | 8,834 | 4.27% |
| 80 | 11,978 | 5.79% |
| 90 | 53,827 | 26.01% |
| 91 | 57,061 | 27.57% |
| 92 | 64,978 | 31.40% |
| 93 | 206,954 | 100.00% |

The 50%, 90%, 95% and 99% thresholds all occur at rank 93. The last sense, [offspring](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#offspring_s1), has 141,975 downstream senses. Every prerequisite must be available recursively. Examples and optional lookups do not count. The mean longest path is 306.40 edges and the maximum is 511.

The English starting senses belong to 92 WordNet synonym groups. Each sense counts separately, including *knowledge* and *cognition*. The ranking measures the structure of these definitions. It does not prescribe an order for learning English.

## Explore the data

- [Rank zero inputs](inputs.tsv) lists the 83 senses with their groups, spellings, sense IDs, counts and definitions.
- [English starts](starts.tsv) lists every starting sense and its reading, direct users and total downstream reach.
- [Coverage](coverage.tsv) gives the cumulative total for every prefix of the ranking.
- [Grammar sensitivity](grammar.tsv) tests 38 ways of supplying the grammar-only senses.
- [Geographic index](../../reader/category/countries.tsv) associates 195 countries and seven continents with their senses. All mapped country labels, including aliases, require `country_s1`. Each continent requires `continent_s1`. Historical names and other meanings of the same spelling require care.
- [Summary](summary.json) gives totals and the immediate inputs of selected entries. [Reproduction and data credits](../../reader/category/) describe the method.

A starting sense is an unresolved input under these definitions. Neither the graph nor its rankings establish a minimum vocabulary. WordNet contains ambiguous groupings, and some definitions are approximate. Dates, grammar, names and models carry information beyond the number of starting senses.

The distribution SHA-256 is `9ab3df866421d74a813da9a43068c7f5ab4a25f8101536c9d2af00fd820945a0`.
