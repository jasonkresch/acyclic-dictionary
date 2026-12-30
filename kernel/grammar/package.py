"""Attach grammar and field notes to the frozen Paths reader. No lexical construction."""
import hashlib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "73214f452414c43ae3d9024d3046bd120a35173f08982c71963bed6b46c5d756"


def package(source, dest):
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE:
        raise ValueError("Expected the archived Paths edition")
    html = raw.decode()
    shell, js = html.rsplit("<script>", 1)

    def once(before, after):
        nonlocal js
        if js.count(before) != 1:
            raise ValueError(before)
        js = js.replace(before, after)

    once(" pExamples();", " pExamples();gInit();fieldInit();")
    once(" if(P.id)return pExtraPage();", """ if(gIs(P.id))return gPage();
 if(P.id==='fields')return fieldPage();
 if(P.id)return pExtraPage();""")
    once("pEnglish(false);P.id=id", "pEnglish(id==='grammar-en'||id.startsWith('form-en-'));P.id=id")
    once("??byLabel.get('pressure_s1'),first", "??byLabel.get('electron_s1'),first")
    once(" if(P.english)return D[x].d;\n return P.direct.has(x)?['math',...rDeps(x)]:rDeps(x)",
         """ const ds=P.english?D[x].d:rDeps(x);
 const extra=[];
 if(!P.english&&P.direct.has(x))extra.push('math');
 if(!P.english&&FP.notes.has(x))extra.push('fields');
 if(gLive(x))extra.push(gHub());
 return extra.length?[...extra,...ds]:ds""")
    once("function pOutput(x){", "function pOutput(x){\n if(gIs(x))return gUsers(x);")
    once("(!P.english&&pWord(j)&&P.direct.has(j)&&!pCount(j))", "(pWord(j)&&!pCount(j))")
    once("   if(x==='math'||x.startsWith('part-'))",
         """   if(gIs(x))return ['grammar','¶ Grammar','English reading rules and tagged spans'];
   if(x==='fields')return ['model','Ψ Field laws','Supplementary physics annotation'];
   if(x==='math'||x.startsWith('part-'))""")
    once("const title=pWord(x)?P.english?", """const title=gIs(x)?(pExtra(x).form?'Active uses of this form':'Uses of grammar'):x==='fields'?'Entries with field notes':pWord(x)?P.english?""")
    once("kind==='in'&&pWord(x)&&!P.english&&P.direct.has(x)?(n===1?'∑':fmt(n-1)+' + ∑'):fmt(n)",
         "kind==='in'&&pWord(x)&&n?gInputLabel(x):fmt(n)")
    once("""<button class="tool" onclick="pOpen('nand')">NAND</button>""",
         """<button class="tool gBadge" onclick="pOpen(gHub())">¶ Grammar</button>
 <button class="tool fxButton" onclick="pOpen('fields')">Ψ Particles</button>
 <button class="tool" onclick="pOpen('nand')">NAND</button>""")
    once("${pFormula(i)}</div></div>", "${pFormula(i)}${gWord(i)}${mode===2?'':gSmallProbe(i)}</div></div>${fieldNote(i)}")
    js = js.replace("else out+=k===5?", "else out+=k===3&&page==='explore'?gInline(i,text.slice(a,b)):k===5?", 1)
    once("return D[x].s?['start'", """if(gLive(x))return ['grammar','¶ Grammar only','All recorded inputs are grammar tags'];
   return D[x].s?['start'""")
    once("The kernel badge adds no word", "A category badge adds no word")
    once("Each formula links to the kernel once.",
         """The numbers on word nodes count earlier senses. Category markers count separately. ¶ Grammar opens the tagged English spans. A form card filters to active users of that spelling. Reference glosses remain searchable. Ψ Particle physics opens supplementary equations, including notes on historical readings. These links add no lexical inputs.</p><p>Each formula links to the kernel once.""")
    once("The annotation treats “worth” as grammar.", "The annotation treats “worth” as grammar. Counting grammar as another input leaves ${GR.remaining.length} of the ${P.catalog.get('only').length} cases. ${pLink('grammar','Review the grammar tags ↗')}")
    once("Every recorded path reaches mathematics.", "Every recorded lexical path reaches mathematics before we count grammar.")
    additions = "\n".join((HERE / f).read_text() for f in ("grammar.js", "directory.js", "particles.js"))
    once("\nboot();", "\n" + additions + "\nboot();")
    css = (HERE / "reader.css").read_text()
    shell = shell.replace("<title>Paths ·", "<title>Grammar and physics ·")
    result = shell.replace("</style>", css + "\n</style>", 1) + "<script>" + js
    for key in ("dataset", "atlasData", "kernelData", "reductionData"):
        marker = 'id="' + key + '">'
        if html.split(marker)[1].split('</script>')[0] != result.split(marker)[1].split('</script>')[0]:
            raise ValueError(key)
    dest.write_bytes(result.encode())
    print(dest.name, hashlib.sha256(result.encode()).hexdigest())


if __name__ == "__main__":
    paths = list(map(Path, sys.argv[1:]))
    package(*(paths or [ROOT / "dictionary" / f"Acyclic-Dictionary-{v}.html" for v in ("Paths", "Structure")]))

