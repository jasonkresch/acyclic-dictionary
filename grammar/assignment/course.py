"""Make the two courses navigable. Check the lower-bound witnesses."""
from pathlib import Path
from html import escape
import json,sys
from assign import G,HERE,read

def main(src,folder):
    rows=list(read(folder/'strict.tsv'))
    proof=json.loads((folder/'strict.json').read_text())
    assert len({r['id'] for r in rows})==len(rows)
    ids={r['id'] for r in rows}
    gram={r['id']:r for r in read(G/'senses.tsv')}
    targets=set(gram)|{r['id'] for r in read(G/'kernel/ordinary-review.tsv')}
    assert set(proof['rules'])==targets and targets<=ids
    used=set()
    for block in proof['disjoint']:
        assert block and used.isdisjoint(block)
        assert all(set(block).intersection(a) for k in block for a in proof['rules'][k])
        used.update(block)
    assert len(proof['disjoint'])==proof['lower']==proof['upper']
    starts=set(proof['grammar'])|set(proof['ordinary'])
    assert len(starts)==proof['upper']
    assert starts=={r['id'] for r in rows if r['route']=='seed'}
    models=set(proof['model_inputs'])
    assert len(models)==52 and models=={r['id'] for r in rows if r['route']=='input'}
    titles=json.load((src/'display.json').open())['titles']
    detail={}
    for i,line in enumerate((src/'reader.jsonl').open()):
        k,p,_,text,*_=json.loads(line)
        if k in ids:detail[k]=titles[i],p,text
    changes={key:list(read(G/'kernel'/(key+'.tsv'))) for key in ('ordinary','meanings')}
    for k,r in gram.items():detail[k]=r['form'],r['reading'],r['definition']
    def e(s):return escape(s,quote=False).replace('|','&#124;')
    def word(k):return '['+e(detail[k][0])+'](#'+k+')'
    desc='Includes tentative assignments.' if folder.name=='proposed' else 'Excludes tentative assignments.'
    lines=['# Grammar in learning order','','[About these lessons](../../README.md) · [Ordinary starts](#ordinary-starts) · [Grammar starts](#grammar-starts) · [Model inputs](#model-inputs) · [All lessons](#all-lessons)','',
        desc+' This course covers 703 grammar readings and 93 ordinary targets. It includes supporting meanings and assumes that the learner can combine concepts and interpret syntax. Each link below a definition leads to an earlier level.','',
        '[Princeton WordNet credits and license](../../../results/NOTICE.txt)','']
    for field,title in [('ordinary','Ordinary starts'),('grammar','Grammar starts'),('model_inputs','Model inputs')]:
        lines+=['## '+title,'',str(len(proof[field]))+' meanings','']
        lines+=[' · '.join(word(k) for k in proof[field]),'']
    lines+=['## All lessons','']
    levels={}
    for r in rows:
        k=r['id'];m=r['route'];ds=r['requires'].split();lev=int(r['level'])
        assert lev==max((levels[j]+1 for j in ds),default=0)
        levels[k]=lev
        w,p,text=detail[k]
        if m.split(':')[0] in changes:
            role,num=m.split(':')
            a=changes[role][int(num)-1]
            assert a['id']==k and set(a['requires'].split())==set(ds)
            text=a['definition']
        title='Start' if k in starts else 'Model input' if k in models else f'Level {lev}'
        lines+=['### '+k,'','**'+e(w)+'** · '+e(p)+' · '+title,'',e(text),'']
        if k in gram:lines+=['> '+e(gram[k]['example']),'']
        if ds:lines+=['Learn first · '+' · '.join(word(d) for d in ds),'']
    (folder/'Course.md').write_text('\n'.join(lines),encoding='utf8')
    print(folder,len(starts),'English starts,',len(rows),'lessons')

if __name__=='__main__':
    for condition in ('cues','proposed'):
        main(Path(sys.argv[1]),Path(sys.argv[2])/condition)
