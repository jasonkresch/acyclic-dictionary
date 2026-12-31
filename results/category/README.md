# Dictionary coverage

[Open the reader](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html) · [Interactive coverage](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#coverage) · [Countries and continents](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-countries)

The dictionary has 206,953 senses and 1,140,899 prerequisite links. The graph is acyclic. The 112 English starting senses, 52 mathematical or physical model inputs and 31 grammar-only inputs give 195 terminal senses.

| Fraction covered | English starts required in reach order |
|---|---:|
| 50% | 112 |
| 90% | 112 |
| 95% | 112 |
| 99% | 112 |
| 100% | 112 |

Coverage counts the supplied senses. The 83 model and grammar inputs support 1,441 senses, including themselves. Each row adds one English sense. All the required inputs of a definition must be available recursively. Examples and optional lookup links do not count. The mean longest path is 325.45 edges. The maximum is 528.

The starting labels belong to 109 WordNet synonym groups. The graph keeps distinct names for individual meanings, even for synonyms such as *human* and *human being*. In reach order the first 111 English inputs cover 96,037 senses (46.41%). The last input, `human_s1`, is a prerequisite for 110,915 other senses. A single ambiguous link can explain a large portion of that reach. The ranking measures the structure of these definitions. It does not prescribe an order for learning English.

## Explore the data

- [English starts](starts.tsv) lists every starting sense and its reading, direct users and total downstream reach.
- [Coverage](coverage.tsv) gives the cumulative total for every prefix of the ranking.
- [Grammar sensitivity](grammar.tsv) tests 38 ways of supplying the grammar-only senses.
- [Geographic index](../../reader/category/countries.tsv) associates 195 countries and seven continents with their senses. All mapped country labels, including aliases, require `country_s1`. Each continent requires `continent_s1`. Historical names and other meanings of the same spelling require care.
- [Summary](summary.json) gives totals and the immediate inputs of selected entries. [Reproduction and data credits](../../reader/category/) describe the method.

A starting sense is an unresolved input under these definitions. Neither the graph nor its rankings establish a minimum vocabulary. WordNet contains ambiguous groupings, and some definitions are approximate. Dates, grammar, names and models carry information beyond the number of starting senses.

The distribution SHA-256 is `0727c69f348c34876eda8d9b1dbfa99008728115b0a3724caedf4cff14e9adcb`.
