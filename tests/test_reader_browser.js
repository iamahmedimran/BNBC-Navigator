const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path'),os=require('node:os');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--allow-file-access-from-files','--disable-dev-shm-usage']});
 const context=await browser.newContext({viewport:{width:393,height:852},deviceScaleFactor:1,isMobile:true,hasTouch:true});
 const page=await context.newPage();let errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('file://'+path.resolve('assets/index.html'));await page.waitForFunction(()=>document.querySelector('.hero'));
 const js=(code)=>page.evaluate(code), wait=()=>page.waitForTimeout(180), actual=(id)=>page.locator(id);
 await js("openPage(545,'2.3.13.1',.4105);updateZoom(2);");await wait();
 await js("(()=>{let sc=document.getElementById('paper-scroll');sc.scrollTop=330;sc.scrollLeft=95})()");await wait();
 let link=page.locator('.source-link[aria-label="2.3.13.5"]');await link.scrollIntoViewIfNeeded();await wait();
 const origin=await js("captureReading()"); console.log('origin',origin);
 await link.click();await page.waitForFunction(()=>currentPage===546);await wait();assert.equal(await js('highlight.ref'),'2.3.13.5');assert.equal(await js('referencePast.length'),1);
 const dest=await js('captureReading()');
 await page.getByRole('button',{name:'Return to previous reading position'}).click();await page.waitForFunction(()=>currentPage===545);await wait();let returned=await js('captureReading()');
 assert.equal(returned.ref,'2.3.13.1');assert.equal(returned.z,origin.z);assert(Math.abs(returned.pos.top-origin.pos.top)<=2);assert(Math.abs(returned.pos.left-origin.pos.left)<=2);
 await page.getByRole('button',{name:'Go forward to reference'}).click();await page.waitForFunction(()=>currentPage===546);await wait();assert.equal(await js('highlight.ref'),'2.3.13.5');assert(Math.abs((await js('captureReading()')).pos.top-dest.pos.top)<=2);
 console.log('PASS actual reference 2.3.13.1→2.3.13.5→return exact viewport→forward');
 await page.getByRole('button',{name:'Toggle fullscreen'}).click();await wait();assert.equal(await js("readerPrefs.layout"),'fullscreen');
 assert.equal(await actual('.topbar').isVisible(),false);assert.equal(await actual('.nav').isVisible(),false);
 let view=await actual('#paper-scroll').boundingBox();console.log('fullscreen viewport',view);assert(view.height>=850&&view.width>=390);
 await page.getByRole('button',{name:'Show reading dashboard'}).click();assert(await actual('#reader-dashboard').isVisible());await page.getByRole('button',{name:'Hide dashboard'}).click();assert(!(await actual('#reader-dashboard').isVisible()));
 await js("setFit('width');openPage(545,'2.3.13.1',.4105,false)");await wait();
 await page.screenshot({path:'/tmp/bnbc-v2-full.png'});
 // CDP touch points: actual mobile input, not manually dispatched DOM pointer events.
 const cdp=await context.newCDPSession(page);
 async function touch(type,points){await cdp.send('Input.dispatchTouchEvent',{type,touchPoints:points.map(([x,y,id])=>({x,y,id}))});await page.waitForTimeout(40)}
 async function swipe(x1,y1,x2,y2){await touch('touchStart',[[x1,y1,1]]);for(let i=1;i<=6;i++)await touch('touchMove',[[x1+(x2-x1)*i/6,y1+(y2-y1)*i/6,1]]);await touch('touchEnd',[]);await wait()}
 await swipe(340,410,75,410);assert.equal(await js('currentPage'),546);await swipe(75,410,340,410);assert.equal(await js('currentPage'),545);console.log('PASS mobile left/right page swipe');
 await touch('touchStart',[[145,400,1]]);await touch('touchStart',[[145,400,1],[245,400,2]]);for(let i=1;i<=6;i++)await touch('touchMove',[[145-9*i,400,1],[245+9*i,400,2]]);await touch('touchEnd',[]);await wait();const zoom=await js('zoom');console.log('pinch zoom',zoom);assert(zoom>1.7&&zoom<2.3);
 let beforePan=await js("document.getElementById('paper-scroll').scrollLeft");await swipe(250,400,180,400);assert.equal(await js('currentPage'),545);let afterPan=await js("document.getElementById('paper-scroll').scrollLeft");assert(afterPan>=beforePan);console.log('PASS pinch and zoomed pan');
 await js("setFit('width');toggleMarker()");await wait();let b=await actual('#paper-inner').boundingBox();await swipe(b.x+80,b.y+Math.min(240,b.height*.45),b.x+240,b.y+Math.min(240,b.height*.45));
 assert.equal(await js('markList(545).length'),1);assert.equal(await actual('#saved-marks path').count(),1);await page.screenshot({path:'/tmp/bnbc-v2-highlight.png'});
 await js('toggleMarker()');await page.reload();await page.waitForFunction(()=>document.querySelector('.hero'));await js('resumeReading()');await wait();assert.equal(await js('markList(545).length'),1);assert.equal(await js('readerPrefs.layout'),'fullscreen');
 await js('undoMark()');assert.equal(await js('markList(545).length'),0);
 await js("setLayout('focus')");await wait();assert(await actual('.v2-reader-head').isVisible());
 await page.getByRole('button',{name:'Toggle reading dashboard'}).click();await page.screenshot({path:'/tmp/bnbc-v2-tools.png'});assert(await actual('.v2-dashboard').isVisible());
 await js("toggleDashboard(false);setLayout('standard')");await wait();assert(await actual('.topbar').isVisible());assert(await actual('.nav').isVisible());
 await js("setLayout('fullscreen');setFit('page')");await wait();let dims=await js("({h:document.getElementById('orig-image').clientHeight,v:document.getElementById('paper-scroll').clientHeight})");assert(dims.h<=dims.v+2);
 assert.deepEqual(errors,[]);console.log('PASS dashboard, three reading layouts, persistent marks/preferences, fit page, no JS errors');
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
