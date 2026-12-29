"""WordNet source registry, deterministic selection and exact span alignment."""
from collections import defaultdict,Counter
import re,gzip,msgpack,hashlib
from pathlib import Path
from extract import read

names={'n':'noun','v':'verb','a':'adj','r':'adv'}
full=dict(zip('nvar',('noun','verb','adjective','adverb')))
POS={'NN':'1','VB':'2','JJ':'3','RB':'4'}
def oid(k):
    return hashlib.blake2b(('pilot1:wn30:'+k).encode(),digest_size=10).hexdigest()
def norm(k):
    return k.replace('%5:','%3:')
def unpack_key(k):
    lemma,code=k.rsplit('%',1)
    return lemma,code[0]
def stem(k):
    return norm(k).split(':',1)[0]
def terms(s):
    return set(re.findall('[a-z]{3,}',s.lower()))-set('the and are that often who with not for into from its usually having this one something especially'.split())

class Lexicon:
    def __init__(self,cache):
        self.cache=cache
        self.text={};self.hyper=defaultdict(set);self.near=defaultdict(set)
        self.forms=defaultdict(list)
        self.domain={}; self.bag={}
        for p,name in names.items():
            for line in (cache/('data.'+name)).read_text().splitlines():
                if line.startswith(' '):continue
                head,body=line.split('|',1)
                d=head.split(); sid=p+d[0]
                self.text[sid]=body.strip()
                self.domain[sid]=d[1]
                self.bag[sid]=terms(body.split('; "')[0])
                n=4+2*int(d[3],16)
                for x in d[4:n:2]:
                    bare=re.sub(r'\((a|p|ip)\)$','',x)
                    self.forms[sid,bare.lower()].append(bare.replace('_',' '))
                    self.bag[sid].update(terms(bare))
                for i in range(n+1,n+1+4*int(d[n]),4):
                    sym,offset,q,idx=d[i:i+4]
                    other=q+offset
                    if sym in ('@','@i'): self.hyper[sid].add(other)
                    if sym not in ('~','~i','!'): self.near[sid].add(other)
        self.sid={};self.freq={}; self.snum={};self.bypos=defaultdict(list)
        self.bylemma=defaultdict(list);self.label={};self.id={};self.key={}
        for r in (cache/'index.sense').read_text().splitlines():
            k,offset,num,count=r.split()
            lemma,t=unpack_key(k);sid=' nvara'[int(t)]+offset
            assert self.forms[sid,lemma] and norm(k) not in self.key
            self.sid[k]=sid;self.freq[k]=int(count);self.snum[k]=int(num)
            self.bypos[stem(k)].append(k)
            self.bylemma[lemma].append(k)
            self.id[k]=oid(k);self.key[norm(k)]=k
        assert len(set(self.id.values()))==len(self.sid)
        for l,ks in self.bylemma.items():
            ks.sort(key=lambda k:(stem(k)[-1],self.snum[k],k))
            for i,k in enumerate(ks,1):self.label[k]=l+'_s'+str(i)
        self.bins=msgpack.unpackb((cache/'freq').read_bytes(),raw=False)
        assert self.bins[0]['format']=='cB'
        self.cb={word:i for i,b in enumerate(self.bins[1:],1) for word in b}
        self.eligible=sorted((w for w in self.bylemma if re.fullmatch('[a-z]+',w) and w in self.cb),key=lambda w:(self.cb[w],w))
        self.ranks={w:i for i,w in enumerate(self.eligible+sorted(set(self.bylemma)-set(self.eligible)),1)}
        self.targets=[k for w in self.ranks for k in self.bylemma[w]]
def aligned(text,words):
    """Return original substrings and XML token indices, including uncovered text."""
    spans=[]; cur=0; cut=len(text); missing=[]
    for i,w in enumerate(words):
        if w[1]=='ex':
            # Preserve the separator until the final trim.
            first=text.find('"',cur)
            cut=first if first>=cur and not re.search(r'\w',text[cur:first]) else cur
            break
        token=w[2]
        if not token:continue
        a=text.find(token,cur)
        if a<0 or re.search(r'[A-Za-z0-9]',text[cur:a]):
            a=text.lower().find(token.lower(),cur)
            if a<0 or re.search(r'[A-Za-z0-9]',text[cur:a]):
                missing.append(i)
                continue
        b=a+len(token)
        spans.append((a,b,i));cur=b
    if cut<len(text):cut=len(text[:cut].rstrip().rstrip(';').rstrip())
    if not cut:cut=len(text)
    out=[]
    cur=0
    for a,b,i in spans+[(cut,cut,None)]:
        a=min(a,cut)
        for gap in re.finditer(r"\w+|[^\w\s]",text[cur:a]):
            out.append((cur+gap.start(),cur+gap.end(),None))
        if b<=cut and i is not None: out.append((a,b,i))
        cur=b
    tail=text[cut:]
    examples=re.findall(r'"([^"]+)"',tail)
    if tail.strip(' ;') and not examples: examples=[tail.strip(' ;')]
    return text[:cut],examples,out,missing
