from collections import Counter,defaultdict
import sys,re
d={}
lemmas=defaultdict(list)
for row in open('../words.tsv'):
 name,pos,id,status,gloss,note=row.rstrip('\n').split('\t')
 d[name]=(pos,id,status,gloss)
 lemmas[name.rsplit('_s',1)[0]].append(name)
links={}
orig={}
count=Counter()
for row in open('../links.tsv'):
 name,cur,old=row.rstrip('\n').split('\t')
 links[name]=cur.split()
 orig[name]=old.split()
 count.update(links[name])
def desc(n):
 if n not in d:return '??'+n
 p,i,s,g=d[n]
 return f"{n} {p[:2]} {s[0]} {i} {g}"
def get(s):
 if s in d:return [s]
 return lemmas[s] or [s]
if __name__=='__main__':
 if sys.argv[1]=='rank':
  for n in sorted([x for x in d if d[x][2]=='base'],key=lambda x:-count[x])[int(sys.argv[2]):int(sys.argv[3])]:
   print(count[n],desc(n),'|',' '.join(orig[n]))
 elif sys.argv[1]=='plain':
  for s in sys.argv[2:]:
   for n in get(s):print(desc(n))
 elif sys.argv[1]=='short':
  for s in sys.argv[2:]:
   for n in get(s):
    if n not in d or d[n][2]!='base':continue
    print(desc(n),'|',' '.join(orig[n]))
 elif sys.argv[1]=='detail':
  for s in sys.argv[2:]:
   for n in get(s):
    if n not in d or d[n][2]!='base':continue
    print(desc(n))
    for c in orig[n]:print('   ',desc(c))
