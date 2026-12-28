// Run with Node and Playwright from project root.
const {chromium}=require('playwright');
const {pathToFileURL}=require('url');
const path=require('path');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_EXE,args:['--enable-unsafe-swiftshader']});
 try{
 const page=await browser.newPage({viewport:{width:1024,height:768},offline:true,reducedMotion:'reduce'});
 let errors=[];
 page.on('pageerror',e=>errors.push(e.message.slice(0,150)));
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,150))});
 page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url().slice(0,150))});
 try {
 await page.goto(pathToFileURL(path.resolve('Castle.html')).href);
 await page.waitForFunction(()=>document.querySelector('#live-announcer').textContent.includes('loaded'));
 for(const [width,height] of [[1024,768],[375,812]]){
  await page.setViewportSize({width,height});
  for(const [i,key] of ['whole','entrance','courtyard','gate','above','panels'].entries()){
   await page.keyboard.press(String(i+1));
   await page.waitForFunction(view=>document.querySelector('.view-btn[aria-pressed=true]').dataset.view===view,key);
   await page.screenshot({path:path.join(__dirname,'viewer-'+width+'-'+key+'.jpg'),quality:87});
  }
 }
 if(await page.locator('#space-select').count()){
  await page.click('#spaces-toggle');
  assert.equal(await page.locator('#space-select option').count(),35);
  for(const id of await page.locator('#space-select option').evaluateAll(items=>items.map(o=>o.value))){
   await page.evaluate(v=>{const box=document.querySelector('#space-select');box.value=v;box.dispatchEvent(new Event('change'))},id);
   assert.ok(await page.locator('#space-links li').count(),id);
  }
  await page.screenshot({path:path.join(__dirname,'atlas.jpg')});
  await page.click('#spaces-close');
 }
 await page.keyboard.press('Home');
 for (const name of ['roofs','pan','focus']) {
  await page.click('#'+name);
  assert.equal(await page.getAttribute('#'+name,'aria-pressed'),'true');
 }
 await page.mouse.click(165,408);
 await page.waitForFunction(()=>document.querySelector('#live-announcer').textContent.includes('Detail selected'));
 await page.click('#closer');
 await page.click('#further');
 await page.click('#reset');
 assert.equal(await page.getAttribute('#roofs','aria-pressed'),'false');
 await page.keyboard.press('1');
 for(let i=0;i<15;i++)await page.keyboard.press('Shift+ArrowDown');
 await page.screenshot({path:path.join(__dirname,'under.jpg')});
 await page.goto(pathToFileURL(path.resolve('model/audit/index.html')).href);
 await page.click('#mode');
 for(let i=0;i<11;i++){
   await page.selectOption('#view',String(i));
   await page.evaluate(async()=>Promise.all(['photo','model'].map(id=>document.getElementById(id).decode())));
 }
 await page.click('summary');
 assert.equal(await page.locator('#refs img').count(),18);
 await page.evaluate(()=>Promise.all([...document.querySelectorAll('#refs img')].map(img=>{img.loading='eager';return img.decode()})));
 console.log('Verified six views at both sizes, slider, 11 pairs and 18 detail photos');
 }finally{console.log('Errors and external requests',errors.slice(0,6));assert.equal(errors.length,0)}
 }finally{await browser.close()}
})().catch(e=>{console.error(String(e).slice(0,500));process.exitCode=1});

