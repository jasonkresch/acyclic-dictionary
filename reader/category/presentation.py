"""Reader-facing text and sense links for the two pinned offline templates."""
import json
from pathlib import Path


def coverage_display(html, contextual, forms, word_forms, names=None):
    """Names come from the dictionary payload, including spaces and capitalization."""
    standalone = names is not None
    if standalone:
        start = html.index('const labels=') + len('const labels=')
        end = html.index(';\nconst cvLabel=', start)
        labels = json.loads(html[start:end])
        for i, row in labels.items():
            row.append(names[int(i)])
        html = html[:start] + json.dumps(labels, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + html[end:]
        html = html.replace('const cvLabel=i=>labels[i][0],', 'const cvLabel=i=>labels[i][0],cvName=i=>labels[i][2],')
        html = html.replace('function cvLink(i){cvMove(CV.rows.findIndex(r=>r[0]===i)+1,true)}', '')
    else:
        html = html.replace('const cvLabel=i=>D[i].l,', 'const cvLabel=i=>D[i].l,cvName=i=>D[i].n,')
    # Links work with the keyboard, context menu and Open in New Tab. The full
    # reader handles ordinary clicks in place, preserving its navigation history.
    word = '''function cvWord(i){
 const url=(cvExisting()?'':'Acyclic-Dictionary-Shared.html')+'#'+encodeURIComponent(cvLabel(i));
 const action=cvExisting()?`if(!event.metaKey&&!event.ctrlKey&&!event.shiftKey&&!event.altKey){event.preventDefault();cvLink(${i})}`:'';
 return `<a class="cvWord" href="${esc(url)}" title="${esc(cvGloss(i))}" onclick="event.stopPropagation();${action}">${esc(cvName(i))}</a>`
}
'''
    html = html.replace('function cvPage(){', word+'function cvPage(){')
    html = html.replace('<button title="${esc(cvGloss(r[0]))}" onclick="event.stopPropagation();cvLink(${r[0]})">${esc(cvLabel(r[0]))}</button>', '${cvWord(r[0])}')
    html = html.replace('<strong>${esc(cvLabel(entry[0]))}</strong>', '${cvWord(entry[0])}')
    html = html.replace('.cvGloss strong{font:13px var(--mono);color:#8d481e}', '.cvGloss .cvWord{color:#8d481e}')
    html = html.replace('.cvScroll button{color:var(--teal);', '.cvWord{font:600 14px/1.4 "DMSans",system-ui,sans-serif;color:var(--teal);')
    html = html.replace('.cvScroll table,.cvScroll th{font-size:11px}', '.cvScroll table,.cvScroll th{font-size:11px}.cvScroll .cvWord{font-size:13px}')
    html = html.replace('Ties use the label.', 'Ties are sorted by sense ID.')
    begin = html.index("${full?'Choose a label")
    end = html.index(' Each curve', begin)
    html = html[:begin] + 'Select a word to open its definition${full?"":" in the full dictionary"}. Select the rest of the row to preview that meaning.' + html[end:]
    # Both offline editions render the same expandable row from their own data.
    here = Path(__file__).parent
    inputs = 'const cvContextual=new Set(' + json.dumps(contextual) + ');\n' + (here/'inputs.js').read_text()
    # The inner block measures the usable width after the vertical scrollbar.
    # The table can still scroll horizontally on narrow screens.
    html = html.replace('id="cvScroll"><table>', 'id="cvScroll"><div class="cvViewport"><table>')
    html = html.replace('id="cvBody"></tbody></table></div>', 'id="cvBody"></tbody></table></div></div>')
    assert html.count('class="cvViewport"') == 1
    html = html.replace('</style>', (here/'inputs.css').read_text() + '</style>', 1)
    # Keep the same visible denominator on both coverage pages and in both
    # ranking modes. Only the standalone copy needs to load another document.
    href = ('Acyclic-Dictionary-Shared.html' if standalone else '') + '#view-grammar'
    action = '' if standalone else """onclick="if(!event.metaKey&&!event.ctrlKey&&!event.shiftKey&&!event.altKey){event.preventDefault();pOpen('grammar')}" """
    directory = f'''<div class="cvDirectory"><a href="{href}" {action}>Grammar directory ↗</a>
 <span>{word_forms:,} word forms · {forms:,} total entries</span>
 <p>Every rank assumes you can read the grammar of a definition. These spellings are counted separately from starting senses.</p></div>'''
    head_end = html.index('</div></div>',html.index('<h1>How much can you define?</h1>'))
    html = html[:head_end] + '</div>' + directory + '</div>' + html[head_end+12:]
    html = html[:html.index('function cvFind(value){')] + html[html.index('function cvSave(){'):]
    html = html.replace('function cvPage(){', inputs + 'function cvPage(){')
    html = html.replace("c.free?fmt(c.free)+' model &amp; grammar inputs'", "c.free?cvInputToggle(c)")
    html = html.replace('onclick="cvMove(${k},false)"', 'onclick="cvRowClick(${k})"')
    html = html.replace('${cvStr(rate)}</td></tr>`', '${cvStr(rate)}</td></tr>${!k&&c.free?cvInputPanel(c):""}`')
    html = html.replace("Rank zero includes model and grammar inputs.", "Expand rank zero to see the supplied model and grammar inputs.")
    assert html.count('cvInputPanel(c)') == html.count('cvInputToggle(c)') == 2
    assert all(s in html for s in ('cvName=i=>', '${cvWord(r[0])}', '${cvWord(entry[0])}'))
    return html


def reader_display(html, starts, forms, word_forms, contextual):
    """Keep old bookmarks valid. Present explanations, examples and limits to readers."""
    html = coverage_display(html, contextual, forms, word_forms)

    def section(start, end, replacement):
        nonlocal html
        a = html.index(start)
        b = html.index(end, a)
        html = html[:a] + replacement + html[b:]

    section('function auditReview(row)', 'function auditOptions(', '''function contextExample(row){
 if(!row.review)return '';
 const [,example,reason]=row.review;
 return '<div class="maReview"><b>In context</b> '+(example?esc(example)+' · ':'')+esc(reason)+'</div>'
}
function auditFinding(row){
 if(!row||mode===2)return '';
 const {status,formula,note,page}=row;
 if(!formula&&page!=='audit-grammar')return '';
 const heading=formula?'In symbols':'How it’s used';
 const hide=!formula||MA.words.has(row.target)&&supplements.has(row.target);
 return `<details class="maNote" ${hide?'':'open'}><summary>${heading} · ${MA.status[status]}</summary>
 ${formula?`<div class="kMath">${esc(formula)}</div>`:''}<p>${esc(note)}</p>
 ${contextExample(row)}<small>${pLink(page,MA.pages[page]+' ↗')}</small></details>`
}
''')
    section('<div class="caption">Mathematical kernel · editorial review', '<div class="maTools"><label>Search', '''<div class="caption">Mathematical kernel</div><h1>Words and symbols</h1>
 <p>Explore how a formula can express a meaning, where it needs context and which details English adds. Select a word to see its definition.</p>
 <nav aria-label="Word groups" class="maTabs">${buttons}</nav>
 <p>${grammar?'Select a form to see examples. A symbol can describe one use of a word even when the word has other meanings. For numbers, the notation gives the value. Context tells you whether it represents a date, a quantity or a label.':
 id==='audit-inputs'?'These 31 meanings share 15 definitions made entirely of words marked as grammar. Coverage normally includes all 31 alongside the '+fmt(MA.rows.audit.length)+' English starting senses.':
 'These '+fmt(MA.rows.audit.length)+' starting senses are ordered by how many other meanings depend on them. Downstream counts every dependent sense once. Direct counts only those that use the word in one step.'}</p>
 ${id==='audit-inputs'?auditSensitivity():''}
 <details class="maLegend"><summary>How to read the table</summary><p>${grammar?
 'A formula applies to the use described in its row. Some uses need a condition, such as a specified group of people. A name or part of a longer expression may also appear among the grammar words.':
 'A formula can express the whole meaning under the assumptions shown, or just one part. Some formulas need a reference point, a unit or a group to compare. Where the interpretation is uncertain, the explanation gives the limits. “Words only” means there is no formula here for that meaning.'}</p>
 <p>Each row defines its own symbols. These formulas leave the dependency tree and coverage totals unchanged. ${pLink('math','Explore the kernel ↗')}</p></details>
 ''')
    section('const MA={pages:', ' rows:{},words:', """const MA={pages:{'audit':'Starting words','audit-grammar':'Grammar forms','audit-inputs':'Grammar-only inputs'},
 status:{exact:'Whole meaning',disputed:'Open to interpretation',anchored:'Needs a reference',partial:'Part of the meaning',outside:'Words only',
 formal:'Symbolic use',conditional:'Depends on context',literal:'Number value',grammar:'Grammatical role',lexical:'Word or name',notation:'Symbol or fragment',uncertain:'Uncertain meaning'},
""")
    # Use readable public hashes while continuing to accept existing bookmarks.
    section(" if(k==='coverage')return coverage", " if(k.startsWith('view-')", """ if(k==='coverage')return coverage(first,record);
 k=k.replace(/^view-notation(?=-|$)/,'view-audit');
""")
    for old, new in [
        ('return `<div class="gControls"><input type="search" aria-label="Find a grammar form"',
         'return `${gInventory()}<div class="gControls"><input type="search" aria-label="Find a grammar form"'),
        ('const rows=GR.rows.filter(f=>(!kind||kind===f.kind)',
         """const words=$('gWords').checked,roles=$('gRoles').checked;
 const rows=GR.rows.filter(f=>(!words||gWordForm(f))&&(!roles||gHasRole(f))&&(!kind||kind===f.kind)"""),
        ("P.id?'#view-'+P.id:", "P.id?'#view-'+P.id.replace(/^audit(?=-|$)/,'notation'):"),
        ("'Mathematical audit'", "'Words and symbols'"),
        ("'Mathematical audit · '", "'Words and symbols · '"),
        ('Assessment of possible symbolic readings.', 'Explore meanings and their mathematical notation.'),
        (f'Audit all {starts} starts ↗', 'Starting words in symbols ↗'),
        (f'Audit all {forms:,} forms ↗', 'Grammar in symbols ↗'),
        ('Coverage test ↗', 'Grammar and coverage ↗'),
        ('Test the 31 supplied senses ↗', 'Grammar and coverage ↗'),
        ('Save audit TSV ↓', 'Save grammar table ↓'),
        ('All assessments', 'All uses'),
        ('<label>Assessment', '<label>Use'),
        ('<th>Assessment</th>', '<th>Use</th>'),
        ('Word, label, symbol or reason', 'Word, sense ID or symbol'),
        ('[r.key,r.text,r.formula,r.note,...(r.review||[])]', "[r.key,grammar?'':D[r.target].n,r.text,r.formula,r.note,...(r.review?.slice(1)||[])]"),
        ("pLink(r.target,r.key+' ↗')", "pLink(r.target,(grammar?r.key:D[r.target].n)+' ↗')"),
        ('auditReview(r)', 'contextExample(r)'),
        ('This tests the recorded graph. A single link can carry most of a sense’s reach.', 'One link can connect a word to many other definitions.'),
        ('fewer than the published', 'fewer than the usual'),
        ("'All except '+r.key", "'All except '+D[r.target].n+' · '+r.text"),
        ("pLink(held.target,held.key)", "pLink(held.target,D[held.target].n)"),
        ("byReach.slice(0,top).map(r=>pLink(r.target,r.key))", "byReach.slice(0,top).map(r=>pLink(r.target,D[r.target].n))"),
        ('Review the sense choices and the words treated as grammar before drawing conclusions.', 'Select a word to see its meaning and grammar.'),
        ('Check the English link.', 'How this path works'),
        ('Every recorded lexical path reaches mathematics before we count grammar.', 'Every path through the linked words leads to mathematics.'),
        ('No recorded prerequisites · check for gaps', 'No linked prerequisites'),
        ('Review in context', 'Meaning in context'),
        ('Treat the whole construction as a candidate for review.', 'Read the three words as one phrase.'),
        ('Candidate for this reading only. No substitution has been scored.', 'This notation describes one use of the word.'),
        ('Review grammar on kernel paths', 'Grammar on paths to mathematics'),
        ('<span>Candidate</span>', '<span>Notation</span>'),
        ('The interpretations below are examples for review. None changes the word links.', 'The examples below show what these phrases mean in context.'),
        ('Rows include source tags, reviewed auxiliaries and inferred grammatical forms.', 'The table includes words marked as grammar in the source and additional grammatical forms.'),
        ('Project review', 'Contextual reading'),
        ('Reviewed · uncertain', 'Uncertain reading'),
        ('A project review can also be mistaken.', 'A word may have another plausible reading.'),
        ('senses · 3 editorial additions', 'senses'),
        ('Editorial entry · ', 'Country · '),
        ("+(CR.new.has(i)?'<small>Editorial entry</small>':'')", ''),
        ('Editorial reading', 'Contextual reading'),
        ('A base-ten literal is a candidate for arithmetic. Check for a date, name or identifier before interpreting it as a quantity.', 'The digits give a base-ten number. The surrounding words tell you whether it stands for a quantity, a date or a name.'),
        ('The source assigned a grammar tag. The form may supply lexical content, a name, or part of an idiom. Verify it in the complete gloss.', 'This form can also be a name, a word with its own meaning or part of an idiom. Read the whole phrase to tell which use applies.'),
    ]:
        if old not in html:
            raise ValueError(old)
        html = html.replace(old,new)
    return html


def public_notes(data):
    # Retain the competing interpretations, without the order of the reviews.
    for row in data['senses']:
        row[-1] = row[-1].replace(' Second review — ', ' ')
    for row in data['forms']:
        if row[1] == 'both' and row[-1] == 'Its use in this construction needs review.':
            row[-1] = '“Both” refers to the two together. The surrounding words tell you which two.'
