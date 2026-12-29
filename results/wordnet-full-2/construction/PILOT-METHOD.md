# English dictionary pilot · first release

The pilot contains 20,000 target spellings and all 59,466 WordNet senses indexed under those spellings. Their source definitions bring in another 14,994 lexical senses. The graph has 74,460 entries. A learner following the indicated order assumes 3,756 starting meanings. The original gloss remains visible for each one.

Of the 74,460 entries, 74,378 have all lexical references accounted for under the conventions below. This includes the starting meanings. Eight entries have an unresolved expression, and another 74 depend on one of them. Among target headwords, 19,952 have every indexed sense covered. The other 48 remain in the dictionary. The usable subgraph of complete entries is closed under its operative prerequisites.

**A complete entry can still contain a mistaken reading.** This pilot tests a way to organize definitions. It includes automatic judgments, old terminology, proper names and potentially objectionable source language. There has been no comprehensive human semantic review.

## Reading the files

- **readings.txt** lists lexical entries in order. Each shows the untouched source gloss, then the definition with each reading marked inline, then its operative prerequisites. A supplied meaning has a source reading for inspection only. The markers m and a mean a single manual or automatic source assignment. The marker i means a provisional inference, x means a mixture of assignments, g indicates a grammatical convention and ? flags a gap. Matching @ group marks identify one expression, including separated parts.
- **starts.tsv** lists the complete set of supplied meanings. **read_order.tsv** gives the order, dependency depth and prerequisite labels. **gaps.tsv** supplies direct spans and one route to a gap for each affected entry. Follow the next identifier until reaching a direct span. All alternative routes are recoverable from the dependency list.
- **entries.jsonl** contains one UTF-8 JSON object per lexical sense in the same order. The id, label and key fields refer to the lexical sense. The synset identifies its source concept. Source location is a WordNet file and byte offset. The number field is the original WordNet rank within a part of speech. The rank field is the selected headword rank, or null for supporting entries.
- **registry.tsv** maps all 206,941 indexed sense keys, including exclusions, to IDs, labels and source spellings. Status records target or support selection, or exclusion. The suffix form means outside the alphabetic spelling rule, unranked means absent from the frequency table and cutoff means below the top 20,000. **targets.tsv** gives all selected spellings in rank order. TSV files use literal tabs, LF line endings and no CSV quoting.
- **grammar.tsv** lists grammatical codes, source forms, tags and conventions. **stats.json** counts tokens each time a lexical entry is printed. Synonyms that share a gloss therefore repeat the same annotation. The number of distinct source synsets used is 54,137.
- **decisions.jsonl** records provisional and final cycle decisions. **rounds.json** records the number of cyclic components, cyclic senses and proposed cuts per pass. **verification.json** and **reading_check.json** separate structural tests from an estimate of how well the heuristic recovers known readings.

## Selection and identity

The three upstream editions and notices are identified in NOTICE.md. The WordNet archive and Gloss Disambiguation Project archive and readme were supplied from wordnetcode.princeton.edu. The fourth input was the wordfreq wheel. All four are pinned by filename and SHA-256 in inputs.sha256.

Rank lowercase WordNet index lemmas matching the ASCII letters a through z by the English large frequency table's ascending centibel bin, then by spelling. Take the first 20,000 of 56,560 eligible spellings. No domain or part of speech filter was applied. Word frequency ranks spellings, so an abbreviation, name or rare sense may be indexed under a very common spelling. WordNet covers content words and omits many familiar grammatical uses. Common function words may therefore have only unrelated lexical senses in the target list. Frequency was not used to choose starting meanings.

IDs are 80-bit BLAKE2b digests of the release namespace and WordNet sense key, checked for uniqueness. The frozen registry assigns labels across noun, verb, adjective and adverb, in that order, using WordNet sense number then key. Satellite adjectives share the adjective sequence. Spaces in labels are underscores. For any future expansion, carry the registry forward unchanged, append fresh numbers and retain tombstones. Only a shared WordNet synset warrants a shared concept in this release. All lexical keys stay separate even within a concept.

## Source readings

The exact original dictionary gloss, excluding record padding, is gloss. The field definition contains the source prefix before illustrative examples, retaining usage and domain notes. Examples are unlinked quotations extracted for display. Source quotation and boundary irregularities can affect this field. Always use gloss for the authoritative wording. Quoted usages following an example can fall outside the token stream. No example is a prerequisite.

