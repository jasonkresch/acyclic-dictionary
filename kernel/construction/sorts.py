"""Independent static sort audit of generated expressions. Never execute input syntax."""
import ast
from kernel import SORT,ARBIND
# Field numbers widen to a common scalar carrier for operation checking.
# Integer, rational and interval restrictions remain in the displayed binders.
def canonical(k):
    if '>' in k:return tuple(canonical(i) for i in k.split('>'))
    return {'Z':'R','J':'R','Q':'R','QS':'RS','Map':('U','U'),'Val':('U','R'),
        'Rel':('U','U','B'),'Pred':('U','B'),'Prop':('W','B'),'Fun':('R','R'),
        'Quant':(('U','B'),'B')}.get(k,k)
container={'U':'S','R':'RS','E':'Shape','E2':'Plan','E3':'Solid','Seq':'SeqSet'}
element={v:k for k,v in container.items()}
element[canonical('Rel')]='Pair'
def check(syntax,anchors):
    head,body=syntax.split('|')
    env={}
    for decl in head.split()+[x.split(' — ')[0] for x in anchors]:
        k,t=decl.split(':');env[k]=canonical(t)
    def visit(x):
        if isinstance(x,ast.Constant):return 'R'
        if isinstance(x,ast.Name):return env[x.id]
        if isinstance(x,ast.UnaryOp):
            t=visit(x.operand)
            assert t==('B' if isinstance(x.op,ast.Not) else 'R')
            return t
        if isinstance(x,ast.BoolOp):
            assert all(visit(t)=='B' for t in x.values)
            return 'B'
        if isinstance(x,ast.BinOp):
            l,r=visit(x.left),visit(x.right)
            if l==r=='R':return 'R'
            if l==r and l in ('E','E2','E3') and isinstance(x.op,(ast.Add,ast.Sub)):return l
            if l=='R' and r in ('E','E2','E3') and isinstance(x.op,ast.Mult):return r
        if isinstance(x,ast.Compare):
            l,r=visit(x.left),visit(x.comparators[0]); op=x.ops[0]
            if isinstance(op,(ast.In,ast.NotIn)):assert element[r]==l,(l,r)
            else:
                assert l==r,(l,r)
                if not isinstance(op,(ast.Eq,ast.NotEq)):assert l in ('R','Seq','I')
            return 'B'
        if isinstance(x,ast.Call):
            key=x.func.id
            if key in ARBIND:
                k,d,t=x.args
                if key=='LIM':env[k.id]='R'
                elif isinstance(d,ast.Name) and d.id in SORT:env[k.id]=canonical(d.id)
                else:env[k.id]=element[visit(d)]
                result=visit(t);sort=env.pop(k.id)
                if key=='LIM':assert result=='R';return 'R'
                assert result=='B'
                return container[sort] if key=='KEEP' else 'B'
            a=tuple(visit(c) for c in x.args)
            if key in env:
                sig=env[key];assert isinstance(sig,tuple) and a==sig[:-1],(key,a,sig)
                return sig[-1]
            if key in ('plus','times','minus'):assert a==('R','R');return 'Expr'
            if key in ('imp','iff'):assert a==('B','B');return 'B'
            if key in ('floor','log','abs'):assert a==('R',);return 'R'
            if key in ('inf','sup'):assert a==('RS',);return 'R'
            if key=='sub':assert a[0]==a[1] and a[0] in element;return 'B'
            if key=='size':assert a[0] in element;return 'R'
            if key=='atom':assert a==('U',canonical('Pred'));return 'Clause'
            if key=='closure':assert a==(canonical('Rel'),'U','U');return 'B'
            if key=='cart':assert a==('S','S');return canonical('Rel')
            if key=='diff':assert a[0]==a[1] and a[0] in element;return a[0]
            if key=='norm':assert a[0] in ('E','E2','E3');return 'R'
            if key=='dot':assert a[0]==a[1] and a[0] in ('E','E2','E3');return 'R'
            if key=='dist':assert a[0] in ('E','E2','E3') and a[1] in (a[0],container[a[0]]);return 'R'
            if key=='edge':assert a[0] in ('Shape','Plan','Solid');return a[0]
            if key=='vec':assert a==('R','R','R');return 'E3'
        raise ValueError(ast.dump(x))
    assert visit(ast.parse(body.strip(),mode='eval').body)=='B'
