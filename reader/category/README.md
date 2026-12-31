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

Each JSONL submission records a label and a reason. A replacement links surface text to sense IDs. An optional link retains a lookup without making an illustration necessary. An added input is displayed separately if the prose does not name the category. The supplemental entries are appended to preserve the original numbering. Each has a definition and prerequisites. Additional examples are recorded separately. The generated `work/log.json` records the decisions and `work/plan.json` contains only accepted changes. `work/diagnostic.tsv` and `work/routes.tsv` contain the original return paths.

The packer computes exact downstream counts and depth. The independent evaluator rebuilds the DAG, propagates terminal masks, checks every prefix of the English coverage curve, and runs all 38 grammar scenarios again. Its geographical checks include every alias in the reference list. The reader test reopens the packaged file and exercises the sense selector, grammar links, examples, tree, notation, audit pages and category views at desktop and mobile widths using a DOM fixture. It checks all stored text, link spans and active edges. These tests cover structure and navigation. Semantic review remains open.

## Supplied senses in Coverage

Both readers build the expandable row from the same terminal records as **Rank all terminals**. Within each group the order is downstream reach. The mathematical group uses formulas without contextual assumptions. The other model group uses the model record’s contextual flag, which covers physical assumptions, reference frames, measurements and conventions. A sense in the grammar-only group has no lexical links or formula and its entire definition is marked as grammar. These 31 senses are distinct from the inventory of grammatical forms. [All supplied inputs](../../results/category/inputs.tsv) includes the readings, exact labels and both counts. Expanding or collapsing the row does not change the curve or add ranks to the export.

## Specific meanings and their prerequisites

[Nervous system, adoption and thrust](foundations.jsonl) gives the sense-by-sense changes. Both autonomic branches depend on the autonomic nervous system, which requires the nervous system and reaches organs through glands. The compatibility sense of *accord* concerns feelings and judgments. It has no anatomical prerequisite.

The legal sense of *adoption* establishes parentage. The family sense of *relationship* can then name blood, marriage and adoption. A connection between topics, classification by natural relations and a position in a line of descent each have their own reading. None requires legal adoption. A loved one may be a family member. That example is optional.

The figurative *thrust* describes forcing someone to accept something. Five adjectives that had shared a metaphor about thrusting a quality into attention now describe what makes someone focus on one thing before others. Each keeps its original label.

[Definition revisions](specific.jsonl) distinguish a named product from the place it comes from. For example, the word *Chianti* inside the wine definition links to the region. The wine and the region have different sense IDs. The calendar definition states the leap-year rule, with historical adoption dates in a separate context note. A date can be described in any calendar.

These are exploratory editorial changes. The content reviewers received separate copies of the published words, definitions, grammatical categories, source groups and links. They did not receive the registered predictions. The reviewers shared computing infrastructure. The results do not constitute an independent test of the registered study.

Every explicit revision must pass the solver. The evaluator also checks that none of the revised entries has a path back to itself or another member of its synonym group. It separately checks the class and region links, both calendar paths and the distinction between physical and emotional senses of *dwell* and *loosely*. Two locally acyclic sets of changes can form a cycle when combined, so the final test runs on the whole graph. Reader tests cover the links, notes and default downstream ordering.

## Writing, emotion and military senses

[Revised definitions](meanings.jsonl) distinguish writing a symbol from reproducing it and publishing a work. They also separate ordinary actions and feelings from military and clinical meanings. The three editors worked in fresh contexts with exports of the current readings and graph. They shared the computational environment. The assignments excluded study predictions. The changes are exploratory.

[Contextual readings](usage.jsonl) include a third meaning of *military service* for serving in the armed forces. The first refers to a branch and the second to a historical form of land tenure. A `relink` record changes exact sense targets in an existing reading. It preserves surface text, offsets and unrelated links. A null target is allowed only for the reviewed occurrences of grammatical *so* that had pointed to the musical syllable. These words open the grammar guide. The solver rejects missing source targets and the evaluator checks the new roles.

The evaluator checks reachability across the full graph, including synonym groups. For example, a handwritten symbol must be understandable without a publication. Ordinary fear may be accompanied by an urge to flee or fight. Those two verbs are linked in optional context. The shared reader favors ordinary senses in exact spelling searches for *attack*, *fight*, *anxiety* and *orderly*. Explicit sense labels and the order in the dropdown stay fixed.

