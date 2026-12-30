"""Attach the Paths viewer to the published Study III artifact. No construction step."""
import hashlib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "0e65f2d025d040d68e7a2e00e8209ea0c0115f428fc6ef86335991e2c8d84819"


def package(source, dest):
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE:
        raise ValueError("Use the frozen Study III HTML")
    html = raw.decode()
    shell, js = html.rsplit("<script>", 1)

    def once(before, after):
        nonlocal js
        if js.count(before) != 1:
            raise ValueError(before)
        js = js.replace(before, after)

    def splice(start, end, replacement=""):
        a = js.index(start)
        b = js.index(end, a)
        once(js[a:b], replacement)

    # Hashes and in-page history represent the reading layer as well as the entry.
    once("await rInit();", "await rInit();pInit();")
    splice(" if(doi!==undefined)go(cur,true);", " }catch(e){console.error(e);", " pRoute(location.hash);\n")
    once("function go(i,first=false,record=true){if(!ready||!D[i])return;",
         "function go(i,first=false,record=true){if(!ready||!D[i])return;P.id=null;")
    splice(" if(record&&trail[position]", " historyList=[i,", " pTrack(first,record);\n")
    splice(" const h='#'+encodeURIComponent(D[i].l);", " if($('mainFind').querySelector")
    splice("function walk(dir)", "function randomEntry()")
    once("if(m===2)symbols();mode=m;", "if(m===2){symbols();P.id=null}mode=m;P.views.clear();")
    once("page==='kernel'?'#kernel':'#'+encodeURIComponent(D[cur].l)", "page==='kernel'?'#kernel':pHash()")
    once("p==='kernel'?'#kernel':'#'+encodeURIComponent(D[cur].l)", "p==='kernel'?'#kernel':pHash()")
    once("function entry(){", "function entry(){\n if(P.id)return pExtraPage();")
    splice(" const prev=ib('left','walk(-1)", " const selector=mode===2?")
    once('selector+(r.s?\'<span class="pill flag">Starting sense</span>', 'selector+(r.s?\'<span class="pill flag">English start</span>')
    splice(" let body=(r.s?", " if(mode!==2&&ex.length)", """ let body=r.s?'<p class="note">The English chain stops here. <button class="link" onclick="walkCycle('+i+')">See the cycle this breaks</button></p>':'';\n""")
    splice(" $('page').innerHTML='<div class=\"spread\"><article class=\"entry\">'", "function licenses()",
           " pWordPage(i,intro,body,metrics,other)\n}\n")
    splice('function mapShell()', 'function noBig()')
    once("level(c.clientWidth<455?1:2)", "level(1)")
    splice("function fitTree(force=", "let resizeId=0;")
    splice('<h3>Reading a tree</h3>', '<h3>What is uncertain?</h3>',
           '<h3>Reading a tree</h3><button class="link" onclick="pHelp()">See both directions and the endpoint symbols</button>')
    additions = "\n".join((HERE / name).read_text() for name in ("paths.js", "examples.js", "view.js"))
    once("\nboot();", "\n" + additions + "\nboot();")
    shell = shell.replace("<title>Physical reduction · Acyclic Dictionary</title>", "<title>Paths · Acyclic Dictionary</title>")
    css = (HERE / "paths.css").read_text()
    result = shell.replace("</style>", css + "\n</style>", 1) + "<script>" + js
    for key in ("dataset", "atlasData", "kernelData", "reductionData"):
        marker = 'id="' + key + '">'
        if html.split(marker)[1].split('</script>')[0] != result.split(marker)[1].split('</script>')[0]:
            raise ValueError(key)
    dest.write_bytes(result.encode())
    print(dest.name, hashlib.sha256(result.encode()).hexdigest())


if __name__ == "__main__":
    paths = list(map(Path, sys.argv[1:]))
    package(*(paths or [ROOT / "dictionary" / f"Acyclic-Dictionary-{v}.html" for v in ("Reduction", "Paths")]))

