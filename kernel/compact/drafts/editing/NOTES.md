# Editorial proposals

Run `python3 edit.py` in this directory. It rewrites `proposals.tsv` as UTF-8 with five tab-separated fields and no header. It also prints counts and checks the output. Python's standard library is sufficient.

The only data sources consulted were `../words.tsv` and `../links.tsv`. I inspected the supplied wording, input labels and related senses. I used no external reference material or other project files.

The pass has two parts. Hand-edited clauses and paraphrases address frequent and circular entries. The script also proposes them for aliases only when the concept, part of speech and English gloss all match. Recurring grammatical rules reduce redundant descriptions to a gerund, a nominal phrase beginning with “being”, a topical “of” phrase, an attributive “with” phrase or a reduced relative clause. Separate rules cover causatives, explicitly marked examples and usage notes. The original inputs identify the source senses even when a base entry has an empty current list.

Mechanically shortened entries require fewer inputs and a shorter gloss. Some individual revisions use more words to express a missing distinction or disentangle a self-reference. The script checks labels, rejects direct references to the target concept through any alias, and flags immediate return links through original inputs. It does not resolve longer cycles or choose a graph.

“Ready” indicates a promising proposal under these checks. It does not certify every inherited sense link. “Review” includes potential ambiguity, verb senses with several readings, loss of contextual examples, immediate return links and less certain wording. Automated surface matching is approximate. Articles, function words, auxiliary constructions and numeric details follow the source's practice of often having no separate input. The retained English gloss can still contain an inherited ambiguity or an awkward phrase. Check the proposed input senses against the target before adoption.
