# Editorial review of idioms and common senses

I used only the two supplied tables, `../words.tsv` and `../links.tsv`. I inspected the suggested labels, counted references in the third column of the links table to find other widely used senses, and compared the definitions of possible inputs against their intended meanings in context. I used the original gloss inputs when examining bases.

I rewrote idioms at phrase level where splitting them introduced unrelated meanings. For example, the movement sense of “pass” does not explain an event. I kept explicit contrasts such as actions versus events, and spatial length versus duration. I omitted usage examples and routine grammatical material where the definition retained the sense. Each listed input is an existing sense. Repeated uses of the same input are listed once. The target identifies just one label per concept, without separately proposing edits for synonyms.

## Checks and limits

The frozen file contains 56 proposals for 34 word labels and 22 base labels. Every row has five tab-separated fields and at least one input. All labels exist, no input shares the target concept, and no model label is targeted. The proposed rows contain no circular chain among themselves when labels are matched by concept. This local check does not cover paths through other definitions. I made no predictions and did not change either input table.

The 52 rows marked ready are editorial recommendations. Four need a closer reading.

- `real_s4` emphasizes objective existence. The original also mentions verification. This distinction matters to the proposed reading of `happen_s1`.
- `change_s1` uses the temporal stage sense of phase. The broader state reading carries the other cases.
- `degree_s1` treats intensity as a quality or quantity on a scale. The supplied first sense of intensity specifically concerns transmitted energy.
- `ability_s1` uses enabling an accomplishment. The original also mentions making accomplishment easier.

Two related sets merit reading together. The event and time entries distinguish an event, an instance, and the continuum of time. The size entries place comparisons with an average in the definitions of large and small and reserve great for size relative to kind.
