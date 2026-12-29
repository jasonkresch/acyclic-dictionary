# Full English WordNet dictionary · construction study

Every one of the 206,941 lexical senses in Princeton WordNet 3.0 has a record, including 147,306 distinct indexed spellings and 117,659 synsets. The two editions share an identical registry. Entries use the Princeton WordNet Gloss Corpus, first release of 2008, and the original WordNet texts. Keep NOTICE.md and terms/ with all copies.

The revised reading order assumes **3,403 lexical meanings**. The same inventory under the original pilot procedure required **5,041**. That is a net reduction of **1,638**, or **32.5%**. The original procedure also withheld the definitions of 21 incomplete cycle members, separately from its starting set. The final edition has no withheld cycle member. The 11 incomplete entries remain explicitly visible. Use entries with complete set to true to obtain a closed reading graph. Its 206,930 members include the supplied meanings.

## Locate an entry

Start with revised/readings.txt for a linear text or revised/entries.jsonl for software. The matching original entry is in baseline/entries.jsonl under the same id. Readings have unique lemma_sN labels. The order is one-based. Depth is the longest prerequisite chain in edges. Each edition also supplies a complete spelling index, a sense registry, a list of starting entries, a prerequisite table, unresolved paths, grammatical conventions and structural verification results. The original archive, including every source example and lexical pointer, is preserved.

- **gloss** is immutable WordNet wording, with file padding removed. **definition** is the selected definition for the reading order. Examples are illustrations outside the graph. The original wording may include offensive, obsolete or inaccurate statements. This is a source reconstruction, without modern factual updates.
- **tokens** give the text, source grammatical features where available and zero-based, end-exclusive character offsets a and b in definition. Carry whitespace through from definition. Repeated group marks identify one phrase, including separated words. The token rule and method distinguish Princeton manual and automatic choices, provisional inferences, grammatical forms, punctuation, local descriptions and unresolved words. Candidate lists in options follow POS filtering. See PILOT-METHOD.md for the original scoring weights and conventions. Its numerical scope is historical.
- **links** deduplicates the selected text's external lexical references in order. **deps** gives the operative prerequisites. At a start, the reading is evidence only and deps is empty. In the baseline alone, blocked entries have no operative definition and remain incomplete. The gap_via field and gaps.tsv trace inherited gaps. No unresolved reading has been declared a starting meaning.
- **change** distinguishes unchanged entries, repairs, alternatives and rewrites. Every altered entry has source_definition, source_links, evidence, revision and a provisional flag. A complete entry may still have incorrect inferred readings. Retaining different labels for synset members preserves individual lexical identities. Gloss edits apply to the source synset and do not transfer across concepts.
- **Local definitions** are marked inline in readable text. A token with method local identifies the original WordNet meaning through binding_id and points to its explicit inserted gloss through binding_span. All content in that span is separately tokenized and counted in the prerequisites. The inserted explanation replaces the referring expression as an external dependency. The typed demonstrative inside the explanation refers to an earlier category at antecedent_span. In an entry about a river, for example, a neighboring city can be explained as an industrial city and port near the mouth of this river. The word river still refers to the general lexical meaning. The individual river is the referent being described. This construction can be awkward or ambiguous and warrants semantic review. Following binding_id or source_links as though they were external prerequisites would reconstruct the source cycles.
- **readings.txt** marks m for manual, a for automatic, i for inferred, g for grammatical, x for mixed and ? for open. Editorial words use i or g with an explicit rule. Grammar and ordinary English syntax, symbols, quoted strings and local anaphora are assumed reading conventions. They are outside the lexical count. Names used to denote entities ordinarily remain lexical. Name strings explicitly identified as trade names, quotations or former forms can be recorded as mentions instead. Their labels remain visible in the text and prior source readings.

## What changed

Every comparison below uses the same 206,941 senses. Numbers are sequential effects under the stated ordering heuristic. The results depend on how edits interact, and do not measure independent causal effects.

