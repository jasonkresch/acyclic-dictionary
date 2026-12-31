# Notation alongside English

The single-file reader now shows 1,153 sense entries with notation. The 1,101 existing formulas retain their original roles in the graph. Each of the 52 supplementary readings has its own explanation and a link back to the kernel. The kernel and module pages list them separately. They contribute no new graph edges, assumptions, or coverage credit.

- [34 new or expanded readings](readings.json) cover negation, grouping and selected numerical senses, including WordNet aliases. The truth table for negation presupposes a proposition and its scope. The construction of 1 uses the von Neumann natural numbers, where zero is the empty set and one is the first positive integer. The English source is unchanged. The modeling predicates for the grouped parts in `whole_s2` and `one_s8` remain interpreted.
- [The first register](../../results/kernel-1/senses.tsv) supplies 18 additional readings. The importer requires an identical label and English gloss, a reviewed formula classified as partial or anchored, and no current formula or new reading. It carries over the limitations and assumptions. Older formulas for rewritten glosses require separate review.
- [Optional links](links.tsv) use zero-based, end-exclusive spans in the displayed English. Across 254 entries, 201 occurrences open a specific sense and 92 marked `?` open a choice of readings. The latter include pronouns and ambiguous uses. For 39 occurrences, a reviewed sense link sits over a grammar tag. The original tag remains available in the grammar section. Existing word links are never overwritten.
- In [whole_s2](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#whole_s2), the dotted link on *one* opens `one_s8`. Making this a prerequisite would close the loop through `separate_s16` back to `whole_s2`. Both entries have a separate shortcut to [the number one](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#one_s1).

These are editorial annotations on an existing edition. They do not constitute an independent study or a new reduction in the number of starting senses.

## Reproduce and test

Run at repository root with Python 3 and Node 24. The input is the single-file reader with examples separated from definitions.

```sh
set -e
W=work/notation
D=dictionary/Acyclic-Dictionary-Shared.html
mkdir -p "$W"
git show "94696e6a0f8de3f089d1cac54660490c46d4bfe2:$D" > "$W/prior.html"
node --max-old-space-size=4700 reader/snapshot.cjs "$W/prior.html" "$W" --notation
cp "$W/live.jsonl" "$W/input.jsonl"
cp results/examples/audit.json "$W/audit.json"
printf '{}\n' > "$W/plan.json"
python3 -c 'import json,sys,pathlib; w=pathlib.Path(sys.argv[1]); (w/"illustrations.json").write_text(json.dumps(json.loads((w/"info.json").read_text())["illustrations"]))' "$W"
python3 -B reader/notation/render.py "$W" "$W/reader.html"
node --max-old-space-size=4700 reader/test.cjs "$W/reader.html" "$W"
cmp "$W/reader.html" "$D"
```

The tests compare the complete embedded dataset to the input byte for byte. They check all displayed formulas, all supplementary lookups, both visible text modes, anonymous mode, kernel lists, example separation, navigation, the graph and coverage.
