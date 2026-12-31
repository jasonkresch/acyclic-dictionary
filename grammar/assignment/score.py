"""Compare the frozen system with independent readings. Never train on these rows."""
from sample import main as sample
from assign import read, write, dump, HERE, G
from collections import Counter,defaultdict
from pathlib import Path
import sys

def main(src,out,work):
    sample(src,work)
    inventory={r['id']:r['form'] for r in read(G/'senses.tsv')}
    other={(r['part'],r['n']):r['reading'] for r in read(HERE/'second.tsv')}
    assert len(other)==300
    items={}
    for part in ('A','B'):
        ratings={r['n']:r for r in read(HERE/('ratings'+part+'.tsv'))}
        for r in read(work/(part+'.tsv')):
            gold=ratings.pop(r['n'])
            for guess in (gold['reading'],gold['alternate'] or ''):
                if guess not in ('-',''): assert inventory[guess]==r['word'],(r,guess)
            key=r['record'],r['start']
            assert key not in items
            items[key]=(part,r,gold)
        assert not ratings
    assert len(items)==300
    counts=defaultdict(Counter)
    lines=[]
    for row in read(out/'assignments.tsv.gz'):
        x=items.pop((row['record'],row['start']),None)
        if not x:continue
        part,r,h=x
        a,b=h['reading'],h['alternate'] or ''
        assert a and r['word']==row['form']
        v=other.pop((part,r['n']))
        assert v=='-' or inventory[v]==r['word']
        pred=row['reading']
        groups=['all',row['tier'],'previously_assigned' if row['old'] else 'previously_open', 'form_'+r['word']]
        if row['tier'] in ('cue','review'):groups.append('cue_or_review')
        if a==v and a!='-': groups.append('independent_agreement')
        for group in groups:
            c=counts[group]
            c['total']+=1;c['nonfit']+=int(a=='-')
            c['multiple']+=int(b not in ('','-'))
            c['assigned']+=int(bool(pred));c['exact']+=int(bool(pred) and pred==a)
            c['compatible']+=int(bool(pred) and pred in (a,b))
            c['second']+=int(bool(pred) and pred==v)
            c['reviewers_agree']+=int(a==v and a!='-')
            c['old']+=int(bool(row['old']))
            c['old_exact']+=int(bool(row['old']) and row['old']==a)
        lines.append([part,int(r['n']),r['record'],r['start'],r['word'],r['entry'],r['context'],row['old'],pred,row['tier'],row['reason'],a,b,v,
                     'open' if not pred else 'primary' if pred==a else 'alternate' if pred==b else 'different'])
    assert not items
    write(out/'sample.tsv','part n record start form entry context previous proposal tier reason primary alternate second agreement',sorted(lines))
    fields='total nonfit multiple assigned exact compatible second reviewers_agree old old_exact'
    write(out/'agreement.tsv','group '+fields,[(key,*(c[f] for f in fields.split())) for key,c in sorted(counts.items(),key=lambda p:-p[1]['total'])])
    print(counts['all'])

if __name__=='__main__':main(*map(Path,sys.argv[1:]))
