"""Select an unstratified sample before reading the new predictions."""
from pathlib import Path
import hashlib, sys, csv, heapq, json
G=Path(__file__).resolve().parents[1]

def rows(file):
    with file.open(encoding='utf8') as f:
        yield from csv.DictReader(f,delimiter='\t')

def main(src,out):
    out.mkdir(exist_ok=True,parents=True)
    priority={r['id'] for r in rows(G/'kernel/results/review.tsv')}
    seen=set()
    gloss={}
    focus=set()
    for line in (src/'reader.jsonl').open():
        k,_,rec,txt,*_=json.loads(line)
        gloss[rec]=txt
        if k in priority:
            focus.add(rec)
    def score(r):
        return hashlib.sha256(f"grammar-disambiguation-v1/{r['record']}/{r['start']}".encode()).digest()
    def render(r):
        rec=int(r['record'])
        a,b=int(r['start']),int(r['end'])
        t=gloss[rec]
        return [rec,a,r['form'],r['first_label'],t[:a]+'['+t[a:b]+']'+t[b:]]
    def population():
        for r in rows(src/'occurrences.tsv'):
            if r['rule']!='outside':
                yield r
    s=heapq.nsmallest(300,population(),key=score)
    for name,group in [('A',s[:150]),('B',s[150:]),('focus',[r for r in rows(src/'occurrences.tsv') if int(r['record']) in focus])]:
        with (out/(name+'.tsv')).open('w',encoding='utf8') as f:
            w=csv.writer(f,delimiter='\t',lineterminator='\n')
            w.writerow(['n','record','start','word','entry','context'])
            for i,r in enumerate(group,1):
                w.writerow([i]+render(r))

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
