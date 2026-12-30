import edit
from graph import l,d,depth,w,Counter
orig=l.copy()
def stats(key):
    d.clear()
    for t in l: depth(t)
    print(key,len(d),max(d.values()), round(sum(d.values())/len(d),2))
stats('starting')
records=list(edit.add(open('draft').read()))
print(Counter(row[4] for row in records))
for t,g,a,b,c in records:
    assert c in ('ready','review') and sorted(orig[t])!=sorted(a.split())
    if c=='ready': l[t]=a.split()
stats('ready')
l.update(orig)
edit.run()
