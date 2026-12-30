"""The formal grammar is the whitelist below. Parse only. Never run the text."""
import ast, re

kernel = [dict(id=m,name=n,operators=o,description=d) for m,n,o,d in [
('identity','Identity','= ≠','Identity of values of the same sort. Inequality is the complementary comparison.'),
('logic','Logic','¬ ∧ ∨ ⇒ ⇔ ∀ ∃ ∃!','Classical two-valued logic. B is truth, W a nonempty space of admissible valuations. Propositions are truth functions on W. Quantification is over the displayed domain.'),
('predicates','Predication','P(x) ⟨x ⊢ P⟩','A unary predicate maps an object to a truth value. A copular clause has two ordered slots, subject and predicate, and takes the truth value of their application.'),
('sets','Membership and sets','∈ ⊆ ∪ ∩ ∖ # {…}','Extensional sets over a specified universe. Inclusion allows equality. # counts distinct elements. Comprehension filters a given domain.'),
('relations','Relations and tuples','⟨x, y⟩ R(x,y) f(x) × R⁺','Ordered pairs, binary relation graphs, maps and nonempty finite paths. R⁺ is transitive closure. Application uses the displayed argument order.'),
('arithmetic','Arithmetic','ℤ ℚ ℝ + − · / ^ |·| ⌊·⌋','Integer, rational and real scalars with ordinary field arithmetic where defined. Decimals are exact literals. Ordered arithmetic expressions keep operand positions before evaluation.'),
('order','Order','< ≤ > ≥','Usual scalar order or a specified strict linear order. Index domains may be finite or countably infinite.'),
('analysis','Real analysis','lim log₁₀ inf sup','Punctured real limits must exist and be finite. Undefined limits fail the defining test. Base-ten logarithms have positive arguments. Bounds are taken over the stated set.'),
('geometry','Euclidean geometry','E E² ⟨·,·⟩ d ∥·∥ ∂','Euclidean coordinates of a fixed common finite dimension, vectors with inner product, metric, point-to-set distance by infimum, and topological boundary. E² and E³ fix dimension.')
]]
FAMILY={x['id'] for x in kernel}
# Base types. Structural lambda, domain U, punctuation and field names are free.
SORT={
 'U':('U',''), 'B':('𝔹','logic'), 'W':('W','logic'), 'Prop':('Prop','logic predicates'),
 'Quant':('Pred→𝔹','predicates logic relations'), 'Pred':('Pred','predicates'), 'Clause':('Clause','predicates relations'),
 'S':('𝒫(U)','sets'), 'QS':('𝒫(ℚ)','sets arithmetic'), 'RS':('𝒫(ℝ)','sets arithmetic'),
 'Z':('ℤ','arithmetic'), 'R':('ℝ','arithmetic'), 'Q':('ℚ','arithmetic'),
 'Expr':('Expr','arithmetic relations'), 'Rel':('Rel','relations sets'),
 'Map':('U→U','relations'), 'Val':('U→ℝ','relations arithmetic'),
 'I':('I','order'), 'Seq':('Seq','order arithmetic'), 'Fun':('J→ℝ','analysis relations arithmetic'),
 'J':('J','analysis arithmetic'),
 'E':('E','geometry'), 'E2':('E²','geometry'), 'E3':('E³','geometry'),
 'Shape':('𝒫(E)','geometry sets'), 'Plan':('𝒫(E²)','geometry sets'), 'Solid':('𝒫(E³)','geometry sets'),
}
# Callable symbols and operators.
OP={
 'iff':('⇔','logic',2),'imp':('⇒','logic',2),
 'pair':('⟨{}, {}⟩','relations',2), 'atom':('⟨{} ⊢ {}⟩','predicates relations',2),
 'plus':('⟦{} + {}⟧','arithmetic relations',2), 'minus':('⟦{} − {}⟧','arithmetic relations',2),
 'times':('⟦{} · {}⟧','arithmetic relations',2), 'cart':('×','sets relations',2),
 'size':('#({})','sets arithmetic',1), 'sub':('⊆','sets',2),
 'closure':('{}⁺({}, {})','relations',3),
 'union':('∪','sets',2), 'inter':('∩','sets',2), 'diff':('∖','sets',2),
 'floor':('⌊{}⌋','arithmetic',1), 'abs':('|{}|','arithmetic',1),
 'dist':('d({}, {})','geometry',2), 'norm':('∥{}∥','geometry',1),
 'dot':('⟨{}, {}⟩','geometry',2), 'edge':('∂({})','geometry sets',1),
 'vec':('({}, {}, {})','geometry',3),
 'log':('log₁₀({})','analysis arithmetic',1),
 'sup':('sup({})','analysis order sets arithmetic',1),'inf':('inf({})','analysis order sets arithmetic',1),
}
ARBIND={'ALL':('∀','logic'), 'EX':('∃','logic'), 'ONE':('∃!','logic identity'),
        'KEEP':('{','sets'), 'LIM':('lim','analysis arithmetic')}
