// Reuse the Atlas test doubles with the new bundled reader. No browser simulation.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const base=fs.readFileSync(path.join(__dirname,'../atlas/reader-test.cjs'),'utf8')
const body=base.slice(0,base.indexOf('  for(const item of A.rows)')).replace("'atlasData','kernelData'","'atlasData','kernelData','reductionData'")+String.raw`
  assert.equal(page,'reduction');rPage();
  assert($('rBody').innerHTML.includes('capillary action'));
  assert.equal(R.base.size,3366);
  for(const t of R.rows){
    R.i=t.i;rInspect();
    assert($('rBody').innerHTML.includes(esc(t.formula)),t.key)
  }
  for(const [key,k,alt] of [['Physical',10,false],['Ratios',10,true],['With units',12,false],['With context',13,false],['Full',16,false]]){
    R.enabled=new Set(R.packages.slice(0,k));R.useRatio=alt;rModels();
    const s=R.stats.scenarios.find(x=>x.scenario===key);
    assert.equal(rEnabled().length,s.admitted,key)
    assert.equal(rEnabled().filter(t=>R.base.has(t.i)).length,s.root_notation,key)
    if(alt)assert.deepEqual(rEnabled().map(t=>t.i).sort(),R.relative.slice().sort())
  }
  R.enabled.clear();assert.equal(rEnabled().length,0);
  R.enabled=new Set(R.packages);
  rList();assert.equal(R.filtered.length,3366);
  R.filter='restored';rFilter();assert.equal(R.filtered.length,R.full.restored)
  for(const t of R.filtered){
    assert.equal(rPath(t.i,false).length,0);
    assert.equal(rPath(t.i,true).length===0,t.baseline);
  }
  R.filter='all';R.search='sensation_s1';rFilter();assert(R.filtered.some(t=>D[t.i].l==='sensation_s1'));
  for(const key of ['sensation_s1','capillary_action_s1','gear_s2','manner_s1','water_s1','resonance_s5']){
    $('rFind').value=key;rFindWord();assert.equal(D[R.i].l,key);
    if(R.base.has(R.i))rWhy(R.i);
  }
  mode=1;const m=byLabel.get('manner_s1');
  assert.equal(prose(m).replace(/<[^>]+>/g,''),'how something is done or how it happens');
  assert(aSenseKey(m).includes('do_s5'));assert(aSenseKey(m).includes('happen_s1'));
  mode=0;rSave();return {rows:R.rows.length,steps:R.order.length};
`+base.slice(base.indexOf(' })()`'))
new Function('require','process',body)(require,process)
