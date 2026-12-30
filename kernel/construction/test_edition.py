"""Run with python test_edition.py [path/to/starts.jsonl]. No third-party packages."""
import ast,operator,unittest,json,sys,math,hashlib,collections
from itertools import product
from fractions import Fraction as F
from build import HERE,generate
from kernel import parse,kernel,FAMILY
from sorts import check
from mapping import models
source=HERE.parent/'input'/'starts.jsonl'
compare={ast.Eq:operator.eq,ast.NotEq:operator.ne,ast.Lt:operator.lt,ast.LtE:operator.le,ast.Gt:operator.gt,ast.GtE:operator.ge,ast.In:lambda x,y:x in y,ast.NotIn:lambda x,y:x not in y}
binary={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Pow:operator.pow}

def witness(key,*values,domains=None,anchors=None):
    """Interpret only the tested fragment over explicit finite domains.
    No limiting, completeness or empirical claims follow from this interpreter.
    """
    head,body=models[key]['syntax'].split('|')
    assert len(head.split())==len(values)
    env={**(domains or {}),**(anchors or {})}
    env.update((k.split(':')[0],v) for k,v in zip(head.split(),values))
    def visit(n):
        if isinstance(n,ast.Name):return env[n.id]
        if isinstance(n,ast.Constant):return F(str(n.value))
        if isinstance(n,ast.BoolOp):return (all if isinstance(n.op,ast.And) else any)(visit(c) for c in n.values)
        if isinstance(n,ast.UnaryOp):
            return (operator.not_ if isinstance(n.op,ast.Not) else operator.neg)(visit(n.operand))
        if isinstance(n,ast.Compare):return compare[type(n.ops[0])](visit(n.left),visit(n.comparators[0]))
        if isinstance(n,ast.BinOp):
            a,b=visit(n.left),visit(n.right)
            if isinstance(a,tuple) and isinstance(b,tuple):return tuple(binary[type(n.op)](x,y) for x,y in zip(a,b))
            if isinstance(b,tuple) and isinstance(n.op,ast.Mult):return tuple(a*y for y in b)
            return binary[type(n.op)](a,b)
        if isinstance(n,ast.Call):
            op=n.func.id
            if op in ('EX','ONE','ALL','KEEP'):
                name,domain,test=n.args
                found=set()
                target=visit(domain)
                for val in target:
                    env[name.id]=val
                    if visit(test):found.add(val)
                    del env[name.id]
                return {'EX':bool(found),'ALL':len(found)==len(target),'ONE':len(found)==1,'KEEP':found}[op]
            args=tuple(visit(i) for i in n.args)
            if op in ('atom','plus','minus','times'):return (op,)+args
            if op in env:return env[op](*args) if callable(env[op]) else args in env[op]
            return {'abs':abs,'size':len,'iff':operator.eq,'imp':lambda x,y:not x or y,
                    'sub':operator.le,'cart':lambda x,y:set(product(x,y)),
                    'dot':lambda a,b:sum(x*y for x,y in zip(a,b)),
                    'norm':lambda a:math.hypot(*a),
                    'dist':lambda a,b:min(math.dist(a,x) for x in b) if isinstance(b,set) else math.dist(a,b)}[op](*args)
        raise AssertionError(ast.dump(n))
    return visit(ast.parse(body.strip(),mode='eval').body)

class Integrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=[json.loads(line) for line in (HERE/'rows.jsonl').read_text().splitlines()]
        cls.source=[json.loads(line) for line in source.read_text().splitlines()]
    def test_complete_replay(self):
        self.assertEqual(len(self.rows),3403)
        self.assertEqual(self.rows,generate(source))
        self.assertEqual(len({x['id'] for x in self.rows}),3403)
        self.assertEqual(len({x['label'] for x in self.rows}),3403)
        for a,b in zip(self.source,self.rows):
            self.assertEqual({k:b[k] for k in a},a)
    def test_manifest(self):
        r=json.loads((HERE/'screening.json').read_text())
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),r['input_sha256'])
        self.assertEqual(hashlib.sha256((HERE/'rows.jsonl').read_bytes()).hexdigest(),r['output_sha256'])
        self.assertEqual(json.loads((HERE/'kernel.json').read_text()),kernel)
        for k in ('review','status','basis'):self.assertEqual(r[k],dict(collections.Counter(x[k] for x in self.rows)))
        for k in FAMILY:
            self.assertEqual(r['operator_ablation'][k],dict(collections.Counter(x['status'] for x in self.rows if k in x['requires'])))
    def test_cue_triage(self):
        for x in self.rows:
            if 'Mathematical cue' in x['cues']:self.assertNotEqual(x['review'],'screen')
            self.assertEqual(x['status']=='none',x['review']!='formula')
            self.assertTrue(x['reason'] and x['category'])
            if x['status']=='none':
                self.assertFalse(x['formula'] or x['syntax'] or x['requires'] or x['anchors'])
    def test_syntax_and_anchors(self):
        for key,m in models.items():
            self.assertTrue(m['requires'] and set(m['requires'])<=FAMILY)
            self.assertEqual(parse(m['syntax'],m['anchors']),(m['formula'],m['requires']))
            check(m['syntax'],m['anchors'])
            if m['status']=='exact':
                self.assertFalse(m['anchors'])
                self.assertIn(m['basis'],('derived','primitive'))
            if m['status']=='conditional':self.assertTrue(m['anchors'])
            for anchor in m['anchors']:
                with self.assertRaises(ValueError):parse(m['syntax'],[a for a in m['anchors'] if a!=anchor])
    def test_rejections(self):
        for t in ['x:U | Free(x)','x:U | x==a','x:U | x','x:U | EX(x,U,x==x)','x:U | ALL(y,U,x==x)','x:U | x+1==2','x:U | x in x','x:U | x==x and 1','x:U | x.attr==x','x:U | x==x[0]']:
            with self.assertRaises((ValueError,KeyError,AssertionError)):
                parse(t,[]);check(t,[])
    def test_switches(self):
        families=[x['id'] for x in kernel]
        for bits in product((False,True),repeat=len(families)):
            active={k for k,b in zip(families,bits) if b}
            enabled={k for k,x in models.items() if set(x['requires'])<=active}
            self.assertEqual('same_s3' in enabled,'identity' in active)
            self.assertEqual('be_s2' in enabled,'predicates' in active)
            self.assertEqual('parity_s2' in enabled,{'arithmetic','logic','identity'}<=active)
            self.assertEqual('function_s1' in enabled,{'relations','sets','logic','identity'}<=active)
            if not active:self.assertFalse(enabled)
            if active==FAMILY:self.assertEqual(enabled,set(models))

