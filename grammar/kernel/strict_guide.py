"""Render the strict order and recheck each necessary block on the full graph."""
import json
from collections import defaultdict
from html import escape
from pathlib import Path
import sys
from audit import HERE, GRAMMAR, read, tsv


def check(candidates, inputs, close):
    out = HERE/'results'
    proof=read(out/'strict.json')
    targets=set(proof['rules'])
    # One bit per counterfactual. For each necessary block give the learner
    # every other target for free. No sense in the block may follow even now.
    possible=close(candidates,inputs,targets)
    used=set()
    omitted={}
    blocks=proof['disjoint']
    for n,block in enumerate(blocks):
        assert block and used.isdisjoint(block) and set(block)<=targets
        used.update(block)
        omitted.update({k:1<<n for k in block})
    assert len(blocks)==proof['upper']
    full=(1<<len(blocks))-1
    mask={k:full ^ omitted.get(k,0) for k in targets|inputs}
    while True:
        change=False
        for k in possible.keys()-inputs:
            b=mask.get(k,0)
            if b==full:
                continue
            for _,ds in candidates[k]:
                q=full
                for d in ds:
                    q &= mask.get(d,0)
                b |= q
            if b!=mask.get(k,0):
                mask[k]=b
                change=True
        if not change:
            break
    assert all(not mask.get(k,0)&b for k,b in omitted.items())
    print('Checked',len(blocks),'necessary blocks on unprojected alternatives')


def guide(source):
    out=HERE/'results'
    proof=read(out/'strict.json')
    rows={r['id']:r for r in tsv(out/'strict.tsv')}
    gr={r['id']:r for r in tsv(GRAMMAR/'senses.tsv')}
    ordinary={r['id'] for r in tsv(HERE/'ordinary-review.tsv')}
    assert set(gr)|ordinary<=rows.keys()
    entries={}
    titles=read(source/'display.json')['titles']
    for n,line in enumerate((source/'reader.jsonl').open(encoding='utf8')):
        k,pos,_,text,*_=json.loads(line)
        if k in rows:
            entries[k]=(titles[n],pos,text)
    changes={key:list(tsv(HERE/(key+'.tsv'))) for key in ('ordinary','meanings')}
    def clean(s):
        return escape(s,quote=False).replace('|','&#124;').replace('\n',' ')
    def link(k):
        return '['+k+'](#'+k+')'
    lines=['# Learning the grammar readings','','[How this test works](../README.md) · [Ordinary starts](#ordinary-starts) · [Grammar starts](#grammar-starts) · [Word index](#word-index) · [All lessons](#all-lessons)','',
        'Begin with the 90 ordinary meanings, 67 grammar readings and 52 additional model inputs at level zero. Every later entry uses only earlier meanings. Follow a link to see a prerequisite. Each grammar reading has an example. Its wording illustrates the reading and adds no links.','',
        'This lesson order avoids unresolved grammar tags on every path. The definitions assume an ability to interpret phrases and combine the listed ideas. The 1,988 entries cover all 703 grammar readings, the 93 original ordinary starts and other reachable entries.','']
    for title,field in [('Ordinary starts','ordinary'),('Grammar starts','grammar')]:
        lines+=['## '+title,'','| Word | Reading |','|---|---|']
        for k in proof[field]:
            w,pos,t=entries[k] if k in entries else (gr[k]['form'],gr[k]['reading'],'')
            lines.append('| ['+clean(w)+'](#'+k+') | '+clean(pos)+' |')
        lines.append('')
    index=defaultdict(list)
    for k,r in gr.items():
        index[r['form']].append(k)
    lines+=['## Word index','','Choose a number to see a particular use.','']
    for w,g in sorted(index.items()):
        lines+=['**'+clean(w)+'** &nbsp; '+' · '.join('['+str(i)+'](#'+k+')' for i,k in enumerate(g,1)),'']
    lines+=['## All lessons','','The g numbers distinguish grammar readings. The s numbers distinguish ordinary meanings. [WordNet credits and license](../../results/NOTICE.txt).','']
    seen=set()
    for k,r in rows.items():
        mode=r['route'].split(':')[0]
        w,pos,text=entries[k] if k in entries else (gr[k]['form'],gr[k]['reading'],gr[k]['definition'])
        if mode in changes:
            a=changes[mode][int(r['route'].split(':')[1])-1]
            assert a['id']==k
            text=a['definition']
        ds=r['requires'].split()
        assert set(ds)<=seen
        assert text.strip()
        seen.add(k)
        level={'seed':'Start','input':'Model input'}.get(mode,'Level '+r['level'])
        lines+=['### '+k,'','**'+clean(w)+'** · '+clean(pos)+' · '+level,'',clean(text),'']
        if k in gr:
            lines+=['> '+clean(gr[k]['example']),'']
        if ds:
            lines+=[' · '.join(map(link,ds)),'']
    (out/'Strict.md').write_text('\n'.join(lines),encoding='utf8')


if __name__ == '__main__':
    guide(Path(sys.argv[1]))