Each definition token has text and zero-based, end-exclusive character offsets a and b. Intervening whitespace comes from definition. Its pos is the source Penn-style tag where supplied, with inflections such as NNS, VBZ, VBG and VBN. A blank tag means unavailable. The source token suffix combines with the synset and an underscore to locate the XML token. The section defaults to def. Tokens introduced for uncovered punctuation and reviewed repairs may lack a source suffix. Their original characters remain present. The unaligned_source_ids field flags XML words missed by strict matching, including notes that the source places after quoted examples. 

The refs list supplies lexical IDs. Shared groups retain multiword boundaries and may overlap. The component_of field preserves proposed compounds read by parts when no compound key was found. A rule records the decision basis. Options are retained as registry IDs following candidate filtering. For a repair, before_repair preserves the preceding decision when present. Wording is unchanged throughout revision 1.

Single valid source keys take priority. The two source conventions for satellite adjectives are reconciled by matching equivalent keys against the sense index. Multiple source tags and untagged words are provisional choices. POS-compatible lemma candidates are preferred. A deterministic score combines WordNet hypernym and other pointer evidence, overlap with source gloss words, lexical file, tagged counts and source rank. Relatedness does not establish equivalence. Source ambiguity, weak context and common-sense bias can produce incorrect readings. The code in src/readings.py gives all weights. Specific phrase normalizations, variant spellings and unit splits are recorded in the source files. No sense was chosen to make a cycle disappear.

Function words, grammatical connectors, auxiliaries, numerals, metalinguistic mentions and notation are treated as shared English reading conventions. Their codes and source tags are explicit. They are outside the lexical graph and have no separate lexical definitions. The pilot does not distinguish every semantic use of these grammatical forms. Punctuation carries no referent. A missing lexical reading stays open.

## Ordering and checks

Follow all chosen source links recursively, including links in source glosses of eventual starting entries. This is the full source closure. The links field deduplicates these references in occurrence order. Within each strongly connected component, prioritize resolved entries, then self-loops, then the largest product of internal incoming and outgoing degree, breaking ties by incoming degree then source key. Propose one percent of the component rounded down with a minimum of one. Repeat until no cycles remain. Restore proposals in reverse if they introduce no cycle. Keep complete source links visible. For supplied entries alone, deps is empty despite those source links. Every other entry retains all its chosen links in deps.

A retained cut carries a cycle witness that would reappear if restored. This proves inclusion minimality for the particular chosen graph. It does not establish a minimum possible number of starting meanings or a unique set. The graph has 1,306 self-loops before cuts. Some follow directly from a gloss mentioning its own term. Others may reflect sense errors. The starting set is sensitive to both the source and the inference rules.

The original chosen graph has 370,482 directed links. The reading graph has 342,886. All of the latter point strictly backward in order. A separate topological sorter, exact source comparison, token coverage, text reconstruction, full register, propagation of gaps and cycle-witness checks run in src/verify.py. Completeness is computed over operative dependencies. No unresolved entry was supplied as a starting meaning.

## Reproduction

Use Python and the packages listed in environment.json, a Bash shell and standard GNU file utilities. No network access or randomness is required. Place the four inputs named in inputs.sha256 in one folder. From this directory, with unused output and cache directory names, run the following commands.

```sh
bash rebuild.sh /path/to/inputs /path/to/rebuilt /path/to/cache
sha256sum --check MANIFEST.sha256
```

The first command contains the exact processing stages. The second verifies this frozen release. Changes to the runtime may change environment.json. The complete source archive is bundled. Obtain the separate annotation sources and wheel from the designated input provider. Review NOTICE.md before any transfer.

## How reliable are the inferred readings?

As a diagnostic, select each included synset whose deterministic opaque digest, read as an integer, has remainder zero when divided by 20. For these 2,693 synsets, hide the sense key of each manually tagged single-word definition token with one valid key. Keep the lemma hints and POS. Of 6,776 tokens, 23 would have been assigned a grammatical convention. Among 6,753 predicted lexical readings, 4,299 matched the exact source sense (63.7%). Among the 6,188 cases with multiple candidate readings, 3,800 matched (61.4%).

This is a diagnostic of the fallback ranking on an annotated sample. It does not estimate accuracy for all entries, compound resolutions or the full untagged population. The actual build preserves the manual source readings used in this check. A separate review of the provisional choices is needed before treating this as an authoritative teaching dictionary.