## Whole bodies, faces and hiring

[Anatomy and work](anatomy-work.jsonl) records each change. The whole body of an organism precedes the head. The front part of a person's head defines the anatomical face. The forehead depends on the face, and the skull depends on the head. Links to those landmarks in the reverse direction are optional context. The trunk sense of *body* takes the whole body, head, neck and limbs as inputs. The spatial sense of *position* allows motion without first learning human posture.

The hiring sense requires work, payment and agreement. A single job illustrates that use. Employment as an occupation has a different scope. Renting a vehicle uses a separate sense of *hire*. The labor union takes employees as an input. The joining of parts and the state of being connected have their own senses. Chemical compounds depend on elements, atoms and bonds. The three entries for the Christian Trinity that used the labor sense of *union* now follow the wording of the existing Trinity entry and use the broader sense of *person*. The names of the three persons are linked as context.

The source stored the phrase *put something to work* as a dependency of *use* without a continuous text link. The exporter associates that one verified phrase with its existing dependency before the solver replaces the gloss. This keeps unrelated structural inputs intact. The evaluator checks that understanding *use* requires neither employment nor work.

## Person and human

[Person in everyday use](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#person_s1) means a human being. The separate [philosophical reading](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#person_s4) means an entity with a mind. Here a mind entails a first-person perspective. This is one philosophical use of the word. It makes no assumption about the species of the subject or its ability to reason. The examples explain the distinction and are optional.

[Human being](people.jsonl) combines that philosophical meaning with the biological noun *human*. The word *is* links to the copula. The ordinary meaning of *person* follows from this compound. Its philosophical meaning depends directly on *entity*, *have* and *mind*. The biological noun counts as a starting sense because its proposed input *genus Homo* leads through *family Hominidae* and *modern man* back to *human*. Readers can still follow the taxonomic links. For examples of the biological usage see the Smithsonian entries for [Homo sapiens](https://humanorigins.si.edu/evidence/human-fossils/species/homo-sapiens) and [Homo erectus](https://humanorigins.si.edu/evidence/human-fossils/species/homo-erectus).

WordNet groups the noun *human* and the compound *human being* together. [Export](export.py) gives the compound its own group because it now adds a condition. The packed format numbers groups by first appearance. Sense IDs and their order remain stable. The evaluator checks that the only path from the compound into its original group is the direct link to the biological noun. All other names retain their group memberships. Every starting label counts separately, even when several labels share one source group.

The general *piece* uses the general part of a whole. The narrower part of a human artifact would require knowledge of humans to understand a piece of knowledge. [Deem](people.jsonl) uses the formation of a judgment. The separate sense of *hold* remains a supplied input. The evaluator checks that neither physical motion nor the meaning of *hold* enters the definition of *deem*.

These are exploratory editorial decisions. The philosophical reading was requested explicitly. The source inventory contains 206,941 entries. The [additional readings](usage.jsonl) and other supplemental records bring in 13 more senses. Two add headwords, *South Sudan* and *Pamlico River*. The rest add meanings to existing spellings.

## Provenance

The base data and notices are from Princeton WordNet 3.0 and the Princeton WordNet Gloss Corpus. Rewrites and supplementary senses are project annotations. The scope, names and codes of the [geographic index](countries.tsv) draw on [mledoze/countries](https://github.com/mledoze/countries) (`countries.json` blob `ea3a00874fa0e7909ac560a81446810f56bd8e2d`). The adapted index is available under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The source database's ordinary names and codes are mapped to the reader's own sense labels. Some groups include historical aliases. Membership in a group does not confer current official status on a name.

Selected checks include the [UN M49 regions](https://unstats.un.org/unsd/methodology/m49/), the [Holy See and Vatican City distinction](https://refugeesmigrants.un.org/feature-diplomacy%C2%A0%C2%A0-conscience-%E2%80%93-%C2%A0holy%C2%A0see-%C2%A0united%C2%A0nations), [France's coasts](https://www.france.fr/en/article/geography-and-climate/), [Salvia](https://sytsma.botany.wisc.edu/pdf/Drew%202017%20Taxon.pdf), the [mint family](https://www.reed.edu/biology/courses/bio332/PlantFamily/family_info/Lamiaceae.html), [Quaker history](https://www.quaker.org.uk/history-of-quakers), the [British Library on manifestos](https://www.bl.uk/stories/blogs/posts/what-is-a-manifesto) and [PepsiCo's history of the brand](https://www.pepsico.com/newsroom/stories/2026/pepsi-history-brads-drink-iconic-american-brand).

### References for particular senses

- Cleveland Clinic describes the [autonomic nervous system](https://my.clevelandclinic.org/health/body/23273-autonomic-nervous-system) and the roles of its [sympathetic](https://my.clevelandclinic.org/health/body/23262-sympathetic-nervous-system-sns-fight-or-flight) and [parasympathetic](https://my.clevelandclinic.org/health/body/23266-parasympathetic-nervous-system-psns) branches.
- [California Courts](https://selfhelp.courts.ca.gov/adoptions) describes legal parentage and stepparent adoption. The entry leaves jurisdiction-specific procedures and inheritance rules out of the definition.
- The [US Naval Observatory](https://aa.usno.navy.mil/faq/leap_years) gives the leap-year rule and [calendar transition dates](https://aa.usno.navy.mil/data/JulianDate). The [Library of Congress](https://blogs.loc.gov/music/2010/02/happy-birthday-to-the-father-of-our-country/) discusses British adoption.
- The regional sources cover [Cognac distillation](https://www.cognac.fr/en/discover/expertise/production/), [Armagnac](https://www.armagnac.fr/infinitely-more-than-just-a-spirit), [Chianti](https://www.visittuscany.com/en/areas/chianti/), [Rioja](https://riojawine.com/en-gb/blog/geography-and-terroirs-of-rioja/) and the [Mosel](https://www.winesofgermany.com/our-regions/growing-area/72/mosel).
- [NCpedia](https://www.ncpedia.org/pamlico-indians) describes the Pamlico people. The [Metropolitan Museum of Art](https://www.metmuseum.org/exhibitions/listings/2015/kongo/exhibition-galleries) describes the Kongo region. Other references cover [Tarahumara](https://www.inali.gob.mx/sitios/clin-inali/html/l_tarahumara.html), [Arctic names and usage](https://www.uaf.edu/anlc/research-and-resources/resources/archives/inuit_or_eskimo.php) and the [Biblical name Israel](https://bible.usccb.org/bible/genesis/32).

## Language, objects, finding and art

[Readings and definitions](language.jsonl) separate the physical object, a goal, the focus of thought or feeling, and the grammatical object. Language depends on communication and shared rules for combining meaningful units. Words depend on language. Grammar studies their formation and combination. Spoken sounds, gestures and visible symbols illustrate possible ways of communicating. An entry for the study of grammar cannot supply all the knowledge needed to read a sentence.

In the speech sense of *lisp*, the spelling *s* names a letter and *th* a digraph. The sound is identified by the surrounding text and the example. The definition describes the interdental reading in the source. Shape descriptions also use the letter S. Time measurements still use the physical second, including inside the model of light. No definition uses the time abbreviation or weekday abbreviation as a letter or digraph.

[Find in context](find-readings.jsonl) assigns explicit targets to occurrences of *find*, *finding*, *finds* and *found*. These are editorial choices. Presence, location after searching, personal evaluation, calculation and legal judgments differ. A report that something is found in a region does not tell us whether anyone was surprised. The source senses for discovering something unexpectedly and locating something after a search both use the detection sense. The reading of *come upon* adds unexpectedness. A harmful accident is a separate idea.

When changing a link would return to a synonym, the definitions use a description independent of the synonym. Examples include the alternative names of some sugars, DNA and RNA. The formula records are unchanged. Examples of products, materials and places appear in [linked context](examples.json). Art as a practice precedes the collective sense, which precedes a single work. Making an artificial object requires no knowledge of fine art.

## Counting grammar entries

Both coverage pages take their counts from the evaluated text. A form is the lowercased surface span with grammar tag 3. The spelling filter takes runs of English letters with optional internal hyphens or apostrophes and allows a final apostrophe. It counts case variants together and keeps inflections separate. Names and abbreviations can pass this test. The suggested role filter uses the existing categories for connectives, quantification, articles, reference, clauses, auxiliaries, relations and degree. The two filters can be combined with search. These descriptive counts have no weight in the rankings. The tests compare the spelling count to the live directory and the standalone table.
