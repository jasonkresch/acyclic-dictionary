# Dictionary coverage

[Open the reader](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html) · [Interactive coverage](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#coverage) · [Countries and continents](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-countries)

The dictionary has 206,952 senses and 1,140,896 prerequisite links. The graph is acyclic. The 119 English starting senses, 52 mathematical or physical model inputs and 31 grammar-only inputs give 202 terminal senses.

| Fraction covered | English starts required in reach order |
|---|---:|
| 50% | 118 |
| 90% | 119 |
| 95% | 119 |
| 99% | 119 |
| 100% | 119 |

Coverage counts the supplied senses. The 83 model and grammar inputs support 1,441 senses, including themselves. Each row adds one English sense. All the required inputs of a definition must be available recursively. Examples and optional lookup links do not count. The mean longest path is 357.75 edges. The maximum is 568.

The starting labels belong to 116 WordNet synonym groups. The graph keeps distinct names for individual meanings, even for synonyms such as *human* and *human being*. In this order the first 118 English inputs cover 118,245 senses (57.14%). The final jump measures how many paths still converge on one input. A single ambiguous link can explain a large portion of that reach. The ranking measures the structure of these definitions. It does not prescribe an order for learning English.

## Explore the data

- [English starts](starts.tsv) lists every starting sense and its reading, direct users and total downstream reach.
- [Coverage](coverage.tsv) gives the cumulative total for every prefix of the ranking.
- [Grammar sensitivity](grammar.tsv) tests 38 ways of supplying the grammar-only senses.
- [Geographic index](../../reader/category/countries.tsv) associates 195 countries and seven continents with their senses. All mapped country labels, including aliases, require `country_s1`. Each continent requires `continent_s1`. Historical names and other meanings of the same spelling require care.
- [Summary](summary.json) gives totals and the immediate inputs of selected entries. [Reproduction and data credits](../../reader/category/) describe the method.

A starting sense is an unresolved input under these definitions. Neither the graph nor its rankings establish a minimum vocabulary. WordNet contains ambiguous groupings, and some definitions are approximate. Dates, grammar, names and models carry information beyond the number of starting senses.

The distribution SHA-256 is `ffbad800246404f78deb99f93659b7f655282cb217dd11a849b382271cc12301`.
