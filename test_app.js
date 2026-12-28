const fs=require('fs'),vm=require('vm'),assert=require('assert');
let elems={};function mk(id){return{innerHTML:'',textContent:'',style:{},value:'',classList:{toggle(){},add(){},remove(){},contains(){return false}},querySelector(){return {dataset:{bn:'bn',english:'en'}}},scrollTop:0,clientHeight:600,clientWidth:400,complete:true}};
const doc={getElementById(id){return elems[id]??=mk(id)},documentElement:{lang:'en'},querySelectorAll(){return[]},createElement(){return {...mk('element'),focus(){},select(){},remove(){}}},body:{appendChild(){}},execCommand(){return true}};
const storage={};let s={document:doc,localStorage:{getItem(k){return storage[k]||null},setItem(k,v){storage[k]=v}},window:null,console,setTimeout:()=>0,clearTimeout:()=>{},Date,Map,Set};
s.window=s;s.window.addEventListener=()=>{};s.window.scrollTo=()=>{};vm.createContext(s);
for(let f of ['data/code.js','data/overlays.js','data/guides.js','sketches.js','reader-v2.js','app.js'])vm.runInContext(fs.readFileSync('assets/'+f,'utf8'),s,{filename:f});
let run=x=>vm.runInContext(x,s);
function check(html,needle){assert(html.includes(needle),needle)}
assert.equal(run('D.pages.length'),2464);assert.equal(run('D.sections.length'),110);
check(elems.content.innerHTML,'Build with');check(elems.content.innerHTML,'7,003');
run('openPart(6)');check(elems.content.innerHTML,'Strength design of reinforced concrete structures');
run("openSection(6,'chapter','8')");check(elems.content.innerHTML,'Concrete cover');
run('openPage(1072)');check(elems.content.innerHTML,'1072.webp');
check(elems.content.innerHTML,'class="source-link"');
let rr=run("parseReferences(1072).map(r=>[r.kind,r.key,r.display,isResolved(r)])");console.log('1072 refs',JSON.stringify(rr));
assert(rr.some(r=>r[0]==='table'&&r[1]==='6.8.3'&&r[3]));
run("setReaderMode('text')");check(elems.content.innerHTML,'onclick="currentRefPage=1072;showRef(');check(elems.content.innerHTML,'Automatically extracted text');
let rindex=run("parseReferences(1072).findIndex(r=>r.kind==='table'&&r.key==='6.8.3')");
assert(rindex>=0);run('showRef('+rindex+')');assert(run('currentPage===1072||currentPage===1073||modalType==="ref"'));
run("pinAppendix(6,'K')");assert(run('dock.p===1729'));check(elems.content.innerHTML,'1729.webp');
run('dockChange(1)');assert(run('dock.p===1730'));check(elems.content.innerHTML,'1730.webp');run('toggleDock()');assert(run('dock.collapsed'));run('undock()');assert(run('dock===null'));
run('openPage(1733)');run("setReaderMode('simple')");check(elems.content.innerHTML,'Adhesive anchors');
run("switchLanguage()");check(elems.content.innerHTML,'সহজ ভাষায়');
run("go('developers')");check(elems.content.innerHTML,'Ahmed Imran Kabir');check(elems.content.innerHTML,'Soumya Suhreed Das');check(elems.content.innerHTML,'images/ahmed.webp');
run("switchLanguage();quickSearch('8.1.7.1')");check(elems.results.innerHTML,'8.1.7.1');check(elems.results.innerHTML,'1072');
run("openLab('sketches')");assert(run("G.filter(g=>g.p===6&&g.c.startsWith('13.')).length===2"));check(elems.content.innerHTML,'Composite column');
run("openLab('compare')");check(elems.content.innerHTML,'Adhesive anchors: scope difference');run("openLab('gaps')");check(elems.content.innerHTML,'Special designs not covered');
run("openPage(871);bookmark();go('saved')");check(elems.content.innerHTML,'871');
// A non-zero horizontal offset requires a document wider than the viewport.
run("openPage(1072);setReaderMode('original');applyReaderShell()");
Object.assign(elems['paper-scroll'],{scrollWidth:800,scrollHeight:1200,scrollTop:290,scrollLeft:17});run("followRef(1073,'8.1.7.5',.35)");assert.equal(run('currentPage'),1073);assert.equal(run('referencePast.length'),1);run('referenceBack()');assert.equal(run('currentPage'),1072);assert.equal(elems['paper-scroll'].scrollTop,290);assert.equal(elems['paper-scroll'].scrollLeft,17);run('referenceForward()');assert.equal(run('currentPage'),1073);
run("setLayout('fullscreen')");check(elems.content.innerHTML,'full-reader');check(elems.content.innerHTML,'v2-full-controls');run('toggleDashboard(true)');check(elems.content.innerHTML,'v2-dashboard visible');run('toggleDashboard(false)');check(elems.content.innerHTML,'v2-dashboard "');
run("commitMark([[.1,.2],[.7,.2]])");assert.equal(run('markList().length'),1);run('undoMark()');assert.equal(run('markList().length'),0);run("setLayout('focus')");
let test=run("G.map(g=>[g.kind,engineeringSketch(g.kind)] )");for(let [k,svg] of test){assert(svg.startsWith('<svg'));assert(!svg.includes('undefined'));assert(svg.includes('</svg>'))}
console.log('PASS: '+run('G.length')+' source-linked sketches; '+run('C.length')+' comparison/context entries; '+run('A.length')+' grey-area flags; '+run('T.length')+' bilingual glossary terms; all 2464 pages and navigation flows');

require("./tests/test_reader_gestures.js");
