"""Produce a readable companion to the full sense ledger on GitHub."""
from pathlib import Path
import json,csv,sys,html
folder=Path(sys.argv[1])
rows=list(csv.DictReader((folder/'senses.tsv').open(encoding='utf8'),delimiter='\t'))
def e(x):
    return html.escape(str(x),quote=False).replace('|','&#124;').replace('\n',' ')
report=['# English and formal readings','','This list covers every recorded expression. The [complete ledger](senses.tsv) also includes every entry without a proposal. Candidate equivalence is provisional. The first column gives the permanent sense label. The second preserves the selected English wording. Each formula uses the [module key](../../kernel/construction/kernel.json). Click the heading list in GitHub to jump to a group.','']
groups=[('derived','Derived candidates'),('primitive','Direct mappings'),('hold','Held for review'),('anchored','Candidates with additional anchors'),('partial','Partial translations')]
for k,name in groups:
    items=sorted((r for r in rows if r['assessment']==k),key=lambda r:r['label'])
    if not items:continue
    report+=['## '+name+' ('+str(len(items))+')','','| Sense | English | Notation | Terms and interpretation |','| --- | --- | --- | --- |']
    for r in items:
        desc='<br>'.join(filter(bool,[e(r['requires']).replace(' ',', '),e(r['anchors']),e(r['reason']),e(r['audit'])]))
        report+=['| <code>'+e(r['label'])+'</code> | '+e(r['english'])+' | '+e(r['formula'])+' | '+desc+' |']
    report+=['']
report+=['This project uses Princeton WordNet 3.0 and the Princeton WordNet Gloss Corpus. See [source credits and terms](../../dictionary/SOURCES.md).','']
(folder/'catalogue.md').write_text('\n'.join(report),encoding='utf8')
