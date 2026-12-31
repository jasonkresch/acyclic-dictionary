# Category review and reproduction

The starting point is the [published reader at 96c96d1](https://github.com/jasonkresch/acyclic-dictionary/tree/96c96d111985a1cb1d8df70cce9c3b854f5e3d69). The SHA-256 of the frozen dictionary is `3e120d0e6cd55cb0ecd1da57df88d33bdd7e76e3a35198a8f76dfac68f0dd84c`. Keep the bytes intact, including the final newline.

## Reproduce the evaluation

Use a clean evaluation checkout with Node 24, Python 3.12 and sufficient memory for the whole reader. These commands replace the generated HTML and evaluation tables in that checkout. They do not publish anything.

```sh
mkdir -p work
base=96c96d111985a1cb1d8df70cce9c3b854f5e3d69
git show "$base:dictionary/Acyclic-Dictionary-Shared.html" > work/source.html
git show "$base:dictionary/Acyclic-Dictionary-Shared-Coverage.html" > work/table.html
sh reader/category/build.sh
```

The first step verifies the input digest and reconstructs the displayed words, links, examples, depths and rankings. The diagnostic pass traces every proposed input back to its starting sense if it can. The solver applies each submitted edit to the original indexed inventory. It restores full glosses only when all lexical terms have readings, and checks for a path back to the sense or a sibling in its source synonym group. It processes candidates in the frozen reach order. This greedy process may miss other combinations. It neither proves a minimum nor repairs every pre-existing synonym conflict.

Each JSONL submission records a label and a reason. A replacement links surface text to sense IDs. An optional link retains a lookup without making an illustration necessary. An added input is displayed separately if the prose does not name the category. Three supplemental entries are appended to preserve the original numbering. Additional examples are recorded separately. The generated `work/log.json` records the decisions and `work/plan.json` contains only accepted changes. `work/diagnostic.tsv` and `work/routes.tsv` contain the original return paths.

The packer computes exact downstream counts and depth. The independent evaluator rebuilds the DAG, propagates terminal masks, checks every prefix of the English coverage curve, and runs all 38 grammar scenarios again. Its geographical checks include every alias in the reference list. The reader test reopens the packaged file and exercises the sense selector, grammar links, examples, tree, notation, audit pages and category views at desktop and mobile widths using a DOM fixture. It checks all stored text, link spans and active edges. These tests cover structure and navigation. Semantic review remains open.

## Provenance

The base data and notices are from Princeton WordNet 3.0 and the Princeton WordNet Gloss Corpus. Rewrites and the three modern entries are project annotations. The scope, names and codes of the [geographic index](countries.tsv) draw on [mledoze/countries](https://github.com/mledoze/countries) (`countries.json` blob `ea3a00874fa0e7909ac560a81446810f56bd8e2d`). The adapted index is available under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The source database's ordinary names and codes are mapped to the reader's own sense labels. Some groups include historical aliases. Membership in a group does not confer current official status on a name.

Selected checks include the [UN M49 regions](https://unstats.un.org/unsd/methodology/m49/), the [Holy See and Vatican City distinction](https://refugeesmigrants.un.org/feature-diplomacy%C2%A0%C2%A0-conscience-%E2%80%93-%C2%A0holy%C2%A0see-%C2%A0united%C2%A0nations), [France's coasts](https://www.france.fr/en/article/geography-and-climate/), [Salvia](https://sytsma.botany.wisc.edu/pdf/Drew%202017%20Taxon.pdf), the [mint family](https://www.reed.edu/biology/courses/bio332/PlantFamily/family_info/Lamiaceae.html), [Quaker history](https://www.quaker.org.uk/history-of-quakers), the [British Library on manifestos](https://www.bl.uk/stories/blogs/posts/what-is-a-manifesto) and [PepsiCo's history of the brand](https://www.pepsico.com/newsroom/stories/2026/pepsi-history-brads-drink-iconic-american-brand).
