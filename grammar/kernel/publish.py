"""Make an offline lesson reader and review tables from one verified order."""
import base64
from collections import Counter, defaultdict
import gzip
import hashlib
from html import escape
import json
from pathlib import Path
import sys
import struct
import shutil
from audit import tsv, table, save, read, HERE, GRAMMAR
sys.path.insert(0,str(GRAMMAR.parent/'reader'))
from reach import reach


def put(x, buf):
    assert x>=0
    while x>=128:
        buf.append((x & 127) | 128)
        x >>= 7
    buf.append(x)


def clean(s):
    return s.replace('|','&#124;').replace('\n',' ').strip()


def main(source, run):
    out=HERE/'results'
    out.mkdir(exist_ok=True)
    stats=read(run/'checked.json')
    save(out/'comparison.json',stats)
    source_dir=run/'guarded'/'matched'
    selected=list(tsv(source_dir/'order.tsv.gz'))
    proof=read(source_dir/'proof.json')
    for m in ('matched','all_readings'):
        folder=run/'guarded'/m
        if m=='matched':
            shutil.copyfile(folder/'order.tsv.gz',out/'lessons.tsv.gz')
        with (out/(m+'.json.gz')).open('wb') as f:
            with gzip.GzipFile(filename='',mode='wb',mtime=0,fileobj=f,compresslevel=9) as z:
                z.write((folder/'proof.json').read_bytes())
    info={r['id']:r for r in tsv(GRAMMAR/'senses.tsv')}
    names=[]; pos=[]; texts=[]; records=[]; spans={}; original=[]
    for line in (source/'reader.jsonl').open(encoding='utf8'):
        k,p,rec,t,_,_,tok,_=json.loads(line)
        names.append(k);pos.append(p);texts.append(t);records.append(rec)
        if rec not in spans:
            spans[rec]=tok
    display=read(source/'display.json')
    titles=display['titles']
    for k,r in info.items():
        names.append(k);pos.append('grammar');titles.append(r['form'])
        texts.append(r['definition']);records.append(None)
    original=texts.copy()
    idx={k:j for j,k in enumerate(names)}
    N=len(idx)
    assert N==len(selected)==len(names)
    additions={f:list(tsv(HERE/(f+'.tsv'))) for f in ('meanings','ordinary')}
    role={}; mark=defaultdict(dict)
    for r in tsv(source/'occurrences.tsv'):
        mark[int(r['record'])][int(r['start'])]=idx[r['grammar_id']]+2 if r['grammar_id'] else int(r['rule']!='outside')
    aliases=defaultdict(list)
    for k,r in info.items():
        aliases[r['form']].append(idx[k])
    notes={}; source_gloss={}; flags=[0]*N; route=['']*N
    details={}; order=[]; deps=[None]*N; levels=[None]*N
    inputs={r['label']:r['group'] for r in tsv(GRAMMAR.parent/'results/category/inputs.tsv')}
    starts={r['label'] for r in tsv(GRAMMAR.parent/'results/category/starts.tsv')}
    grammar=set(info)
    changed=set()
    for step,r in enumerate(selected,1):
        i=idx[r['id']];k=names[i]
        order.append(i)
        assert int(r['step'])==step
        deps[i]=[idx[j] for j in r['requires'].split()]
        levels[i]=int(r['level'])
        m=r['route'];route[i]=m
        flags[i]=int(r['via_ambiguous'])+2*int(r['via_outside'])+4*(m=='seed')+8*(m=='input')
        if k in grammar:
            details[i]=[info[k]['reading'],info[k]['example']]
            if info[k]['note']:
                notes[i]=info[k]['note']
        if m.split(':')[0] in additions:
            group,n=m.split(':')
            alt=additions[group][int(n)-1]
            assert k==alt['id']
            texts[i]=alt['definition']
            source_gloss[i]=original[i]
            notes[i]=alt['note']
            changed.add(k)
        if k in inputs and m=='input':
            role[i]=inputs[k]
    counts=reach(deps,order)
    ordered=sorted((i for i in order if flags[i]&4),key=lambda i:(-counts[i],names[i]))
    num=len(ordered)
    strict=[i for i in order if not flags[i]&3]
    # Verify the complete order by propagating startup requirements. Hidden
    # assumptions have their own flags and are never charged to another word.
    seed_bits={i:1<<j for j,i in enumerate(ordered)}
    needed=[0]*N
    bysize=[0]*(num+1); strictsize=bysize.copy()
    for i in order:
        need=seed_bits.get(i,0)
        for dep in deps[i]:
            assert levels[dep]<levels[i]
            need |= needed[dep]
        needed[i]=need
        bysize[need.bit_length()]+=1
        if not flags[i]&3:
            strictsize[need.bit_length()]+=1
    for j in range(1,num+1):
        bysize[j]+=bysize[j-1];strictsize[j]+=strictsize[j-1]
    assert bysize[-1]==N and strictsize[-1]==len(strict)
    table(out/'coverage.tsv',['rank','id','form','downstream','available','fraction','without_open_tags'],
          [[0,'','Models and assumed readings','',bysize[0],bysize[0]/N,strictsize[0]]]+
          [[j,names[i],titles[i],counts[i],bysize[j],round(bysize[j]/N,8),strictsize[j]] for j,i in enumerate(ordered,1)])
    selected_starts={names[i] for i in ordered}
    curriculum=grammar|starts|changed|selected_starts
    table(out/'kernel.tsv',['step','id','word','reading','level','status','prerequisites','definition','example','note','reaches','open_tags_on_path'],
          ((step,names[i],titles[i],details.get(i,[pos[i]])[0],levels[i],
            'start' if flags[i]&4 else 'derived',' '.join(names[j] for j in deps[i]),texts[i],
            details.get(i,['',''])[1],notes.get(i,''),counts[i],int(bool(flags[i]&3)))
            for step,i in enumerate(order,1) if names[i] in curriculum))
    supplied=sorted((i for i in order if flags[i]&8),key=lambda i:(role[i],-counts[i]))
    def link(k):
        return ('['+k+'](' + ('#'+k if k in curriculum or k in inputs and k in {names[v] for v in supplied}
                else 'https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#'+k) + ')')
    lines=['# The English kernel','','[How the count works](../README.md) · [Grammar index](#grammar-index) · [English starts](#english-starts) · [Model inputs](#model-inputs) · [Open the offline reader](Kernel.html)','',
           'Select a meaning to read its explanation and follow earlier lessons. Ordinary meanings end in **s** followed by a number. Grammar meanings use **g**. Links to words outside this guide open the original dictionary. The offline reader contains the entire selected order.', '',
           '## English starts','',
           'A learner receives these meanings first in this solution. The rank counts other meanings that reach this one along any path. A common descendant counts once. The explanations on starting entries are teaching aids. They are not assumed to teach those inputs from nothing.', '',
           '| Rank | Word | Reading | Reach |','|---:|---|---|---:|']
    for j,i in enumerate(ordered,1):
        lines.append(f"| {j} | [{clean(titles[i])}](#{names[i]}) | {clean(details.get(i,[pos[i]])[0])} | {counts[i]:,} |")
    lines+=['','## Grammar index','','Each number counts distinct proposed readings of that spelling.','']
    for initial in sorted({f[0] for f in aliases}):
        lines.extend(['**'+initial.upper()+'** &nbsp; '+' · '.join(f'[{w}](#{names[aliases[w][0]]}) ({len(aliases[w])})' for w in sorted(aliases) if w.startswith(initial)),''])
    lines+=['## Model inputs','','These are additional givens. Their full formulas and qualifications are in the offline reader.','']
    for i in supplied:
        lines.extend(['### '+names[i],'',f'**{titles[i]}** · {role[i]}','',clean(texts[i]),''])
    lines.extend(['## Lessons','','“Open” indicates an ambiguous or out-of-inventory tag somewhere along the chosen path. An unmarked path still depends on the correctness of each proposed analysis.',''])
    for i in order:
        k=names[i]
        if k not in curriculum:
            continue
        level='Start' if flags[i]&4 else 'Level '+str(levels[i])
        form=titles[i]
        title='**'+form+'** · '+details.get(i,[pos[i]])[0]+' · '+level+(' · Open' if flags[i]&3 else '')
        lines.extend(['### '+k,'',title,'',clean(texts[i]),''])
        if k in grammar:
            lines.extend(['> '+details[i][1],''])
        if deps[i]:
            lines.extend(['**Learn first** &nbsp; '+' · '.join(link(names[j]) for j in deps[i]),''])
        if notes.get(i):
            lines.extend([clean(notes[i]),''])
        if k in grammar and len(aliases[form])>1:
            lines.extend(['**Other uses** &nbsp; '+' '.join('['+str(s+1)+'](#'+names[q]+')' for s,q in enumerate(aliases[form]) if q!=i),''])
    (out/'Guide.md').write_text('\n'.join(lines),encoding='utf8')
    # Encode the lesson graph in columns. Each stored definition is shared
    # where its wording, links and residual tags coincide.
    columns=[]; ids=[]; title_exceptions={}; pos_index=sorted(set(pos))
    data=[]; definition_id={}; unique=[]; links=bytearray(); full_links=0
    for i,k in enumerate(names):
        if k.rsplit('_',1)[0].replace('_',' ')!=titles[i]:
            title_exceptions[i]=titles[i]
        record=records[i]
        base=route[i]=='reader' and record is not None
        sig=(record,tuple(deps[i]),names[i] in display['notation']) if base else ('edit',i)
        if sig not in definition_id:
            n=definition_id[sig]=len(unique)
            unique.append(texts[i])
            spans_out=[]
            shown=set()
            if base:
                for a,b,refs,t,_ in spans[record]:
                    if t==3 and a in mark.get(record,{}) and names[i] not in display['notation']:
                        target=mark[record][a]
                    elif t==0 and refs:
                        eligible=[j for j in refs if j in deps[i]]
                        if not eligible:
                            continue
                        target=eligible[0]+2
                    else:
                        continue
                    if target>=2:
                        assert target-2 in deps[i]
                        shown.add(target-2)
                    spans_out.append((a,b,target))
            put(len(spans_out),links)
            off=0
            for a,b,target in spans_out:
                assert a>=off and b>a
                put(a-off,links);put(b-a,links);put(target,links)
                off=b
            more=[j for j in deps[i] if j not in shown]
            put(len(more),links)
            for j in more:
                put(j,links)
        full_links+=len(deps[i])
        ids.append(definition_id[sig])
    for col in [ids, [pos_index.index(p) for p in pos], levels, flags, counts]:
        buf=bytearray()
        for n in col:
            put(n,buf)
        columns.append(buf)
    data=dict(labels=names, gloss=unique, pos=pos_index, names=title_exceptions,
              details=details, notes=notes, old=source_gloss, licences=read(source/'notices.json'),
              notation={idx[k]:v for k,v in display['notation'].items()},
              role=role, start=ordered, given=supplied, ordinary=[idx[k] for k in sorted(starts)],
              totals=bysize, clean=strictsize, edges=full_links, openings=[idx[k] for k in info],
              eligible=stats['guarded']['matched']['lower'])
    meta=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode('utf8')
    raw=struct.pack('<I',len(meta))+meta+b''.join(columns)+links
    packed=base64.b64encode(gzip.compress(raw,compresslevel=7,mtime=0)).decode('ascii')
    template=(HERE/'kernel-template.html').read_text(encoding='utf8')
    assert template.count('@@PAYLOAD@@')==1
    (out/'Kernel.html').write_text(template.replace('@@PAYLOAD@@',packed),encoding='utf8')
    print('Reader',N,'meanings,',full_links,'edges,',len(unique),'text records,',len(packed),'encoded bytes')
    print('Starts',num,'models',len(supplied),'no flagged ancestors',len(strict))
    assert len({i for i,d in enumerate(deps) if not d})==num+len(supplied)
    assert full_links==stats['guarded']['matched']['edges']
    assert len(supplied)==52 and selected_starts==set(proof['starts'])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
