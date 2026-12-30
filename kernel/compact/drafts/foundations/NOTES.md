# Foundations

The only external material consulted was the supplied pair of files, `../words.tsv` and `../links.tsv`. All working files are in this folder. I used local shell and Python tools. No outside dictionary, earlier proposals, Internet source, or service was consulted.

I ranked starting senses by how often their labels occur in the current inputs. I then read glosses, compared candidate senses of the same spelling and tried definitions that name the broader category, relation, or action and preserve its distinguishing conditions. I also looked for small contrasting sets, including the different senses of step, and words classified by spelling, pronunciation and meaning. Descriptive examples were sometimes omitted. I used the supplied definitions as the authority for scope, including their conventions for family relations and names.

The input column records semantic senses. Articles, connectives, ordinary pronouns, auxiliaries and inflections are grammatical scaffolding. A multiword expression may have a single label. For instance, the sense of performing in front of an audience supplies the expression “gives a performance.” Repeated spellings in a definition can denote a different sense, as with the foot movement and the distance of a step. No proposed input has the target's concept ID.

## Reproduction

The hand-edited source is `draft.txt`. Run `python freeze.py` in this directory with Python 3.9 or newer to validate and reproduce the headerless `proposals.tsv`. The local modules `inspectwords.py` and `words.py` load the two inputs and provide the lookup and reachability functions. To inspect a set of senses interactively, run `python -i words.py` and call `r('homonym homograph')`. An exclamation mark identifies a supplied input whose current dependency path reaches a base sense with the target concept ID.

Each row was checked independently for such a return path. For the ready set, the validator also follows current label links down to base senses, identifies those endpoints by concept ID and tests that the resulting dependency graph is acyclic. This does not certify combinations with other proposals or a graph formed by replacing every linked synonym with a concept ID. The review rows need a scope or graph decision before inclusion. Editorial judgments of sense fit remain manual.

The 200 proposals cover 197 concept IDs. Of these, 185 rows covering 183 concepts passed the ready checks and 15 rows remain for review.
