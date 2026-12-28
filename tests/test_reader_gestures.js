const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),path=require('path');
const elems={},store={};let bodyHtml='';
function mk(id){const listeners={};const classes=new Set();
 const e={id,style:{},textContent:'',value:'',complete:true,naturalWidth:1080,naturalHeight:1500,clientWidth:390,clientHeight:720,_top:0,_left:0,
  classList:{toggle(n,b){if(b===undefined)b=!classes.has(n);b?classes.add(n):classes.delete(n)},add(n){classes.add(n)},remove(n){classes.delete(n)},contains(n){return classes.has(n)}},
  querySelector(){return {dataset:{bn:'bn',english:'en'},classList:e.classList}},querySelectorAll(){return[]},setAttribute(n,v){this[n]=v},
  addEventListener(n,f){(listeners[n]??=new Set()).add(f)},removeEventListener(n,f){listeners[n]?.delete(f)},
  fire(n,x=0,y=0,id=1){const evt={clientX:x,clientY:y,pointerId:id,pointerType:'touch',button:0,target:{closest(){return null}},preventDefault(){},stopImmediatePropagation(){}};for(let f of [...(listeners[n]||[])])f(evt)},
  getBoundingClientRect(){return {left:0,top:0,width:this.clientWidth,height:this.clientHeight}}
 };
 if(id==='content')Object.defineProperty(e,'innerHTML',{get(){return bodyHtml},set(v){bodyHtml=v;for(let key of ['paper-scroll','paper-inner','orig-image','zoomlabel','zoom','saved-marks','live-mark','text-scroll','markcount'])delete elems[key]}});
 else e.innerHTML='';
 Object.defineProperty(e,'scrollTop',{get(){return this._top},set(v){this._top=Math.max(0,Math.min((this.scrollHeight||3000)-this.clientHeight,+v||0))}});
 Object.defineProperty(e,'scrollLeft',{get(){return this._left},set(v){this._left=Math.max(0,Math.min((this.scrollWidth||3000)-this.clientWidth,+v||0))}});
 const docHeight=()=>390*Math.max(.35,(parseFloat(elems['paper-inner']?.style.width)||100)/100)*(1500/1080);
 const docWidth=()=>390*Math.max(.35,(parseFloat(elems['paper-inner']?.style.width)||100)/100);
 if(id==='paper-scroll'){Object.defineProperty(e,'scrollWidth',{get(){return Math.max(390,docWidth())}});Object.defineProperty(e,'scrollHeight',{get(){return Math.max(720,docHeight())}})}
 if(id==='paper-inner'||id==='orig-image'){Object.defineProperty(e,'clientWidth',{get:docWidth});Object.defineProperty(e,'clientHeight',{get:docHeight});e.getBoundingClientRect=()=>({left:-get('paper-scroll').scrollLeft,top:-get('paper-scroll').scrollTop,width:docWidth(),height:docHeight()})}
 return e;
}
const get=id=>elems[id]??=mk(id);
const doc={getElementById:get,documentElement:{},querySelectorAll(){return[]},createElement(){return mk('temp')},body:{appendChild(){}}};
const context={document:doc,window:null,localStorage:{getItem:k=>store[k],setItem:(k,v)=>store[k]=v},console,setTimeout:()=>0,clearTimeout:()=>{},Date,Map,Set};context.window=context;context.addEventListener=()=>{};context.scrollTo=()=>{};vm.createContext(context);
for(const f of ['data/code.js','data/overlays.js','data/guides.js','sketches.js','reader-v2.js','app.js'])vm.runInContext(fs.readFileSync(path.resolve(__dirname,'../assets',f),'utf8'),context,{filename:f});
const run=x=>vm.runInContext(x,context);
run("openPage(545,'2.3.13.1',.4105);updateZoom(2.4)");
get('paper-scroll').scrollTop=321;get('paper-scroll').scrollLeft=101;
let source=run("BNBC_LINKS[544].findIndex(r=>r[5]==='2.3.13.5')");assert(source>=0);run('originalRef('+source+')');assert.equal(run('currentPage'),546);assert.equal(run('highlight.ref'),'2.3.13.5');
run('referenceBack()');assert.equal(run('currentPage'),545);assert.equal(run('highlight.ref'),'2.3.13.1');assert.equal(get('paper-scroll').scrollTop,321);assert.equal(get('paper-scroll').scrollLeft,101);assert.equal(run('zoom'),2.4);
run('referenceForward()');assert.equal(run('currentPage'),546);assert.equal(run('highlight.ref'),'2.3.13.5');
run("setLayout('fullscreen');setFit('width');openPage(545,null,null,false)");assert(bodyHtml.includes('full-reader'));assert(!bodyHtml.includes('v2-reader-head'));run('toggleDashboard(true)');assert(bodyHtml.includes('v2-dashboard visible'));run('toggleDashboard(false)');assert(bodyHtml.includes('v2-dashboard "'));
function swipe(a,b){const sc=get('paper-scroll');sc.fire('pointerdown',...a);sc.fire('pointermove',(a[0]+b[0])/2,(a[1]+b[1])/2);sc.fire('pointermove',...b);sc.fire('pointerup',...b)}
swipe([335,300],[65,300]);assert.equal(run('currentPage'),546);
swipe([65,300],[335,300]);assert.equal(run('currentPage'),545);
let sc=get('paper-scroll');sc.fire('pointerdown',145,350,1);sc.fire('pointerdown',245,350,2);sc.fire('pointermove',95,350,1);sc.fire('pointermove',295,350,2);sc.fire('pointerup',95,350,1);sc.fire('pointerup',295,350,2);assert.equal(run('zoom'),2);
let old=get('paper-scroll').scrollLeft;swipe([210,300],[170,300]);assert.equal(run('currentPage'),545);assert(get('paper-scroll').scrollLeft>=old);
run("setFit('width');toggleMarker()");assert(run('markMode'));swipe([75,180],[270,180]);assert.equal(run('currentPage'),545);assert.equal(run('markList(545).length'),1);assert(JSON.parse(store['bn navigator.pageMarks'])['545'].length===1);
run('undoMark()');assert.equal(run('markList(545).length'),0);
run("toggleMarker();setLayout('fullscreen');toggleFullChrome()");assert.equal(run('fullChrome'),false);run('toggleFullChrome()');assert(run('fullChrome'));
run("setLayout('standard');setFit('page')");assert.equal(run('fitMode'),'page');assert(get('orig-image').clientHeight<=get('paper-scroll').clientHeight+2);
console.log('PASS: actual Part VI clause 2.3.13.1→2.3.13.5→return/forward exact coordinates; fullscreen choices; pointer swipe, pinch, pan, persistent ink and undo (simulated DOM)');

