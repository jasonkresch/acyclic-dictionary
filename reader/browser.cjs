// Browser regression test for the distributed HTML. No web server is required.
const {chromium}=require('playwright');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const url=pathToFileURL(process.argv[2]).href;
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||undefined});
 try{
  for(const width of [1440,390]){
   const page=await browser.newPage({viewport:{width,height:900},offline:true,hasTouch:width===390});
   const errors=[];page.on('pageerror',e=>errors.push(e.message));
   await page.goto(url);
   const picker=page.locator('#sensePicker');
   await picker.waitFor({state:'attached',timeout:60000});
   const label=()=>page.locator('.sensePick span').textContent();
   const enter=async text=>{
     const q=page.getByRole('combobox',{name:'Search the dictionary'});
     await q.fill(text);await q.press('Enter');assert.equal(await label(),text)
   };
   const clickWord=word=>page.locator('.definition').getByRole('button',{name:word,exact:true}).click();
   assert.equal(await label(),'organism_s1');
   assert(await page.locator('.pNode.left').count()>0);
   assert(await page.locator('.pNode.right').count()>0);
   assert(await page.locator('.sensePick').isVisible());
   assert(await page.locator('#graph').isVisible());
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   const press=target=>width===390?target.tap():target.click();
   for(const [key,word] of [['act_s2','to'],['group_s1','of'],['addition_s2','to'],['addition_s2','of']]){
     await enter(key);
     await press(page.locator('.definition button.gTagged').filter({hasText:new RegExp('^'+word+'$')}).first());
     assert.match(page.url(),/#view-form-/);
     assert.equal((await page.locator('.pHeading h1').innerText()).toLowerCase(),word);
     await page.goBack();assert.equal(await label(),key)
   }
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
   await enter('water_s1');
   await page.locator('.pNode.left .pName').filter({hasText:'Mathematical kernel'}).click();
   assert.equal(await page.locator('h1').textContent(),'Mathematical kernel');
   await page.locator('[data-page="coverage"]').click();
   assert.match(await page.locator('#cvRow0').innerText(),/83 model & grammar inputs/);
   assert.equal(await page.locator('#cvSlider').getAttribute('max'),'500');
   await page.locator('#cvFind').fill('sensation_s1');
   await page.locator('.cvCurrent button').click();assert.equal(await label(),'sensation_s1');
   assert.deepEqual(errors,[]);
   console.log(width,'px · controls and navigation passed');await page.close()
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
