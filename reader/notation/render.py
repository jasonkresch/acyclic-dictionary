"""Layer notation and optional navigation over a verified, immutable graph."""
import csv
import hashlib
import json
import sys
from pathlib import Path

home = Path(__file__).resolve().parent
work, dest = map(Path, sys.argv[1:])

def verified(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Unexpected input {path}")
    return raw.decode()

html = verified(work / 'prior.html', '98beccac39772d12209de80cc909ded1913c8be9237b5a974bbbb40b9e74f10f')
tsv = verified(home.parents[1] / 'results/kernel-1/senses.tsv', '66dbeb1ed3c0707b3c28502764201a27de8bae7bfb79819683aee99e4c4ac72b')
archive = {r['label']:r for r in csv.DictReader(tsv.splitlines(), delimiter='\t', quoting=csv.QUOTE_NONE)
           if r['formula'] and r['assessment'] in ('partial','anchored') and r['review']=='formula'}
notes = json.loads((home/'readings.json').read_text())
links = {}
with (home/'links.tsv').open() as f:
    for label, start, end, text, target in list(csv.reader(f, delimiter='\t'))[1:]:
        links.setdefault(label, []).append([int(start), int(end), text, target])

# Use the exact spelling-sense and unchanged English. Never replace a graph formula.
main, restored, seen = 0, 0, set()
with (work/'live.jsonl').open() as f:
    for line in f:
        row = json.loads(line)
        label, text = row[0], row[4]
        seen.add(label)
        if row[7]:
            main += 1
            assert label not in notes
        elif label in archive and label not in notes and text == archive[label]['english']:
            r = archive[label]
            notes[label] = dict(formula=r['formula'], note=r['reason'], review=r['audit'],
                                modules=r['requires'].split(), anchors=r['anchors'].split(' · ') if r['anchors'] else [],
                                source='kernel-1', scope=r['assessment'])
            restored += 1
        for a,b,word,target in links.get(label,[]):
            assert text[a:b] == word and len(text[:b].encode('utf-16-le')) == 2*b, label
            assert target == '?' or target.split('_s')[0] == word.lower()
assert set(notes) | set(links) <= seen
assert main==1101 and restored==18 and len(notes)==52
print(f'{main} existing formulas, {restored} recovered, {len(notes)-restored} new or expanded')
print(f'{sum(len(v) for v in links.values())} optional word links across {len(links)} entries')

# The source reader contains the shared offline shell and the kernel / grammar pages.
# Keep the packed dictionary byte-for-byte intact, including the graph and coverage.
def insert(before, after):
    global html
    assert html.count(before)==1, before
    html = html.replace(before,after)

def literal(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
html = html[:html.index('// One graph serves')]
insert('${hub?`<div class="pShortcuts">', '${hub||module?notationIndex(x):\'\'}\n ${hub?`<div class="pShortcuts">')
insert('<div class="pShortcuts">${tryWords}', '${f?grammarReadings(f.key):\'\'}<div class="pShortcuts">${tryWords}')
insert('</style></head>', (home/'notation.css').read_text()+'</style></head>')
html += 'const readerNotes='+literal(dict(notes=notes,links=links))+';\n'
html += (home.parent/'app.js').read_text()+'\nboot();\n</script></body></html>\n'
dest.parent.mkdir(parents=True,exist_ok=True)
dest.write_text(html)