// Mock the native Android bridge and verify UI requests and page persistence.
let nativeCalls=[];context.navigator={userAgent:'Android BNBCNavigatorNative/2.2'};context.prompt=(message,command)=>{assert.equal(message,'BNBC_NATIVE_UI');nativeCalls.push(command);return 'ok'};context.innerWidth=390;context.innerHeight=720;
run("setLayout('focus');setFit('width');openPage(545,'2.3.13.1',.4105,false)");
run("setLayout('fullscreen')");assert.equal(run('fitMode'),'height');assert(nativeCalls.includes('immersive:on'));assert(bodyHtml.includes('toggleReaderOrientation()'));
assert(get('orig-image').clientHeight>=get('paper-scroll').clientHeight-3);
run('toggleReaderOrientation()');assert.equal(run('readerOrientation'),'landscape');assert.equal(run('currentPage'),545);assert.equal(run('highlight.ref'),'2.3.13.1');assert.equal(run('fitMode'),'width');assert(nativeCalls.includes('rotate:landscape'));
run('toggleReaderOrientation()');assert.equal(run('readerOrientation'),'portrait');assert.equal(run('currentPage'),545);assert.equal(run('fitMode'),'height');assert(nativeCalls.includes('rotate:portrait'));
run("setFit('page')");assert(get('orig-image').clientHeight<=get('paper-scroll').clientHeight+2);
run("setLayout('focus')");assert(nativeCalls.includes('immersive:off'));run('leaveReader()');assert(nativeCalls.includes('rotate:auto'));
console.log('PASS: fullscreen height fit and whole-page fit, native hide/show, portrait/landscape, same PDF page and reference, orientation reset');
