# Dictionary records

Use this directory for small, rights-cleared source manifests and versioned sense records. No source dictionary has been imported. Keep full downloads under the ignored local/ directory or in controlled storage with an independent backup. A local path alone does not preserve data.

## Source identity

Put one manifest per edition in sources/. Use sources/template.json as a checklist. Record the original file's digest before extraction. Preserve the edition, download location, dates, rights, attribution, preprocessing code and a way to recover the exact bytes. Stop an import on a hash mismatch. An upstream URL can change. Preserve a rights-cleared snapshot if available. Keep distinct editions separate.

## Required study records

The [sense identity decision](../research/amendments/2026-12-29-sense-identity.md) governs future study submissions. Include the permanent label registry, grammatical and span annotations, concept links, revision history and paired exports. Associate each occurrence with its exact definition version. A lexical use of a grammatical word needs a sense ID even if a separate grammar rule also applies.

## Prototype format v1

The fields below describe the existing evaluation prototype only. They cannot certify a complete study submission.

Store UTF-8 JSON Lines, one object per meaning. The synthetic example in tests/fixtures/toy.jsonl is complete. A target meaning counts toward evaluation. Support meanings close dependencies outside the ranked vocabulary. Neither role is free.

| Field | Contract |
| --- | --- |
| id | Stable opaque sense identifier. Starts with an ASCII letter or digit. Further characters may include dots, hyphens and underscores. Never recycle it. |
| lemma, pos | Citation form and part of speech. Different senses can share both. Multiple-word expressions may have spaces. |
| role | target or support |
| glosses | Array with one original and any number of preserved alternatives |
| glosses[].key | Unique permanent candidate identifier scoped to this sense |
| kind | original, alternative for independent source wording, or rewrite |
| status | frozen for the original. Others may be draft, approved or rejected. |
| source | Edition plus entry locator or revision code pointing to the full record |
| text | The exact definition being assessed, retaining punctuation |
| links | One ordered reference per whitespace-delimited token. Use sense IDs or declared grammar IDs prefixed by @. Repeat the same ID across the tokens of a multiword expression. |
| review | Required reference to an adjudication record for approved changes. The engine checks that the reference is present. A separate reviewer must verify the record itself. |

Every token needs an analysis. A bare question mark marks unresolved work in draft staging only. A missing eligible link aborts the run. Do not assign an ambiguous token the sense that makes optimization easier. If a complex token needs several references, segment it in a versioned normalized record and preserve the raw original alongside a span map. Data needing that conversion must wait for review. The engine checks structure and token counts, not the linguistic accuracy of annotations.

Supply a separate grammar JSON object mapping bare IDs to descriptions. Never use it as a stop-word list. Report the inventory, use counts and a sensitivity analysis in which suspected lexical content is restored. A grammar-only definition still depends on a shared convention. There is no implicit grammar file. WordNet's sense links do not eliminate the need to account for function words.

## Keeping history

1. Commit the untouched source inventory, mappings and grammar convention before editing. Store each revised snapshot at a new path such as revisions/r0001/senses.jsonl. Use the corpus digest in every run.
2. Keep the original gloss verbatim. Add alternatives with new keys. Preserve rejected text, rationale, reviewers, date and any adjudication in a separate decision record. Record the parent snapshot and changed keys. Never turn a missing record into a primitive.
3. Compare versions with the same IDs, roles, original text, original links and grammar. A corrected annotation creates a new baseline for both arms. Preserve the previous baseline and its results.
4. Export an ordered dictionary by joining the ordered pairs of sense ID and gloss key in a report to its exact snapshot. A null key denotes an assumed meaning. Keep the original definition visible as reference material outside the prerequisite chain.

In the invented fixture two different senses share the word *lin*. There are two independent loops in the original. An intentionally artificial rewrite makes one avoidable. The approval markers in that file exercise validation only. Nothing in the fixture supports a scientific claim.
