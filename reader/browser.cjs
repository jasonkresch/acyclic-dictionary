// Browser regression test for the distributed HTML. No web server is required.
const {chromium}=require('playwright');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const url=pathToFileURL(process.argv[2]).href;
const fs=require('node:fs');
const release=JSON.parse(fs.readFileSync(require('node:path').join(__dirname,'../results/category/summary.json')));
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||undefined});
 try{
  for(const width of [1440,390]){
   const page=await browser.newPage({viewport:{width,height:width===390?844:940},offline:true,hasTouch:width===390,isMobile:width===390});
   const errors=[];page.on('pageerror',e=>errors.push(e.message));
   await page.goto(url);
   const picker=page.locator('#sensePicker');
   await picker.waitFor({state:'attached',timeout:90000});
   const label=()=>page.locator('.sensePick span').textContent();
   const enter=async (text,expected=text)=>{
     const q=page.getByRole('combobox',{name:'Search the dictionary'});
     await q.fill(text);await q.press('Enter');assert.equal(await label(),expected)
   };
   const clickWord=word=>press(page.locator('.definition').getByRole('button',{name:word,exact:true}));
   assert.equal(await label(),'organism_s1');
   assert(await page.locator('.pNode.left').count()>0);
   assert(await page.locator('.pNode.right').count()>0);
   assert(await page.locator('.sensePick').isVisible());
   assert(await page.locator('#graph').isVisible());
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   const press=target=>width===390?target.tap():target.click();
   for(const [key,word] of [['act_s2','to'],['group_s1','of'],['addition_s2','to'],['addition_s2','of'],['catch_s14','so']]){
     await enter(key);
     await press(page.locator('.definition button.gTagged').filter({hasText:new RegExp('^'+word+'$')}).first());
     assert.match(page.url(),/#view-form-/);
     assert.equal((await page.locator('.pHeading h1').innerText()).toLowerCase(),word);
     await page.goBack();assert.equal(await label(),key)
   }
   for (const [spelling,target] of [['attack','attack_s5'],['fight','fight_s2'],['anxiety','anxiety_s2'],['orderly','orderly_s4'],['find','find_s4'],['object','object_s1'],['art','art_s2'],['lisp','lisp_s1']])await enter(spelling,target);
   for (const [from,word,to] of [
     ['lisp_s1','s','s_s5'],['object_s3','grammar','grammar_s1'],['word_s1','language','language_s1'],
     ['come_upon_s1','find','find_s4'],['work_of_art_s1','art','art_s1'],['art_s1','artistic creation','art_s2'],
     ['person_s1','human being','human_being_s1'],['human_being_s1','person','person_s4'],
     ['person_s4','entity','entity_s1'],['person_s4','has','have_s2'],['person_s4','mind','mind_s1'],
     ['human_being_s1','human','human_s1'],['human_s4','human being','human_being_s1'],
     ['deem_s1','judgment','judgment_s1'],['piece_s1','part','part_s1'],
     ['print_s8','put','put_s3'],['print_s8','print','print_s1'],
     ['written_symbol_s1','written','write_s7'],['written_symbol_s1','symbol','symbol_s1'],
     ['printing_s3','written symbols','written_symbol_s1'],['fear_s1','emotion','emotion_s1'],
     ['attack_s1','attack','attack_s5'],['vulnerable_s1','attack','attack_s5'],
     ['military_service_s1','armed forces','armed_forces_s1'],['conscription_s1','military service','military_service_s3']
   ]){
     await enter(from);await clickWord(word);assert.equal(await label(),to)
   }
   await enter('fear_s1');
   assert.doesNotMatch(await page.locator('.definition').innerText(),/fight|flee/);
   await press(page.locator('.examples').getByRole('button',{name:'fight',exact:true}));
   assert.equal(await label(),'fight_s6');
   await enter('organism_s1');
   await clickWord('living');assert.equal(await label(),'alive_s1');
   await clickWord('having');assert.equal(await label(),'have_s2');
   await page.goBack();assert.equal(await label(),'alive_s1');
   await enter('have_s2');
   await page.getByRole('button',{name:'Inspect sense links ↗'}).click();
   assert((await page.locator('#dbody').innerText()).includes('sense_s2'));
   await page.keyboard.press('Escape');
   await clickWord('sense');assert.equal(await label(),'sense_s2');
   await enter('concrete_s4');await clickWord('senses');assert.equal(await label(),'sense_s3');
   await enter('have_s2');
   assert.equal(await page.locator('#treeRank').inputValue(),'reach');
   for(const order of ['usage','reach','examples','alpha','typical']){
     await page.locator('#treeRank').selectOption(order);
     assert.equal(await page.locator('.pNode.right').count(),4)
   }
   await enter('bank_s1');
   await picker.selectOption({index:1});assert.equal(await label(),'bank_s2');
   await enter('manner_s1');await clickWord('performed');assert.equal(await label(),'perform_s1');
   await enter('organism_s1');
   await page.locator('[data-key="l0"] .pFold').click();
   assert(await page.locator('[data-key="l00"]').count());
   await page.locator('#levels button').first().click();
   await page.locator('[data-key="l0"] .pName').click();assert.equal(await label(),'alive_s1');
   await page.locator('.pNode.right .pName').first().click();assert.notEqual(await label(),'alive_s1');
   await enter('unpaired_s1');await clickWord('pair');assert.equal(await label(),'pair_s1');
   await enter('sensation_s1');await clickWord('awareness');assert.equal(await label(),'awareness_s2');
   await enter('beer_s1');
   await clickWord('hops');assert.equal(await label(),'hops_s1');
   assert(!(await page.locator('.definition').innerText()).includes('beer'));
   assert(!(await page.locator('.pNode.left .pName').allTextContents()).includes('beer'));
   await press(page.locator('.examples').getByRole('button',{name:'beer',exact:true}));
   assert.equal(await label(),'beer_s1');
   await enter('aquatic_mammal_s1');
   assert.equal(await page.locator('.definition').innerText(),'a mammal adapted to life in water');
   await press(page.locator('.examples').getByRole('button',{name:'whale',exact:true}));
   assert.equal(await label(),'whale_s2');
   await enter('whole_s2');await clickWord('one');assert.equal(await label(),'one_s8');
   await enter('one_s1');assert((await page.locator('#page').innerText()).includes('S(0)'));
   await enter('not_s1');assert((await page.locator('#page').innerText()).includes('¬true = false'));
   await enter('sage_s3');assert(!(await page.locator('#page').innerText()).includes('Former starting sense'));
   await clickWord('genus Salvia');assert.equal(await label(),'genus_salvia_s1');
   await press(page.locator('.examples').getByRole('button',{name:'sage',exact:true}));assert.equal(await label(),'sage_s3');
   await enter('france_s1');await clickWord('country');assert.equal(await label(),'country_s1');
   await enter('water_s1');
   await page.locator('.pNode.left .pName').filter({hasText:'Mathematical kernel'}).click();
   assert.equal(await page.locator('h1').textContent(),'Mathematical kernel');
   await page.locator('[data-page="coverage"]').click();
   assert.match(await page.locator('#cvRow0').innerText(),/83 model & grammar inputs/);
   await press(page.locator('.cvDirectory a'));assert.match(page.url(),/#view-grammar$/);
   await press(page.locator('#gWords'));
   assert.equal(await page.locator('#gRows .pPager small').textContent(),'1–10 of '+release.grammar_word_forms.toLocaleString('en-US'));
   await press(page.locator('#gRoles'));assert(await page.locator('#gRows').innerText().then(text=>text.includes('the ↗')));
   await page.goBack();assert.match(page.url(),/#coverage$/);
   const toggle=page.locator('#cvToggle'),inputPanel=page.locator('#cvInputs');
   assert(await inputPanel.isHidden());await press(toggle);assert(await inputPanel.isVisible());
   assert.equal(await inputPanel.locator('a').count(),83);
   assert.deepEqual(await inputPanel.locator('h3 span').allTextContents(),['32','20','31']);
   await toggle.press('Space');assert(await inputPanel.isHidden());
   await toggle.press('Enter');assert(await inputPanel.isVisible());
   await press(inputPanel.getByRole('button',{name:'Collapse inputs'}));assert(await inputPanel.isHidden());
   assert.equal(await page.locator('#cvSlider').getAttribute('max'),String(release.starts));
   assert.deepEqual(await page.locator('.cvPills b').allTextContents(),release.thresholds.map(x=>String(x[1])));
   const download=page.waitForEvent('download');
   await press(page.getByRole('button',{name:/Save table/}));
   const exported=fs.readFileSync(await (await download).path(),'utf8').trimEnd().split('\n');
   assert.equal(exported.length,release.starts+2);
   assert.equal(Number(exported.at(-1).split('\t')[7]),release.senses);
   await press(page.getByRole('button',{name:'Countries and continents ↗'}));
   await press(page.getByRole('button',{name:'Continents',exact:true}));
   assert.match(await page.locator('#categoryResults').innerText(),/1–7 of 7/);
   await press(page.getByRole('button',{name:'Countries',exact:true}));
   assert.match(await page.locator('#categoryResults').innerText(),/1–20 of 195/);
   await press(page.locator('[data-page="coverage"]'));
   await page.locator('#cvFind').fill('sensation_s1');
   assert.equal(await page.locator('.cvCurrent .cvWord').innerText(),'sensation');
   assert.equal(await page.locator('.cvCurrent .cvWord').getAttribute('href'),'#sensation_s1');
   await page.locator('.cvCurrent .cvWord').click();assert.equal(await label(),'sensation_s1');
   assert.deepEqual(errors,[]);
   console.log(width,'px · controls and navigation passed');await page.close()
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