| Stage | Supplied | Change | Blocked | Direct gaps | All incomplete |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original procedure | 5,041 | — | 21 | 156 | 491 |
| Repair readings and alignments | 4,198 | −843 | 0 | 26 | 262 |
| Change ordering only | 4,094 | −104 | 0 | 26 | 173,681 |
| Choose independent source alternatives | 4,055 | −39 | 0 | 23 | 42 |
| Rephrase definitions | 3,936 | −119 | 0 | 9 | 11 |
| Insert local explanations | 3,403 | −533 | 0 | 9 | 11 |
| Review and restore wording | 3,403 | 0 | 0 | 9 | 11 |

The ordering-only experiment spread unresolved dependencies widely. Its objective was to minimize assumed meanings while avoiding unresolved starts. It did not minimize the downstream reach of an unresolved word. Choosing independently sufficient source clauses for three glosses then removed those particular bottlenecks. Intermediate files retain what happened, including that unfavorable result.

The baseline uses exactly the original pilot sense method and cycle breaker with the entire registry selected. Existing frequency ranks are preserved. Additional alphabetic forms are ordered by frequency bin and spelling, followed by all other index spellings alphabetically. Rank after the frequency-ranked portion is an enumeration. There are no exclusions. The first six columns of registry.tsv reproduce the pilot's identity map, verified by digest. There were no mergers, splits or retirements.

The first correction removes overlap credit from an inferred sense when its own defining sentence was counted as context. Independently supplied unique keys do not undergo that reranking. Additional corrections address missed compounds, variant spellings, obvious notation, quotations and the difference between naming and referring. The baseline remains intact for comparison. In a deterministic sample of 5,854 synsets, 15,393 single-word manual tags were masked. The original scorer recovered 9,822 of 15,348 lexical predictions and the revised scorer recovered 9,846. Among the 48 predictions changed in this test, exact matches rose from 8 to 32. This is a diagnostic on tagged words. The uncertainty for automatically selected or previously untagged readings is substantial.

The ordering method contracts vertices with just one incoming or outgoing neighbor inside the cyclic graph, removes sources and sinks, and compares degree-based proposals. It then tests restorations and provides a return path for every retained start. A path proves that restoring that entry alone reintroduces a cycle under this fixed set of definitions and other starting assumptions. The resulting set is inclusion-minimal. A smaller set might be found by joint substitutions or different ordering. No global minimum is claimed.

The wording passes select independent clauses, recast self-mentions with an already supplied category, express equivalent ratios and write specific new phrases. Inline expansions copy the full counterpart explanation with a local anaphor for a return reference. Filtering avoids many poorly grounded or syntactically unsuitable combinations. Restoring less useful edits and reviewing risky examples left 643 expanded synsets. Some local descriptions may repeat information, conflate closely related meanings or require editing for naturalness. Human review of the entire dictionary is outstanding.

## Audit and reproduce

experiments/selected.tsv compares every altered synset with its source. candidates.jsonl records the candidate sequence, rationale, complete token records and alternatives evaluated during the staged run. A selection there applies to that stage. The file 06_review.jsonl records subsequent reversals. Revised entries are authoritative for final choices. The numbered summaries and cuts files document each state. decisions.jsonl in each edition gives the starting-set witnesses as lists of WordNet keys. The revised rounds.json has one summary row. The detailed trial and contraction logs are in experiments/06_reviewed.json. comparison.json and start_changes.tsv compare the sets by ID.

Use Python and versions in revised/environment.json, Bash and GNU utilities. Put the four original inputs named in inputs.sha256 in one directory. The wheel is opened as a ZIP. No downloads are used. Run from this package with new cache and output names.

```sh
bash rebuild.sh /path/to/inputs /path/to/output /path/to/cache
sha256sum --check MANIFEST.sha256
```

The second command verifies this frozen package. Each edition also has an independent manifest to verify within its own directory. The scripts are the reproducible construction record. Numerical solver ties use source keys, and stochastic variants use local fixed seeds 7343 plus the variant. Runtime metadata can vary by host.
