# Sense identity and dictionary views

**Decision of 29 December 2026 · Required before the English study.** This amendment records the project initiator’s approval of permanent labels, disambiguation throughout the definitions, and three synchronized representations. It leaves the [prediction register](../prestudy/Predictions-v1.md) unchanged. No English corpus has been constructed or scored. This document belongs to the evaluation team.

## What a label means

Give every distinct lexical sense a permanent opaque ID and a readable label of the form `lemma_sN`. A label such as `bank_s1` can refer to the financial sense while `bank_s2` refers to the side of a river. These labels illustrate the notation only. The actual inventory is pending.

| Record | What stays fixed | What can change with a documented revision |
| --- | --- | --- |
| Lexical sense | Opaque ID, language and assigned label | Corrected metadata, wording and source references |
| Headword | Link to its individual senses | Display form, alternative spellings and inflection inventory |
| Concept | Separate ID for a reviewed shared meaning | Supported links to lexical senses in one or more languages |
| Definition | Permanent candidate key within its sense | New wording gets a new key. Preserve original and rejected versions. |
| Occurrence | Source version, sense ID, candidate key and exact surface span or spans | A correction creates a new annotation version and retains the old one. |

Use one numbering sequence per spelling within a language, across parts of speech. The number carries no rank or depth. Use underscores for spaces in readable multiword labels such as `give_up_s1`. Before assignment, document canonical spelling, capitalization and collision handling for literal underscores, punctuation and Unicode. Namespace labels by language in multilingual exports. The pair of language and label must resolve to exactly one permanent ID.

Once published, a label never moves to another meaning. A new meaning gets a new unused number. If the inventory splits or merges meanings, retire the affected IDs and labels, record their successors, and keep historical versions readable. Never silently direct an old reference to an arbitrary successor. An ordinary wording correction preserves the sense ID. Freeze the same ID inventory across paired conditions.

## What counts as disambiguated

- Record lemma, language and part of speech for every sense. Preserve the exact spelling and relevant morphology of each occurrence. Inflected uses point to the intended lemma sense. A lexicalized form with a different meaning receives its own sense.
- Cover every word in every eligible definition, including articles, auxiliaries, prepositions and conjunctions. A grammatical word receives a sense reference. Account separately for grammatical conventions and any assumed meanings. A grammar placeholder cannot excuse a missing word reference.
- Preserve the exact original text, order, punctuation and span boundaries. Document how a contraction can have more than one reading unit and how a discontinuous expression can occupy multiple spans. Treat a multiword unit as one occurrence where appropriate. Avoid adding spurious edges for its component words.
- Use the intended sense in every dependency. A repeated spelling alone does not prove a cycle. Referencing the identical sense directly is a self-loop. Log ambiguity, competing readings, review and adjudication. Leave unresolved entries visible in staging and out of any claim of complete coverage.
- Permit independently justified synonyms to share a concept ID while retaining separate lexical IDs, usage restrictions and provenance. Record partial overlaps separately. The primary graph uses sense IDs. Concept links, translations and other metadata do not automatically add definition edges or collapse vertices. Future translations may use the same concept inventory without forcing a one-to-one correspondence.

## Three views of one frozen snapshot

| View | Required content | Who may receive it |
| --- | --- | --- |
| Readable | Ordinary headwords and intact definition text with optional links hidden by default | Human readers |
| Sense-labeled | Exact wording plus a resolvable label or span annotation for each occurrence and the mapping to stable IDs | Reviewers of the assigned material and evaluators |
| Anonymous | Fresh, consistent random identifiers for the same units, with only the information allowed by the specific reader condition | Experimental reader for that condition |

The independent construction team supplies the first two views. After the handoff, a separate export step produces the anonymous view. Keep the identity map and randomization seed with the evaluator. Randomize entry order independently of label, source order and depth. Use independent mappings across lexicons and replicate permutations. Never expose names, stable IDs, filenames, shared keys or unapproved metadata. Retain ordering within a definition only where the condition permits it. Document any deliberate retention of numerical notation or disclosure of meanings in the study plan.

A control that merges or hides information must record its transformation separately. Verify that reversing anonymization recovers exactly the permitted projection of the frozen data. A graph-only condition need not reconstruct original prose.

## Acceptance checklist

Complete and attach these checks to each run before interpreting results.

- [ ] Verify uniqueness and two-way lookup of active labels and IDs. Test additions, reordered entries, wording revisions, retirement, splits, mergers and collisions. Report any reassignment.
- [ ] Account for all word occurrences, including function words, inflections, multiword units and tokens outside the ranked list. Report counts and unresolved items by source and role. Complete runs require zero unresolved dependencies.
- [ ] Reconstruct exact text from the occurrence records. Test two senses of one spelling, a repeated reference to one sense, and a multiword expression. Check adjudicated readings independently of how they affect cycles.
- [ ] Verify that the readable and labeled views agree on inventory, definitions, occurrences and links. Check the anonymous view against its approved projection under the private inverse mapping. Audit for identity and ordering leaks.
- [ ] Retain the same frozen sense inventory, original candidate keys, annotation version and grammatical assumptions in every paired comparison. Preserve any mapping decisions and exclusions.
- [ ] Record independent construction provenance and seal the outputs, code, manifests and failed attempts before evaluation. Verify checksums on receipt. Release only material cleared for redistribution and withhold experimental answer keys until the applicable reader trials are complete.

The repository’s existing graph prototypes check a narrower input format. They do not implement these acceptance checks or authorize a study run. They remain excluded from construction under the [separation policy](2026-12-29-isolation.md).
