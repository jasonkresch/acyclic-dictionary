"""Regenerate the second grammar sample from the original tag offsets."""
import json, pathlib, random, sys
work=pathlib.Path(sys.argv[1])
d=json.load(open(work/'inventory.json'))
top={r[0]:i for i,r in enumerate(d['records'][:100])}
rnd=random.Random(401)
samples={k:[] for k in top}
counts={k:0 for k in top};seen=set()
for line in open(work/'tags.jsonl'):
 text,spans=json.loads(line)
 if text in seen:continue
 seen.add(text);found=set()
 for a,b,refs,k,m in spans:
  if k!=3:continue
  word=text[a:b].lower()
  if word in top and word not in found:
   found.add(word)
   counts[word]+=1;n=counts[word];s=samples[word]
   pos=n-1 if n<=12 else rnd.randrange(n)
   if pos>=12:continue
   if pos==len(s):s.append(None)
   s[pos]=text[max(0,a-39):a]+'['+text[a:b]+']'+text[b:b+39]
(work/'sample.jsonl').write_text(''.join(json.dumps([i,w,samples[w]],ensure_ascii=False)+'\n' for w,i in top.items()))
assert len(top)==100 and all(len(v)==12 for v in samples.values())
