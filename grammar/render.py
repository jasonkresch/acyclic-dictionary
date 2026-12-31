"""Render a local grammar reader and a GitHub-readable guide from frozen results."""
import csv
from html import escape
import json
from pathlib import Path
import sys
import urllib.parse

base = Path(__file__).resolve().parent
scratch, out = map(Path,sys.argv[1:])
def read(path):
    return json.loads(path.read_text(encoding='utf8'))
def tsv(path):
    with path.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f,delimiter='\t'))
def save(path, text):
    path.write_text(text, encoding='utf8')

source = read(scratch/'notices.json')
stats = read(out/'summary.json')
counts = read(scratch/'counts.json')
models = {}
rows = {r.pop('id'):r for r in tsv(base/'senses.tsv')}
for k in rows:
    rows[k]['count'] = counts[k][0]
for r in tsv(out/'examples.tsv'):
    t = r['definition']
    # JavaScript string offsets count UTF-16 units.
    unit = lambda i: len(t[:int(i)].encode('utf-16-le'))//2
    rows[r['grammar_id']]['sample'] = [r['sense'],unit(r['start']),unit(r['end']),t]
for key in stats['models']:
    model = read(scratch/(key+'.json'))
    models[key] = {k:model[k] for k in ('order','starts','mandatory','levels','selected','returns',
                                         'word_starts','lower','word_lower','needs')}
wanted = {k for r in rows.values() for k in r['requires'].split() if k not in rows and k not in ('|','-')}
lex = {}
with (scratch/'reader.jsonl').open(encoding='utf8') as f:
    for line in f:
        name, _, _, gloss, *_ = json.loads(line)
        if name in wanted:
            lex[name] = gloss
assert wanted == set(lex)
data = json.dumps(dict(rows=rows,models=models,stats=stats,lex=lex), ensure_ascii=False, separators=(',',':'))
notices = '\n\n'.join(k+'\n\n'+v for k,v in source.items() if k.startswith(('Princeton','WordNet','Gloss')))
save(out/'NOTICE.txt', notices+'\n')
html = (base/'template.html').read_text(encoding='utf8')
html = html.replace('@@DATA@@',data.replace('<',r'\u003c')).replace('@@NOTICES@@',escape(notices))
save(out/'Grammar.html',html)

model = models['matched']
link = 'https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#'
def fmt(g):
    if g in rows:
        r = rows[g]
        return f"[{r['form']} · {r['reading']}](#{g})"
    return f"[{g}]({link}{urllib.parse.quote(g)})"
def why(g):
    if rows[g]['requires']=='-':
        return 'No decomposition supplied'
    if g in model['mandatory']:
        return 'Every option returns to this sense'
    return 'Breaks a cycle in this order'
def span(a):
    return ' · '.join(map(fmt,a))
starts = set(model['starts'])
by_word = {}
for g,r in rows.items():
    by_word.setdefault(r['form'],[]).append(g)
guide = ['# Grammar by meaning','',
         'Look up a spelling or follow the teaching order. A link such as **person_s1** opens the ordinary dictionary. Each **g** number identifies one grammatical meaning. Examples illustrate a use and add no prerequisites.','',
         '[Starting meanings](#starting-meanings) · [Teaching order](#teaching-order) · [Assumptions and counts](../README.md) · [Offline reader](Grammar.html)','',
         '## Index','']
for first in sorted({f[0] for f in by_word}):
    guide.extend(['**'+first.upper()+'**  '+ ' · '.join(f'[{w}](#{by_word[w][0]}) ({len(by_word[w])})' for w in sorted(by_word) if w.startswith(first)), ''])
guide += ['## Starting meanings','',
          'This order follows ordinary word definitions and counts grammar links with a proposed reading. It leaves unresolved uses open. The same spelling may appear more than once.',
          'Only {:,} of {:,} occurrences of listed spellings have proposed links.'.format(stats['tokens']['single']+stats['tokens']['context'],stats['tagged']-stats['tokens']['outside']), '',
          '| Meaning | Why it starts here |','|---|---|']
guide += [f'| {fmt(g)} | {why(g)} |' for g in model['starts']]
guide += ['','## Teaching order','']
for step,g in enumerate(model['order'],1):
    r = rows[g]
    kind = 'Starting sense' if g in starts else f"Level {model['levels'][g]}"
    guide += [f'### {g}', '', f"**{step}. {r['form']} · {r['reading']}** &nbsp; {kind}", '',
              r['definition'], '', '> '+r['example'], '']
    if r['note']:
        guide += [r['note'], '']
    if model['selected'][g]:
        guide += ['**Learn first** &nbsp; '+span(model['selected'][g]),'']
    else:
        guide += ['**Starting sense** &nbsp; '+why(g),'']
    if model['returns'].get(g):
        guide += ['**One circular route** &nbsp; '+' → '.join(map(fmt,model['returns'][g][0])),'']
    nxt = [v for v in model['order'] if g in model['selected'][v]]
    if nxt:
        guide += ['**Uses this sense** &nbsp; '+span(nxt),'']
    others = [v for v in by_word[r['form']] if v!=g]
    if others:
        guide += ['**Other readings** &nbsp; '+span(others),'']
    if step % 15 == 0:
        guide += ['[Index](#index) · [Starting meanings](#starting-meanings)','']
save(out/'Guide.md','\n'.join(guide))
