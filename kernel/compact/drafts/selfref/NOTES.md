# Noun self-references

The only source data were ../words.tsv and ../links.tsv. I selected noun bases whose gloss dependencies contain their own label. Of 386 such entries, 325 have proposals. I marked 217 ready and 108 review. These are editorial judgments. No model edits, forecasts, or outside sources were used.

I examined other senses, split compounds where appropriate, and used relative clauses or pronouns to refer to an already identified subject. Some glosses keep the surface wording and change the sense assignment. I used the supplied gloss links for unchanged content, including their conventions for numbers and function words. The checks require a nonempty list of known labels with no input in the target concept. They do not guarantee that every original sense assignment is correct or that longer cycles are absent.

Review entries include weaker sense matches, places and peoples identified by shared names, inferences from reciprocal entries, and classifications where alternate names share the target concept. The source glosses were not fact-checked. I left unresolved cases without proposals when the description did not support a useful replacement.

The local Python helpers scan.py and sense.py produced inspection lists. compose.py contains the individual editorial choices and validation and writes the headerless proposals.tsv.
