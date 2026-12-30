# Reciprocal links

I used only the supplied words.tsv and links.tsv in the parent directory as dictionary data. I looked for base senses whose gloss pointed to an entry that used the target as an active input. I considered the 244 verbs, adjectives, and adverbs in order of increasing counts of direct uses in links.tsv.

I wrote or shortened definitions by hand and checked the intended senses in words.tsv. Where the wording already worked with a better sense, I kept it. Input labels identify content words or phrases. Grammatical auxiliaries, pronouns, determiners, and prepositions generally have no separate label.

I used local Python helpers to look up senses, expand shorthand sense numbers, check labels, and follow the supplied links. I excluded candidates if an input or any of its active dependencies had the target's concept ID. I repeated the check with these proposals considered together. No model or input file was edited. The checks cover the listed sense links only.

The frozen file contains 135 proposals, including 69 verbs, 57 adjectives, and 9 adverbs. Of these, 104 are ready and 31 are for review. Review entries may narrow a use, omit a nuance, or rely on a specialist interpretation. The labels reflect editorial judgment. No external sources or predictions were used.
