from inspectwords import *
from functools import lru_cache
@lru_cache(None)
def ends(n):
 if n not in d:return set()
 if d[n][2]=='base':return {d[n][1]}
 r=set()
 for y in links[n]:r.update(ends(y))
 return r
def subset(s):
 for a in s.split():
  for n in get(a):
   if n in d and d[n][2]=='base': yield n
def q(s):
 for a in s.split():
  for n in get(a):print(desc(n))
def r(s):
 for n in subset(s):
  print(desc(n))
  for c in orig[n]:print('!' if d[n][1] in ends(c) else ' ',desc(c))
def b(s):
 for n in subset(s):print(desc(n),' '.join(orig[n]))
def h(s):
 for n in subset(s):
  print(desc(n),' '.join(('!' if d[n][1] in ends(c) else '')+c for c in orig[n]))
def baseN():
 return sorted([x for x in d if d[x][2]=='base'],key=lambda x:-count[x])
def pick(a,z):
 h(' '.join(baseN()[a:z]))
print('loaded')
