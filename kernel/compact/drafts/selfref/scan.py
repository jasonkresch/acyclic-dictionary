from collections import Counter
W={};D={};freq=Counter(); S=[]
for line in open('../words.tsv'):
 l,p,i,r,g,n=line.rstrip('\n').split('\t');W[l]=(p,i,r,g)
for line in open('../links.tsv'):
 l,a,d=line.rstrip('\n').split('\t')
 D[l]=d.split()
 freq.update(d.split())
 if W[l][2]=='base' and l in D[l]: S.append(l)
def show(L,dep=True):
 for l in L:print(l,freq[l],W[l][3],(' '.join(D[l]) if dep else ''))
if __name__=='__main__':
 print(len(S),Counter(W[l][0] for l in S),Counter(freq[l] for l in S).most_common(30));show(S[:100],False)
N=[l for l in S if W[l][0]=='noun']