FUN={'Quant':(1,'predicates logic relations'),'Prop':(1,'predicates logic'),'Pred':(1,'predicates'),'Map':(1,'relations'),
     'Val':(1,'relations'),'Fun':(1,'relations'), 'Rel':(2,'relations sets')}
BINARY={ast.Add:('+','arithmetic',5),ast.Sub:('−','arithmetic',5),ast.Mult:('·','arithmetic',6),
 ast.Div:('/','arithmetic',6),ast.Pow:('^','arithmetic',7),ast.Lt:('<','order',4),
 ast.LtE:('≤','order',4),ast.Gt:('>','order',4),ast.GtE:('≥','order',4),
 ast.Eq:('=','identity',4),ast.NotEq:('≠','identity',4),ast.In:('∈','sets',4),ast.NotIn:('∉','logic sets',4),
 ast.And:('∧','logic',3),ast.Or:('∨','logic',2)}

def parse(syntax,anchors):
    env,used,req={},set(),set()
    def demand(f): req.update(f.split())
    def declare(k,t,external=False):
        if not re.fullmatch('[A-Za-z][A-Za-z0-9_]*',k) or k in env or k in OP or k in ARBIND:
            raise ValueError('bad or repeated name '+k)
        if t in SORT:
            demand(SORT[t][1])
        elif external and '>' in t:
            types=t.split('>')
            for a in types:demand(SORT[a][1])
            demand('predicates' if types[-1]=='B' and len(types)==2 else 'relations')
        else:raise ValueError('unknown type '+t)
        env[k]=t
    for item in anchors:
        decl,desc=item.split(' — ')
        assert len(desc)>4
        declare(*decl.split(':'),external=True)
    names,body=syntax.split('|')
    args=[]
    for h in names.split():
        k,t=h.split(':');declare(k,t);args.append(k+':'+SORT[t][0])
    def render(x,prec=0):
        def wrap(s,p):return '('+s+')' if prec>p else s
        if isinstance(x,ast.Name):
            if x.id not in env:raise ValueError('free symbol '+x.id)
            used.add(x.id)
            return x.id
        if isinstance(x,ast.Constant) and type(x.value) in (int,float):
            demand('arithmetic');return ast.get_source_segment(body,x)
        if isinstance(x,ast.UnaryOp):
            if isinstance(x.op,ast.Not): demand('logic');return '¬'+render(x.operand,8)
            if isinstance(x.op,ast.USub):demand('arithmetic');return '−'+render(x.operand,8)
        if isinstance(x,(ast.BinOp,ast.Compare,ast.BoolOp)):
            if isinstance(x,ast.Compare):
                assert len(x.ops)==1
                code,children=x.ops[0],[x.left,x.comparators[0]]
            elif isinstance(x,ast.BinOp):code,children=x.op,[x.left,x.right]
            else:code,children=x.op,x.values
            op,f,p=BINARY[type(code)];demand(f)
            return wrap((' '+op+' ').join(render(c,p+1) for c in children),p)
        if isinstance(x,ast.Call):
            assert isinstance(x.func,ast.Name) and not x.keywords
            key=x.func.id; a=x.args
            if key in ARBIND:
                q,f=ARBIND[key];demand(f)
                assert len(a)==3
                k=a[0].id
                if key=='LIM':
                    assert isinstance(a[1],ast.Constant) and a[1].value==0
                    dom='0'; t='R'
                elif isinstance(a[1],ast.Name) and a[1].id in SORT:
                    t=a[1].id;dom=SORT[t][0]
                else:
                    dom=render(a[1]);demand('sets')
                    t={'S':'U','QS':'Q','Shape':'E','Plan':'E2','Solid':'E3','RS':'R'}.get(env.get(getattr(a[1],'id','')),'U')
                declare(k,t)
                inside=render(a[2]);del env[k]
                if k not in used:raise ValueError('unused variable '+k)
                used.remove(k)
                if key=='KEEP':return '{'+k+' ∈ '+dom+' ∣ '+inside+'}'
                if key=='LIM':return 'lim['+k+' → '+dom+'] ('+inside+')'
                joiner=':' if isinstance(a[1],ast.Name) and a[1].id in SORT else ' ∈ '
                return wrap(q+k+joiner+dom+'. '+inside,0)
            if key in OP:
                sym,f,n=OP[key];demand(f);assert len(a)==n
                if '{' in sym:return sym.format(*(render(c) for c in a))
                p=1 if key in ('iff','imp') else 4 if key=='sub' else 5
                return wrap(render(a[0],p+1)+' '+sym+' '+render(a[1],p+1),p)
            if key not in env:raise ValueError('unknown operator '+key)
            t=env[key];used.add(key)
            if '>' in t:n=t.count('>')
            else:
                n,f=FUN[t];demand(f)
            assert len(a)==n
            return key+'('+', '.join(render(c) for c in a)+')'
        raise ValueError(ast.dump(x))
    body=body.strip()
    formula=render(ast.parse(body,mode='eval').body)
    if set(env)!=used:raise ValueError('unused symbols '+str(set(env)-used))
    assert req and req<=FAMILY
    return 'λ '+', '.join(args)+'. '+formula, [k['id'] for k in kernel if k['id'] in req]
