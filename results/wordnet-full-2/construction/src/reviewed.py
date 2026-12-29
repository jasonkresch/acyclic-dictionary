"""Specific qualitative screening decisions and hand-authored fragments."""
from editor import *
PASS_ALTERNATIVE=set("""a01629832 a01763159 v00217576 v00614999 v00702969 v00851239 v00870577 v00953216 v01092366 v01160899 v01193099 v01229976 v01387301 v01474034 v01526483 v01579813 v01580467 v01617192 v01722447 v01994442 v02079933 v02112029 v02449340 v02480923 v02569790 v02649830""".split())
PASS_DEMONSTRATIVE=set("""n06684572 n07064055 n07889510 n08402339 n08504375 n08699654 n08778061 n08789970 n08807716 n08845555 n08852843 n08874703 n08917503 n08928193 n08982587 n08994540 n09041582 n09321901 n09355397 n09496918 n09498697 n09556305 n09597141 n09601219 n10199251 n10475940 n10819285 n10854777 n10881382 n10899164 n10921571 n10923700 n10954498 n10983172 n11082135 n11121108 n11193392 n11204962 n11208431 n11225661 n11371778 n11413263 n11440123 n11504478 n12158443 n13165815 n13416897 n13590598 n13593634 n13917874 n14693733 n14810854 n14911899""".split())

# A single excerpt with the same meaning as a redundant formulation.
SINGLE={
 'v01792097': 'cause to feel self-conscious',
 'v01013367': 'single out as important',
 'v00698855':'bring to an end',
 'v01236164':'come into sudden contact with',
 'v01290255':'be in contact with',
 'v01018928':'make an express demand or provision in an agreement',
 
 'v00945853':'give the names of',
 'v00060063':'cease development, die',
 'v02700867':'have within',
 'v01762528':'cause to be agitated',
 'v00962447':'exchange thoughts',
}
def hand_alt(s,r):
    if s not in SINGLE:return
    d=r['definition'];q=SINGLE[s];a=d.index(q)
    tmp=setdef(r,span(r,a,a+len(q)))
    if tmp['links']:return tmp

def deliberate(r,s):
    d=r['definition']
    if s=='v00674607':
        return seq_to_row(r,('decide','VB','decide%2:31:00::'),('between','IN'),('alternatives','NNS','alternative%1:09:00::'))
    if s=='v02016523':
        return seq_to_row(r,('move','VB','move%2:38:03::'),('into','IN'),('a','DT'),('place','NN','place%1:15:00::'))
    if s=='v01645601':
        return setdef(r,fragment(span(r,0,d.index(';')),span(r,d.index(', not'),len(d))))
    if s=='v01216670':
        return replace_word(r,' or hold',fragment(''))
    if s=='v02171039':
        return seq_to_row(r,('hear','VB','hear%2:39:00::'),('attentively','RB','attentively%4:02:00::'))
    if s=='v01825237':
        return seq_to_row(r,('feel','VB','feel%2:37:00::'),('a','DT'),('strong','JJ','strong%3:00:00::'),('desire','NN','desire%1:12:00::'),('for','IN'))
    if s=='v02005948':
        return replace_word(r,'; arrive by',fragment(' ',piece('by','IN')))
    if s=='v02288295':
        return replace_word(r,'win',piece('obtain','VB','obtain%2:40:00::'))
    if s=='v01158872':
        return replace_word(r,' or employ',fragment(''))
    if s=='v00978549':
        return replace_word(r,', pronounce,',fragment(''))
    if s=='v00336260':
        return replace_word(r,'; break or crack',fragment(''))
    if s=='v02500902':
        return replace_word(r,' or hear',fragment(''))
    if s=='v01072262':
        return replace_word(r,'compete for something; ',fragment(''))
    if s=='v01354673':
        return replace_word(r,'connect, fasten,',piece('fasten','VB','fasten%2:35:01::'))
    if s=='v00726300':
        return replace_word(r,'attribute or ',fragment(''))
    if s=='v01220885':
        return replace_word(r,'stick or ',fragment(''))
    if s=='v01117484':
        return replace_word(r,'complete',seq(('successfully','RB','successfully%4:02:00::'),('throw','VB','throw%2:35:00::')))
    if s=='v01562733':
        return seq_to_row(r,('bring about','VB','bring_about%2:36:03::'),('a','DT'),('collision','NN','collision%1:11:01::'))
    if s=='v01849746':
        return seq_to_row(r,('approach','VB','approach%2:38:00::'),('in','IN'),('time','NN','time%1:28:00::'))
    if s=='n02674482':
        return replace_word(r,'acetaminophen tablets',seq(('tablets','NNS','tablet%1:06:00::'),('of','IN'),('this','DT'),('analgesic','NN','analgesic%1:06:00::')))
    if s=='n10819755':
        return replace_word(r,'under Marcus Aurelius',seq(('under','IN'),('this','DT'),('emperor','NN','emperor%1:18:00::')))
    if s=='n11237275':
        return replace_word(r,'Pius VI was',seq(('this','DT'),('pope','NN','pope%1:18:00::'),('was','VBD')))
    if s=='n08820121':
        return replace_word(r,'in mainland Canada',seq(('on','IN'),('its','PRP$'),('mainland','NN','mainland%1:17:00::')))
    if s=='n11099085':
        return replace_word(r,'Helen Keller',piece('she','PRP'))

def apply_review(L,current,select,by,g):
    for s in sorted(by):
        if not any(k in g[k] for k in by[s]):continue
        r=current(s)
        alt=deliberate(r,s)
        if alt and alt['links'] and not any(oid(k) in alt['links'] for k in by[s]):select(s,'rewrite','specific-rephrasing',alt)
