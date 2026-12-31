"""Replace data and UI in the two verified HTML files, leaving offline assets intact."""
import base64, gzip, hashlib, json, struct, sys
from pathlib import Path

work, dest = map(Path,sys.argv[1:])
root=Path(__file__).parent
dest.mkdir(exist_ok=True,parents=True)
def pinned(name, digest):
    raw=(work/name).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==digest
    return raw.decode()

def explain(text):
    def swap(a,b):
        nonlocal text
        assert text.count(a)==1,a
        text=text.replace(a,b)
    swap("'Initial inputs'", "c.free?fmt(c.free)+' model &amp; grammar inputs':'No inputs'")
    swap("'Move the slider, select a percentage or choose a row.'",
         """c.free?`Before the first English sense, ${fmt(c.free)} supplied model and grammar entries unlock ${fmt(c.v[0]-c.free)} more senses.`:'All inputs are ranked. Move the slider to supply the first sense.'""")
    swap('Rank zero supplies the model and grammar-only entries.', 'Rank zero includes model and grammar inputs. Examples never count as prerequisites.')
    return text

full=pinned('prior.html','e6bf33683785e27bd91241bd92807b607312eaa9d84203f31b569a792ad0c5c6')
table=pinned('prior-table.html','fa759b15134b1f233523269a2e73217a09f1d98fabbac754e3b6f4263fd21a5c')
start=full.index('id="dataset">')+len('id="dataset">')
end=full.index('</script>',start)
js=full[end:full.index('// One graph serves')]+(root.parent/'app.js').read_text()+'\nboot();\n</script></body></html>\n'
prefix=full[:start].replace('</style></head>',(root/'illustration.css').read_text()+'</style></head>')
assert '.exampleTitle' in prefix
payload=base64.b64encode((work/'data.gz').read_bytes()).decode()
data='\n'.join(payload[k:k+64000] for k in range(0,len(payload),64000))
(dest/'Acyclic-Dictionary-Shared.html').write_text(prefix+'\n'+data+'\n'+explain(js))

with gzip.open(work/'data.gz','rb') as stream:
    coverage=json.loads(stream.read(struct.unpack('<I',stream.read(4))[0]))['coverage']
terminal={i for i,*rest in coverage['terms']}
labels={}
with (work/'input.jsonl').open() as f:
    for i,line in enumerate(f):
        if i in terminal:
            row=json.loads(line)
            labels[i]=[row[0],row[4]]
def literal(x):
    return json.dumps(x,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c')
table=table[:table.index('CV.all={current:')]+'CV.all={current:'+literal(coverage)+'};CV.n='+str(coverage['all'][-1])+';\nconst labels='+literal(labels)+';\n'+table[table.index('const cvLabel='):]
(dest/'Acyclic-Dictionary-Shared-Coverage.html').write_text(explain(table))
