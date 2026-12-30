import re
T=[x.split()[0] for x in open('entries')]
P={l.rsplit('_s',1)[0]: [] for l in T}
for line in open('../words.tsv'):
 l,p,i,r,g,n=line.rstrip('\n').split('\t')
 if l.rsplit('_s',1)[0] in P:P[l.rsplit('_s',1)[0]].append((l,p,g,i))
for j,l in enumerate(T,1):
 a=P[l.rsplit('_s',1)[0]]
 t=next(i for x,p,g,i in a if x==l)
 print(j,l, ' '.join(x.split('_')[-1]+p[0]+':'+g[:36] for x,p,g,i in a if i!=t))
