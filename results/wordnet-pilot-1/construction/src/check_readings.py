"""Remove the source key from a deterministic sample of manual tokens and test recovery."""
import sys,json
from collections import Counter
from pathlib import Path
from readings import *
def main(cache,out):
    L=Lexicon(cache)
    active={row.split('\t')[3] for row in (out/'registry.tsv').read_text().splitlines()[1:] if not row.split('\t')[6].startswith('excluded')}
    tally=Counter()
    for sid,words,groups in read(cache):
        if sid not in active:continue
        if int(oid(sid),16)%20:continue
        tally['sampled_synsets']+=1
        d=aligned(L.text[sid],words)[0]
        ctx=terms(d)
        for i,(_,section,form,pos,typ,tag,lem,keys,group,tid) in enumerate(words):
            if section!='def' or group or tag!='man' or len(keys)!=1 or norm(keys[0]) not in L.key:continue
            tally['manual_single_word']+=1
            if convention(form.lower(),pos,typ,'un',lem,words[i+1][3] if i+1<len(words) else ''):
                tally['grammar_if_hidden']+=1;continue
            ks=untagged(L,lem,form,pos)
            if not ks:tally['no_match_if_hidden']+=1;continue
            gold=L.key[norm(keys[0])]
            tally['lexical_prediction']+=1
            if len(ks)>1:tally['multiple_candidates']+=1
            avoid={w for s in lem.split('|') for w in s.split('%')[0].split('_')}
            choice,rule=choose(L,sid,ks,ctx-avoid-{form.lower()},form)
            if choice==gold:
                tally['exact_key']+=1
                if len(ks)>1:tally['exact_multiple']+=1
            if L.sid[choice]==L.sid[gold]:tally['same_synset']+=1
    print(json.dumps(tally,indent=2))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
