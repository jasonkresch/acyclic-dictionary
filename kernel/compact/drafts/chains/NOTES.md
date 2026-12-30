# Chain edits

I read only the supplied ../words.tsv and ../links.tsv and my own files in this folder. No external information or earlier work was used. I traced the longest paths, split descendant weights among deepest inputs, checked candidate senses against the supplied glosses and wrote alternatives by hand. I prioritized misread senses, redundant explanations and examples. Some proposals retain the wording while correcting the senses. Ordinary grammar and numerals are implicit.

Run `python reproduce.py` here to rebuild proposals.tsv from the hand-edited draft. It checks target status, input existence, concept separation and acyclicity. Depth counts edges to the deepest input, with empty lists at zero. The original maximum and mean over 206,941 labels were 370 and 222.58. With the 201 ready proposals these were 116 and 64.33. Including all 13 review proposals gave 103 and 54.54. The added reduction depends especially on cause_s1, where the verb and noun have distinct concept IDs but share a stem.

These are alternatives for selection. Review flags indicate possible loss of nuance or debatable sense choices. Semantic checks are editorial. Other combinations need fresh graph checks. No claim of optimality is intended.
