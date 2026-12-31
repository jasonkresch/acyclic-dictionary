"""Small checks for the occurrence-level split and the optional links."""
from edition import partition

def sample(text, pairs):
    return ['x_s1','x','noun',17,text,list(dict.fromkeys(i for a,b,i in pairs)),False,None,
            [[a,b,[i],0,1] for a,b,i in pairs],'A separate quotation.']

r=sample('large cats (e.g. large tigers)',[(0,5,1),(6,10,2),(17,22,1),(23,29,3)])
r[5].append(4) # an unaligned edge
(core, ds, spans), (ex, links, kind), shared=partition(r,10,len(r[4]))
assert (core,ds,ex,shared)==('large cats',[1,2,4],'large tigers',1)
assert [ex[a:b] for a,b,j,m in links]==['large','tigers']
assert r[9]=='A separate quotation.'
r=sample('a tool (such as a saw) for cutting',[(2,6,1),(18,21,2),(27,34,3)])
(core,ds,spans),(ex,links,kind),shared=partition(r,6,22)
assert core=='a tool for cutting' and ds==[1,3]
assert core[slice(*spans[-1][:2])]=='cutting'
assert ex[slice(*links[-1][:2])]=='saw'
try:
    partition(r,5,22)
except AssertionError:
    pass
else:
    raise AssertionError('A cut through a link was accepted')
print('Occurrence, context, hidden input, alignment and crossing-span checks passed.')
