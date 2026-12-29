"""Presentation metadata for the exploratory full WordNet edition."""
def describe(stats):
    n=lambda key:f"{stats[key]:,}"
    pct=100*(1-stats['seeds']/stats['before'])
    return {
      **stats,'initial':'awareness_s2','second':'consciousness_s1',
      'scope':f"The full Princeton WordNet 3.0 inventory contains {n('entries')} lexical senses for {n('targets')} distinct spellings and expressions, including names and multiword terms. The reader uses the Princeton WordNet Gloss Corpus, supplemented by provisional readings. WordNet covers content words. Grammar, notation and references explained in the same sentence are treated separately.",
      'method':f"The original and revised orders use the same inventory. The original order used {n('before')} starting senses. The revised order uses {n('seeds')}, a {pct:.1f}% reduction in these two solutions. Every active link goes to an earlier sense. The baseline separately withheld 21 incomplete cycle members. The revised order withholds none. These counts do not establish a global minimum.",
      'limit':f"{n('directGaps')} senses have locally unresolved text. Another {n('inherited')} inherit one or more gaps. {n('no_links')} non-start entries have no lexical prerequisites. The selected readings and revisions have not had independent semantic review. The Revisions tab shows which entries changed and which starts were removed."
    }