class Examples(unittest.TestCase):
    def test_zero_division_and_inverse(self):
        self.assertFalse(witness('division_s11',0,0,0))
        self.assertFalse(witness('division_s11',7,0,1))
        self.assertTrue(witness('division_s11',7,2,F(7,2)))
        self.assertTrue(witness('reciprocal_s2',F(2,3),F(3,2)))
        self.assertFalse(witness('reciprocal_s2',0,0))
        for a,b in product(range(-4,5),repeat=2):
            self.assertTrue(witness('multiplication_s3',F(a),F(b),F(a*b)))
            self.assertFalse(witness('multiplication_s3',F(a),F(b),F(a*b+1)))
            self.assertTrue(witness('difference_s5',a,b,a-b))
    def test_slot_not_commuted(self):
        for key,op,role in [('multiplier_s1','times',3),('augend_s1','plus',2),('subtrahend_s1','minus',3)]:
            for x in (2,3):
                self.assertEqual(witness(key,(op,2,3),x,domains={'R':{2,3}}),x==role)
    def test_integers(self):
        domain={'Z':range(-6,7)}
        for a,b in product(range(-6,7),repeat=2):
            self.assertEqual(witness('parity_s2',a,b,domains=domain),a%2==b%2)
        self.assertTrue(witness('rational_number_s1',F(-2,3),domains=domain))
        self.assertFalse(witness('rational_number_s1',F(-2,3),domains={'Z':{0}}))
    def test_fourth(self):
        series=['A','A','C','A','C']
        self.assertEqual([i for i in range(len(series)) if witness('fourth_s1',i,domains={'Seq':range(len(series))})],[3])
    def test_radix(self):
        self.assertTrue(witness('floating-point_representation_system_s1',F(10),F(12),2,-2,F(12,10000)))
        self.assertFalse(witness('floating-point_representation_system_s1',F(1),F(0),2,2,F(0)))
        self.assertFalse(witness('floating-point_representation_system_s1',F(2),F(8),3,0,F(1)))
    def test_graph(self):
        A,D={1,2},{3,4}
        good={(1,3),(2,4)}
        self.assertTrue(witness('function_s1',good,A,D))
        self.assertTrue(witness('function_s1',set(),set(),set()))
        for bad in [good|{(1,4)},good|{(7,3)},good-{(2,4)},{(1,4),(2,4)}]:
            self.assertFalse(witness('function_s1',bad,A,D))
        self.assertTrue(witness('fixed_s1',lambda i:5,domains={'U':A}))
        self.assertFalse(witness('fixed_s1',lambda i:i,domains={'U':A}))
    def test_logic(self):
        d={'W':{1,2,3}}
        f=lambda w:w==1
        g=lambda w:w==2
        self.assertTrue(witness('contrary_s3',f,g,domains=d))
        self.assertFalse(witness('contrary_s3',f,f,domains=d))
        self.assertFalse(witness('contrary_s3',f,lambda w:not f(w),domains=d))
        self.assertTrue(witness('contradictory_s1',f,lambda w:not f(w),domains=d))
        self.assertTrue(witness('predicate_s1',('atom',2,f),f,domains={'U':{1,2}}))
        self.assertFalse(witness('be_s2',2,f))
        self.assertTrue(witness('same_s3',1,1))
    def test_geometry(self):
        o=(0,0);a=(1,0);b=(0,1)
        self.assertTrue(witness('right_angle_s1',o,a,b))
        self.assertFalse(witness('right_angle_s1',o,o,b))
        self.assertFalse(witness('right_angle_s1',o,a,(1,1)))
        self.assertFalse(witness('point_s1',set(),domains={'E':{o,a}}))
        self.assertTrue(witness('point_s1',{o},domains={'E':{o,a}}))
        A={o,a};D={b,(1,1)}
        self.assertTrue(witness('parallel_s7',A,D,domains={'R':{0,1,2}}))
        self.assertFalse(witness('parallel_s7',A,{o,b},domains={'R':{0,1,2}}))
        self.assertFalse(witness('parallel_s7',A,set(),domains={'R':{0,1,2}}))
    def test_conditional_senses(self):
        self.assertTrue(witness('pint_s3',16,anchors={'fl':1,'qt':32}))
        self.assertFalse(witness('pint_s3',16,anchors={'fl':1,'qt':31}))
        self.assertTrue(witness('pint_s2',16,anchors={'qt':32}))
        self.assertEqual(models['pint_s2']['status'],'partial')
        d={'Words':{1,2},'spell':lambda x:'x','sound':lambda x:str(x)}
        self.assertTrue(witness('heteronym_s1',1,2,anchors=d))
        self.assertFalse(witness('heteronym_s1',1,1,anchors=d))
        s={'People':{1,2,3},'before':operator.lt}
        self.assertTrue(witness('successor_s1',2,1,anchors=s))
        self.assertFalse(witness('successor_s1',3,1,anchors=s))
if __name__=='__main__':
    if len(sys.argv)>1:source=type(HERE)(sys.argv.pop(1))
    unittest.main(verbosity=2)
