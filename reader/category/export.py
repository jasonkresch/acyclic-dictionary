"""Export the displayed entries and their original reach order."""
import json,sys
from pathlib import Path
from solve import parse
w=Path(sys.argv[1])
info=json.loads((w/'info.json').read_text())
labels=[line.split('"',2)[1] for line in (w/'live.jsonl').open()]
index={label:i for i,label in enumerate(labels)}
# Submit the same biological reading to the solver and the reader. A blocked
# reading retains its clickable lookup spans and counts as a supplied input.
readings={'human_s1':'a [[member|member_s2]] of the [[genus Homo|genus_homo_s1]]'}
# WordNet grouped the biological noun and the compound together. The revised
# compound adds personhood. Give it a distinct group so the reader can
# display it among dependents. The file format encodes groups in first-use
# order. These local numbers are not the public sense IDs.
refined={'human_being_s1'}
groups={}
examples={'deem_s1':'After inspecting the bridge, the engineers deemed it safe.',
          'human_s4':'The carving had a human face.'}
with (w/'source.jsonl').open('w') as out, (w/'readings.jsonl').open('w') as source:
    for line in (w/'live.jsonl').open():
        l,name,pos,g,t,d,s,f,p,ex,h,r=json.loads(line)
        if l in readings:
            assert s and not d and not f
            t,p=parse(readings[l],index)
            for span in p:
                if span[2]:span[3]=1
        if l=='use_s8':
            # The split phrase has an edge but no token span in the frozen
            # reader. Attach it to its words before substituting the new gloss.
            # Otherwise compose() preserves it as an independent requirement.
            phrase='put something to work'
            target=index['put_to_work_s1']
            assert t.startswith(phrase+' ') and target in d
            assert all(a>=len(phrase) or (b<=len(phrase) and not refs)
                       for a,b,refs,_,_ in p)
            p=[[0,len(phrase),[target],0,17]]+[span for span in p if span[0]>=len(phrase)]
        key=l if l in refined else g
        group=groups.setdefault(key,len(groups))
        if l in readings or l=='use_s8' or g!=group or l in examples:
            ex=examples.get(l,ex)
            g=group
            line=json.dumps([l,name,pos,g,t,d,s,f,p,ex,h,r],ensure_ascii=False)+'\n'
        source.write(line)
        print(json.dumps([l,t,d,h,s,r,g,p],ensure_ascii=False,separators=(',',':')),file=out)
starts=[labels[i] for i,_,_,k in info['coverage']['terms'] if not k]
assert len(starts)==500 and len(labels)==len(index)==206941
(w/'subjects.txt').write_text(''.join(l+'\n' for l in starts))
