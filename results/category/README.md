# Dictionary coverage

[Open the reader](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html) · [Interactive coverage](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#coverage) · [Countries and continents](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-countries)

The dictionary has 206,944 sense labels and 1,140,164 prerequisite links. The graph is acyclic. The 208 English starting senses, 52 mathematical or physical model inputs and 31 grammar-only inputs give 291 terminal senses.

| Fraction covered | English starts required in reach order |
|---|---:|
| 50% | 178 |
| 90% | 189 |
| 95% | 191 |
| 99% | 195 |
| 100% | 208 |

Coverage includes supplied senses. At rank zero the 83 model and grammar inputs support 1,441 senses, including themselves. At rank 200 the total is 206,928 senses (99.9923%). Each required dependency must be available recursively. Examples and optional lookups do not count. The average longest path is 362.20 edges and the maximum is 552.

## Explore the data

- [English starts](starts.tsv) lists every starting sense and its reading, direct users and total downstream reach.
- [Coverage](coverage.tsv) gives the cumulative total for every prefix of the ranking.
- [Grammar sensitivity](grammar.tsv) tests 38 ways of supplying the grammar-only senses.
- [Geographic index](../../reader/category/countries.tsv) associates 195 countries and seven continents with their senses. All mapped country labels, including aliases, require `country_s1`. Each continent requires `continent_s1`. Historical names and other meanings of the same spelling require care.
- [Summary](summary.json) gives totals and the immediate inputs of selected entries. [Reproduction and data credits](../../reader/category/) describe the method.

A starting sense is an unresolved input under these definitions. Neither the graph nor its rankings establish a minimum vocabulary. WordNet contains ambiguous groupings, and some definitions are approximate. Dates, grammar, names and models carry information beyond the number of starting senses.

The distribution SHA-256 is `1474f615e6f516b6bc079cfc58d104f18168a9d1c306f00d4063ae3397515a01`.
