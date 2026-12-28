'use strict';
// Reader v2.0: local-only reading preferences, independent reference history, page gestures and ink.
let nativeImmersive=null, readerOrientation='auto', resizeSnapshot=null, resizeTimer=null, resizeExpiry=null, priorFullscreenFit=null;
let readerPrefs, referencePast=[], referenceFuture=[], marks={}, markMode=false, panelOpen=false, fitMode='width', pendingReading=null, fullChrome=true, readerGeneration=0, readingSaveTimer, gestureStop=null, lastTap=0;
const limit=(v,a,b)=>Math.max(a,Math.min(b,v));
function initReaderV2(){
 const p=stored('readerPrefs',{});
 readerPrefs={layout:['standard','focus','fullscreen'].includes(p.layout)?p.layout:'focus',fit:['width','page','height','custom'].includes(p.fit)?p.fit:'width',zoom:limit(+p.zoom||1,.35,5),swipe:p.swipe!==false,dashboard:p.dashboard===true,chrome:p.chrome!==false};
 fitMode=readerPrefs.fit;zoom=fitMode==='custom'?readerPrefs.zoom:1;fullChrome=readerPrefs.chrome;
 window.addEventListener('resize',()=>{
  if(screen!=='reader')return;
  clearTimeout(resizeTimer);let gen=readerGeneration;
  resizeTimer=setTimeout(()=>{if(screen!=='reader'||gen!==readerGeneration)return;let snap=resizeSnapshot?.p===currentPage?resizeSnapshot:captureReading();resizeSnapshot=null;clearTimeout(resizeExpiry);restoreViewport(snap,gen);refreshRotateControls()},130)
 });
 marks=stored('pageMarks',{});if(!marks||typeof marks!=='object'||Array.isArray(marks))marks={};
}
function storeReaderPrefs(){save('readerPrefs',readerPrefs)}
function nativeUI(command){
 if(typeof navigator==='undefined'||!String(navigator.userAgent||'').includes('BNBCNavigatorNative/')||typeof window.prompt!=='function')return false;
 try{return window.prompt('BNBC_NATIVE_UI',command)==='ok'}catch(e){return false}
}
function captureForResize(s){
 resizeSnapshot=s;clearTimeout(resizeExpiry);resizeExpiry=setTimeout(()=>{resizeSnapshot=null},1500);
}
function syncNativeReader(){
 let want=screen==='reader'&&readerPrefs.layout==='fullscreen';
 if(nativeImmersive!==want){if(nativeUI('immersive:'+(want?'on':'off')))nativeImmersive=want}
 if(screen!=='reader'&&readerOrientation!=='auto'){nativeUI('rotate:auto');readerOrientation='auto';resizeSnapshot=null}
}
function isLandscape(){return readerOrientation==='landscape'||(readerOrientation==='auto'&&typeof innerWidth!=='undefined'&&typeof innerHeight!=='undefined'&&innerWidth>innerHeight)}
function rotateTitle(){return isLandscape()?label('Switch to portrait','পোর্ট্রেট মোড'):label('Switch to landscape','ল্যান্ডস্কেপ মোড')}
function rotateButton(cls=''){return v2button('↻','toggleReaderOrientation()','rotate '+cls,rotateTitle())}
function refreshRotateControls(){
 for(let b of document.querySelectorAll?.('.v2-btn.rotate')||[]){b.setAttribute('aria-label',rotateTitle());b.setAttribute('title',rotateTitle())}
}
function toggleReaderOrientation(){
 if(screen!=='reader')return;
 let next=isLandscape()?'portrait':'landscape',s=captureReading();
 if(!nativeUI('rotate:'+next)){toast(label('Screen rotation requires the installed Android app.','স্ক্রিন ঘোরাতে ইনস্টল করা অ্যান্ড্রয়েড অ্যাপ প্রয়োজন।'));return}
 readerOrientation=next;
 // Landscape favors reading at page width; portrait fullscreen favors full height.
 // Explicit custom zoom is retained; the dashboard always offers all three fit modes.
 if(readerMode==='original'&&fitMode!=='custom'){fitMode=next==='landscape'?'width':readerPrefs.layout==='fullscreen'?'height':'width';zoom=1;s.fit=fitMode;s.z=1}
 panelOpen=false;captureForResize(s);reader(s);refreshRotateControls();
}
function applyReaderShell(){syncNativeReader();let a=$('app');if(!a)return;a.classList.toggle('reader-active',screen==='reader');for(let m of ['standard','focus','fullscreen'])a.classList.toggle('reader-'+m,screen==='reader'&&readerPrefs.layout===m)}
function readScroller(){return $(readerMode==='original'?'paper-scroll':'text-scroll')}
function captureReading(){
 let sc=readScroller(), inner=$('paper-inner');
 return {p:currentPage,ref:highlight?.ref||null,y:highlight?.y??null,mode:readerMode,z:zoom,fit:fitMode,pos:sc?{top:sc.scrollTop||0,left:sc.scrollLeft||0,w:sc.scrollWidth||inner?.clientWidth||1,h:sc.scrollHeight||inner?.clientHeight||1,vw:sc.clientWidth||0,vh:sc.clientHeight||0}:null};
}
function persistReading(){if(screen!=='reader')return;last={...last,...captureReading()};save('last',last)}
function scheduleReadingSave(){clearTimeout(readingSaveTimer);readingSaveTimer=setTimeout(persistReading,300)}
function resumeReading(){
 if(last?.p&&clampPage(last.p)){history=[];referencePast=[];referenceFuture=[];panelOpen=readerPrefs.dashboard;restoreReading({...last,mode:last.mode||readerMode,z:last.z||zoom,fit:last.fit||fitMode});}
 else openPage(1);
}
function openPage(p,ref=null,y=null,push=true){
 p=clampPage(p);if(!p){toast(label('Page number must be 1–2464','পৃষ্ঠা নম্বর ১–২৪৬৪ হতে হবে'));return}
 if(screen==='reader'){
  if(push&&(p!==currentPage||ref!==highlight?.ref||y!==highlight?.y)){history.push(captureReading());if(history.length>80)history.shift()}
 }else{history=[];referencePast=[];referenceFuture=[];panelOpen=readerPrefs.dashboard;markMode=false;fitMode=readerPrefs.layout==='fullscreen'&&readerPrefs.fit==='width'?'height':readerPrefs.fit;zoom=fitMode==='custom'?readerPrefs.zoom:1}
 currentPage=p;highlight=ref?{ref,y:y===null?null:+y}:null;screen='reader';pendingReading=null;rememberPage(p);closeModal();renderNav();reader(null);
}
function followRef(p,ref=null,y=null){
 if(!clampPage(p))return;
 if(screen==='reader'){
  referencePast.push(captureReading());if(referencePast.length>80)referencePast.shift();referenceFuture=[];panelOpen=false;markMode=false;fullChrome=true;
  openPage(p,ref,y,false);
 }else openPage(p,ref,y);
}
function restoreReading(s){currentPage=s.p;highlight=s.ref?{ref:s.ref,y:s.y??null}:null;readerMode=['original','text','simple'].includes(s.mode)?s.mode:'original';fitMode=s.fit||'width';zoom=limit(+s.z||1,.35,5);screen='reader';markMode=false;panelOpen=false;fullChrome=true;rememberPage(currentPage);closeModal();renderNav();reader(s)}
function referenceBack(){if(!referencePast.length)return;referenceFuture.push(captureReading());restoreReading(referencePast.pop());toast(label('Returned to your reading position','আগের পড়ার অবস্থানে ফিরেছেন'))}
function referenceForward(){if(!referenceFuture.length)return;referencePast.push(captureReading());restoreReading(referenceFuture.pop());toast(label('Reference reopened','রেফারেন্স পুনরায় খোলা হয়েছে'))}
function readerBack(){if(referencePast.length){referenceBack();return}if(history.length){restoreReading(history.pop());return}openSection(pageInfo(currentPage).part,pageInfo(currentPage).k,pageInfo(currentPage).id)}
function readerEscape(){if(panelOpen){toggleDashboard(false);return}if(markMode){toggleMarker();return}if(readerPrefs.layout==='fullscreen'){setLayout('focus');return}readerBack()}
function leaveReader(){persistReading();openSection(pageInfo(currentPage).part,pageInfo(currentPage).k,pageInfo(currentPage).id)}
function changePage(d){let p=currentPage+d;if(p>=1&&p<=D.pages.length){panelOpen=false;openPage(p,null,null,false)}}
function jumpPage(){let n=$('jump')?.value;panelOpen=false;openPage(n,null,null,true)}
function setReaderMode(m){if(!['original','text','simple'].includes(m))return;if(m===readerMode){toggleDashboard(false);return}readerMode=m;markMode=false;panelOpen=false;reader(null)}
function readerKeep(){let s=captureReading();reader(s)}
function toggleDashboard(force){panelOpen=typeof force==='boolean'?force:!panelOpen;readerPrefs.dashboard=panelOpen;storeReaderPrefs();if(screen==='reader')readerKeep()}
function setLayout(m){
 if(!['standard','focus','fullscreen'].includes(m))return;let s=screen==='reader'?captureReading():null,old=readerPrefs.layout;
 if(s&&old!==m){
  if(m==='fullscreen'){priorFullscreenFit={fit:fitMode,z:zoom};if(fitMode==='width'&&!isLandscape()&&readerMode==='original'){fitMode='height';zoom=1;s.fit=fitMode;s.z=1}}
  else if(old==='fullscreen'&&priorFullscreenFit){if(fitMode==='height'&&priorFullscreenFit.fit==='width'){fitMode='width';zoom=1;s.fit=fitMode;s.z=1}priorFullscreenFit=null}
  captureForResize(s);
 }
 readerPrefs.layout=m;panelOpen=false;readerPrefs.dashboard=false;storeReaderPrefs();closeModal();if(screen==='reader')reader(s);else toast(label('Reader preference saved','পাঠের পছন্দ সংরক্ষিত'))
}
function cycleFullscreen(){setLayout(readerPrefs.layout==='fullscreen'?'focus':'fullscreen')}
function toggleFullChrome(){fullChrome=!fullChrome;readerPrefs.chrome=fullChrome;storeReaderPrefs();$('content')?.querySelector?.('.v2-reader')?.classList.toggle('v2-chrome-hidden',!fullChrome)}
function setFit(m){if(!['width','page','height'].includes(m))return;let s=screen==='reader'?captureReading():null;fitMode=m;priorFullscreenFit=null;readerPrefs.fit=m;readerPrefs.zoom=1;zoom=1;storeReaderPrefs();if(screen==='reader'){if(s){s.fit=m;s.z=1}s&&delete s.pos;reader(s)}}
function toggleSwipe(){readerPrefs.swipe=!readerPrefs.swipe;storeReaderPrefs();if(screen==='reader')readerKeep();else showReaderPrefs()}
function showReaderPrefs(){modal(modTitle(label('Reader preferences','পাঠের পছন্দ'))+preferencesHtml()+'<p class="subtle">'+label('Fullscreen hides Android system bars. Use Fit height to fill the screen, Whole page to see all edges, or Fit width to read larger text. Swipe from the system edge to reveal navigation.','পূর্ণপর্দায় অ্যান্ড্রয়েডের সিস্টেম বার লুকায়। উচ্চতা ফিট, পুরো পৃষ্ঠা অথবা প্রস্থ ফিট বেছে নিন। সিস্টেম নেভিগেশন আনতে কিনারা থেকে সোয়াইপ করুন।')+'</p>','readerPrefs')}
function preferencesHtml(){return '<div class="v2-group"><div class="v2-label">'+label('Viewing mode','দেখার মোড')+'</div><div class="v2-options">'+[['standard','Standard','সাধারণ'],['focus','Focus','ফোকাস'],['fullscreen','Fullscreen','পূর্ণপর্দা']].map(([v,a,b])=>'<button class="v2-choice '+(readerPrefs.layout===v?'on':'')+'" onclick="setLayout(\''+v+'\')">'+label(a,b)+'</button>').join('')+'</div></div><div class="v2-group"><div class="v2-label">'+label('Page fit','পৃষ্ঠা ফিট')+'</div><div class="v2-options"><button class="v2-choice '+(fitMode==='width'?'on':'')+'" onclick="setFit(\'width\')">'+label('Fit width','প্রস্থ ফিট')+'</button><button class="v2-choice '+(fitMode==='page'?'on':'')+'" onclick="setFit(\'page\')">'+label('Whole page','পুরো পৃষ্ঠা')+'</button><button class="v2-choice '+(fitMode==='height'?'on':'')+'" onclick="setFit(\'height\')">'+label('Fill height','উচ্চতা ফিট')+'</button></div></div><button class="v2-setting" onclick="toggleSwipe()"><span>'+label('Swipe to turn pages','সোয়াইপ করে পৃষ্ঠা বদলান')+'</span><span class="v2-switch '+(readerPrefs.swipe?'on':'')+'">'+(readerPrefs.swipe?label('On','চালু'):label('Off','বন্ধ'))+'</span></button>'}
function markList(p=currentPage){return Array.isArray(marks[String(p)])?marks[String(p)]:[]}
function markPaths(p=currentPage){return markList(p).map(s=>'<path d="'+markPath(s)+'"/>').join('')}
function markPath(points){if(!Array.isArray(points)||!points.length)return '';return points.map((q,i)=>(i?'L':'M')+Math.round(limit(+q[0]||0,0,1)*1000)+' '+Math.round(limit(+q[1]||0,0,1)*1000)).join(' ')+(points.length===1?' l.01 .01':'')}
function paintMarks(){let g=$('saved-marks');if(g)g.innerHTML=markPaths();let n=$('markcount');if(n)n.textContent=markList().length}
function saveMarks(){try{localStorage.setItem('bn navigator.pageMarks',JSON.stringify(marks));return true}catch(e){toast(label('Device storage is full; new highlight may not survive restart.','ডিভাইসের স্টোরেজ পূর্ণ; নতুন হাইলাইট সংরক্ষিত নাও থাকতে পারে।'));return false}}
function commitMark(points){if(points.length===0)return;let set=markList().slice();if(set.length>=120){toast(label('Highlight limit reached for this page. Undo or clear marks.','এই পৃষ্ঠার হাইলাইট সীমা পূর্ণ। মুছে আবার চেষ্টা করুন।'));return}set.push(points.slice(0,350));marks[String(currentPage)]=set;saveMarks();paintMarks()}
function toggleMarker(){if(readerMode!=='original'){setReaderMode('original')}markMode=!markMode;panelOpen=false;readerKeep();if(markMode)toast(label('Drag over lines to highlight. Two fingers zoom.','লাইনের উপর আঙুল টানুন। দুই আঙুলে জুম করুন।'))}
function undoMark(){let list=markList().slice();if(!list.length)return;list.pop();if(list.length)marks[String(currentPage)]=list;else delete marks[String(currentPage)];saveMarks();paintMarks();if(panelOpen)readerKeep()}
function confirmClearMarks(){modal(modTitle(label('Clear highlights?','হাইলাইট মুছবেন?'))+'<p>'+label('Remove all your highlights on this page only?','শুধু এই পৃষ্ঠার সব হাইলাইট মুছে ফেলবেন?')+'</p>'+btn(label('Clear this page','এই পৃষ্ঠা মুছুন'),'clearMarks()','danger full'),'clearMarks')}
function clearMarks(){delete marks[String(currentPage)];saveMarks();closeModal();readerKeep()}
function bookmark(){let i=bookmarks.findIndex(b=>b.p===currentPage&&b.ref===(highlight?.ref||null));if(i>=0){bookmarks.splice(i,1);toast(label('Bookmark removed','বুকমার্ক সরানো হয়েছে'))}else{bookmarks.unshift({p:currentPage,ref:highlight?.ref||null,y:highlight?.y??null,time:Date.now()});toast(label('Page saved','পৃষ্ঠা সংরক্ষিত'))}save('bookmarks',bookmarks);readerKeep()}
function toggleSourceLinks(){sourceLinks=!sourceLinks;save('sourceLinks',sourceLinks);readerKeep()}
function updateZoom(v,anchor=null,remember=true){
 let sc=$('paper-scroll'),inner=$('paper-inner');if(!sc||!inner)return;v=limit(+v||1,.35,5);
 let r=inner.getBoundingClientRect?.(), sr=sc.getBoundingClientRect?.(), a=anchor;
 if(!a&&r&&sr&&r.width&&r.height)a={x:sr.left+sr.width/2,y:sr.top+sr.height/2,nx:(sr.left+sr.width/2-r.left)/r.width,ny:(sr.top+sr.height/2-r.top)/r.height};
 zoom=v;inner.style.marginTop='0px';inner.style.width=(100*v)+'%';fitMode='custom';
 if(a&&inner.getBoundingClientRect){let n=inner.getBoundingClientRect();sc.scrollLeft+=(n.left+a.nx*n.width-a.x);sc.scrollTop+=(n.top+a.ny*n.height-a.y)}
 let z=$('zoomlabel');if(z)z.textContent=Math.round(zoom*100)+'%';let range=$('zoom');if(range)range.value=zoom;
 if(remember){readerPrefs.fit='custom';readerPrefs.zoom=zoom;storeReaderPrefs();scheduleReadingSave()}
}
function zoomStep(d){updateZoom(zoom+d)}
function fittedZoom(sc,im){if(fitMode==='width')return 1;if((fitMode==='page'||fitMode==='height')&&im.naturalWidth&&im.naturalHeight&&sc.clientWidth&&sc.clientHeight){let f=(sc.clientHeight-2)/(im.naturalHeight/im.naturalWidth*sc.clientWidth);return limit(fitMode==='page'?Math.min(1,f):f,.35,5)}return limit(zoom,.35,5)}
function restoreViewport(state,gen){
 let sc=readScroller();if(!sc)return;let im=$('orig-image'),inner=$('paper-inner');
 const apply=()=>{if(gen!==readerGeneration||screen!=='reader')return;
  if(readerMode==='original'&&inner&&im){zoom=fittedZoom(sc,im);inner.style.width=100*zoom+'%';inner.style.marginTop=Math.max(0,(sc.clientHeight-im.clientHeight)/2)+'px';let z=$('zoomlabel');if(z)z.textContent=Math.round(zoom*100)+'%';let range=$('zoom');if(range)range.value=zoom;}
  if(state?.pos&&state.mode===readerMode){
   let a=state.pos;sc.scrollTop=Math.max(0,a.h&&sc.scrollHeight?a.top*sc.scrollHeight/a.h:a.top);sc.scrollLeft=Math.max(0,a.w<=a.vw&&readerMode==='original'&&im?(im.clientWidth-sc.clientWidth)/2:a.w&&sc.scrollWidth?a.left*sc.scrollWidth/a.w:a.left);
  }else if(highlight&&highlight.y!==null){
   if(readerMode==='original'&&im){sc.scrollTop=Math.max(0,im.clientHeight*highlight.y-sc.clientHeight*.19);sc.scrollLeft=Math.max(0,(im.clientWidth-sc.clientWidth)/2)}
   else if(readerMode==='text'){let ref=Array.from(sc.querySelectorAll?.('[data-ref-key]')||[]).find(n=>n.dataset.refKey===highlight.ref);if(ref&&ref.getBoundingClientRect){sc.scrollTop+=ref.getBoundingClientRect().top-sc.getBoundingClientRect().top-sc.clientHeight*.19;}else sc.scrollTop=Math.max(0,sc.scrollHeight*highlight.y-sc.clientHeight*.19)}
  }else{sc.scrollTop=0;sc.scrollLeft=zoom>1&&im?Math.max(0,(im.clientWidth-sc.clientWidth)/2):0}
  scheduleReadingSave();
 };
 if(im&&!im.complete)im.addEventListener?.('load',apply,{once:true});else apply();
}
function paper(p){return '<div class="v2-sheet" id="paper-scroll" tabindex="0" aria-label="'+label('Original code page. Swipe to turn, pinch to zoom','মূল কোড পৃষ্ঠা। সোয়াইপে পৃষ্ঠা, পিঞ্চে জুম')+'"><div class="paper-inner" id="paper-inner" style="width:'+zoom*100+'%"><img draggable="false" id="orig-image" alt="'+pageName(p)+'" src="pages/'+String(p).padStart(4,'0')+'.webp" loading="eager">'+originalLinks(p)+(highlight&&highlight.y!==null?'<div class="hl" style="top:'+highlight.y*100+'%"></div>':'')+'<svg class="v2-ink" viewBox="0 0 1000 1000" preserveAspectRatio="none" aria-hidden="true"><g id="saved-marks">'+markPaths(p)+'</g><path id="live-mark"/></svg></div></div>'}
function v2icon(n){return ({menu:'☰',back:'‹',left:'‹',right:'›',expand:'⛶',collapse:'▣',mark:'✎',undo:'↶',redo:'↷',close:'×',star:'☆'})[n]||n}
function v2button(text,call,cls='',title=''){return '<button class="v2-btn '+cls+'" onclick="'+call+'" '+(title?'aria-label="'+esc(title)+'" title="'+esc(title)+'"':'')+'>'+text+'</button>'}
function refControls(){return '<div class="v2-refbar '+(!referencePast.length&&!referenceFuture.length?'empty-ref':'')+'">'+(referencePast.length?v2button('↶ '+label('Return','ফিরুন'),'referenceBack()','return','Return to previous reading position'):'')+(referenceFuture.length?v2button(label('Reference','রেফারেন্স')+' ↷','referenceForward()','return','Go forward to reference'):'')+'</div>'}
function dashboardHtml(p,pg,s,refs,pn,saved){
 return '<div class="v2-panel-shade '+(panelOpen?'visible':'')+'" onclick="toggleDashboard(false)"></div><aside class="v2-dashboard '+(panelOpen?'visible':'')+'" id="reader-dashboard" aria-label="'+label('Reader dashboard','রিডার ড্যাশবোর্ড')+'"><div class="v2-panel-head"><div><b>'+label('Reading tools','পাঠের সরঞ্জাম')+'</b><small>'+pageName(p)+'</small></div>'+v2button('×','toggleDashboard(false)','close','Hide dashboard')+'</div><div class="v2-panel-body">'+preferencesHtml()+'<div class="v2-group"><div class="v2-label">'+label('Orientation','পর্দার দিক')+'</div><div class="v2-options">'+v2button('↻ '+rotateTitle(),'toggleReaderOrientation()','rotate-action')+'</div></div><div class="v2-group"><div class="v2-label">'+label('Content','বিষয়বস্তু')+'</div><div class="v2-options">'+[['original',label('Original','মূল')],['text',label('Linked text','লিংক পাঠ্য')],['simple',label('Simplify','সহজ ভাষা')]].map(([m,t])=>'<button class="v2-choice '+(m===readerMode?'on':'')+'" onclick="setReaderMode(\''+m+'\')">'+t+'</button>').join('')+'</div></div><div class="v2-group"><div class="v2-label">'+label('Jump to page','পৃষ্ঠা নম্বর')+'</div><div class="v2-jump"><input id="jump" aria-label="PDF page number" inputmode="numeric" value="'+p+'" onkeydown="if(event.key===\'Enter\')jumpPage()"><span>/ 2464</span>'+v2button(label('Go','যান'),'jumpPage()','solid')+'</div></div>'+(readerMode==='original'?'<div class="v2-group"><div class="v2-label">'+label('Zoom','জুম')+' <b id="zoomlabel">'+Math.round(zoom*100)+'%</b></div><div class="v2-zoom">'+v2button('−','zoomStep(-.25)','','Zoom out')+'<input id="zoom" type="range" aria-label="Zoom" min=".35" max="5" step=".05" value="'+zoom+'" oninput="updateZoom(this.value)">'+v2button('+','zoomStep(.25)','','Zoom in')+'</div><div class="v2-options">'+v2button(sourceLinks?label('Links on','লিংক চালু'):label('Links off','লিংক বন্ধ'),'toggleSourceLinks()','')+v2button(label('Highlight','হাইলাইট'),'toggleMarker()',markMode?'solid':'')+'</div><div class="v2-options">'+v2button('↶ '+label('Undo mark','হাইলাইট ফেরত'),'undoMark()')+v2button(label('Clear marks','মুছুন'),'confirmClearMarks()')+'</div></div>':'')+'<div class="v2-group"><div class="v2-label">'+label('References and notes','রেফারেন্স ও নোট')+'</div><div class="v2-options">'+v2button('↗ '+label('Refs','রেফ')+' ('+refs.length+')','showAllRefs('+p+')')+v2button('▤ '+label('Appendix','অ্যাপেন্ডিক্স'),'showAppendices('+pg.part+')')+v2button(saved?'★ '+label('Saved','সংরক্ষিত'):'☆ '+label('Save','সংরক্ষণ'),'bookmark()')+'</div><div class="v2-options">'+v2button(label('Bengali aid','বাংলা সহায়তা'),'translateAid()')+v2button(label('Chapter index','অধ্যায় সূচি'),'leaveReader()')+'</div><div class="v2-options">'+v2button(label('Related guides','সম্পর্কিত গাইড'),'showChapterGuides()')+(pn.guides.length?v2button('⌁ '+label('Sketches','চিত্র'),'showPageGuides()'):'')+(pn.compare.length?v2button('⇄ '+label('Compare','তুলনা'),'showPageCompare()'):'')+(pn.gaps.length?v2button('⚑ '+label('Scope','পরিধি'),'showPageGaps()'):'')+'</div></div><div class="v2-group"><div class="v2-label">'+label('Clauses on this page','এই পৃষ্ঠার ধারা')+'</div><div class="list">'+(byPage.get(p)||[]).slice(0,32).map(c=>rowCard('§',esc(c[1])+' · '+esc(c[4]),pageName(p),'followRef('+p+',\''+c[1]+'\','+c[3]+')')).join('')+'</div></div><p class="v2-help">'+label('Read: swipe left/right at fit width; drag to pan when zoomed. Pinch with two fingers. Highlight: activate the marker, then drag over a line. Your highlights stay on this device.','পড়ুন: প্রস্থ ফিটে বামে/ডানে সোয়াইপ; জুমে টেনে দেখুন। দুই আঙুলে জুম। হাইলাইট: মার্কার চালু করে লাইনে টানুন। হাইলাইট এই ডিভাইসে থাকে।')+'</p></div></aside>'
}
function reader(state=null){
 if(gestureStop){gestureStop();gestureStop=null}
 applyReaderShell();let p=currentPage,pg=pageInfo(p),s=secFor(p),refs=refSummary(p),pn=pageNotes(p),saved=bookmarks.some(x=>x.p===p&&x.ref===(highlight?.ref||null));currentRefPage=p;
 let full=readerPrefs.layout==='fullscreen',title=partStr(pg.part)+' · '+secStr(s),subtitle=pageName(p)+(highlight?' · § '+esc(highlight.ref):'');
 let top='<header class="v2-reader-head">'+v2button('‹','leaveReader()','back','Chapter index')+'<div class="v2-context"><b>'+title+'</b><small>'+subtitle+'</small></div>'+rotateButton()+v2button('☰','toggleDashboard()','menu','Toggle reading dashboard')+v2button(full?'▣':'⛶','cycleFullscreen()','','Toggle fullscreen')+'</header>';
 let nav='<footer class="v2-reader-foot">'+v2button('‹','changePage(-1)','nav-arrow','Previous page')+refControls()+'<button class="v2-page-number" onclick="toggleDashboard()"><b>'+p+'</b><small> / 2464</small></button>'+(readerMode==='original'?v2button('✎','toggleMarker()',markMode?'mark active':'mark','Toggle highlight mode'):'')+v2button('›','changePage(1)','nav-arrow','Next page')+'</footer>';
 let floating='<button class="v2-reveal-controls" onclick="toggleFullChrome()" aria-label="Show fullscreen controls">☰</button><div class="v2-full-top">'+rotateButton('floating')+v2button('☰','toggleDashboard()','floating','Show reading dashboard')+v2button('−','toggleFullChrome()','floating','Hide fullscreen controls')+v2button('▣','cycleFullscreen()','floating','Exit fullscreen')+'</div><div class="v2-full-bottom">'+refControls()+'<div class="v2-full-controls">'+v2button('‹','changePage(-1)','floating','Previous page')+'<button class="v2-full-page" onclick="toggleDashboard()">'+p+' / 2464</button>'+(readerMode==='original'?v2button('✎','toggleMarker()',markMode?'floating active':'floating','Toggle highlight mode'):'')+v2button('›','changePage(1)','floating','Next page')+'</div></div>';
 let doc=readerMode==='original'?paper(p):'<div class="v2-text-scroll" id="text-scroll" tabindex="0">'+(readerMode==='text'?'<div class="notice">'+label('Automatically extracted text. Check formulas, tables and wording against the original page.','স্বয়ংক্রিয় নিষ্কাশিত পাঠ্য। সূত্র, টেবিল ও শব্দ মূল পৃষ্ঠায় যাচাই করুন।')+'</div><div class="reader-text">'+refText(p)+'</div>':simplify(p))+'</div>';
 setContent('<div class="v2-reader '+(full?'full-reader':'')+' '+(full&&!fullChrome?'v2-chrome-hidden':'')+' '+(markMode?'marking':'')+'">'+(!full?top:'')+'<div class="v2-workspace '+(dock&&!full?'docked':'')+'">'+doc+(dock&&!full?'<div class="v2-dock-wrap">'+dockHtml()+'</div>':'')+'</div>'+(!full?nav:floating)+(markMode?'<div class="v2-mark-hint"><span>✎ '+label('Highlight mode','হাইলাইট মোড')+'</span><span id="markcount">'+markList().length+'</span>'+v2button('↶','undoMark()','','Undo highlight')+v2button(label('Done','শেষ'),'toggleMarker()','solid')+'</div>':'')+dashboardHtml(p,pg,s,refs,pn,saved)+'</div>');
 let gen=++readerGeneration;restoreViewport(state,gen);bindReaderGestures(gen);
}
// Pointer gesture handling. Explicit highlight mode avoids mixing horizontal page-turn swipes with ink.
function bindReaderGestures(gen){
 let sc=readScroller();if(!sc?.addEventListener)return;
 let inner=$('paper-inner'),pts=new Map(),drag=null,pinch=null,stroke=null,moved=false,blockClickUntil=0,lastMove=0,velocity={x:0,y:0},raf=0,orig=readerMode==='original';
 const handlers=[];
 const add=(name,fn,opts)=>{sc.addEventListener(name,fn,opts);handlers.push([name,fn,opts])};
 const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
 const pos=e=>({x:e.clientX,y:e.clientY});
 const stopLive=()=>{stroke=null;$('live-mark')?.setAttribute('d','')};
 const normalized=a=>{let r=inner.getBoundingClientRect();return [limit((a.x-r.left)/r.width,0,1),limit((a.y-r.top)/r.height,0,1)]};
 function beginPinch(){if(!orig||pts.size<2)return;let [a,b]=Array.from(pts.values()),mid={x:(a.x+b.x)/2,y:(a.y+b.y)/2};let n=normalized(mid);pinch={d:Math.max(1,dist(a,b)),z:zoom,nx:n[0],ny:n[1]};moved=true;stopLive()}
 function down(e){if(e.pointerType==='mouse'&&e.button!==0)return;if(!orig&&e.pointerType==='mouse')return;if(raf)cancelAnimationFrame(raf);let q=pos(e);pts.set(e.pointerId,q);
  if(pts.size===1){drag={x:q.x,y:q.y,top:sc.scrollTop,left:sc.scrollLeft,time:Date.now(),last:q,atLeft:sc.scrollLeft<=2,atRight:sc.scrollLeft+sc.clientWidth>=sc.scrollWidth-2};moved=false;pinch=null;velocity={x:0,y:0};lastMove=Date.now();if(markMode&&orig){stroke=[normalized(q)];e.preventDefault()}}
  else if(pts.size===2)beginPinch();
 }
 function move(e){if(!pts.has(e.pointerId))return;let q=pos(e);pts.set(e.pointerId,q);if(pts.size>=2&&orig){if(!pinch)beginPinch();let [a,b]=Array.from(pts.values()),mid={x:(a.x+b.x)/2,y:(a.y+b.y)/2};updateZoom(pinch.z*dist(a,b)/pinch.d,{...mid,nx:pinch.nx,ny:pinch.ny},false);e.preventDefault();return}
  if(!drag||pinch)return;let dx=q.x-drag.x,dy=q.y-drag.y;if(Math.hypot(dx,dy)>7)moved=true;
  if(stroke&&markMode&&orig){let n=normalized(q),l=stroke[stroke.length-1];if(Math.hypot(n[0]-l[0],n[1]-l[1])>.002&&stroke.length<350)stroke.push(n);$('live-mark')?.setAttribute('d',markPath(stroke));e.preventDefault();return}
  if(orig&&moved){let now=Date.now(),dt=Math.max(1,now-lastMove);velocity={x:(drag.last.x-q.x)/dt,y:(drag.last.y-q.y)/dt};drag.last=q;lastMove=now;sc.scrollTop=drag.top-dy;sc.scrollLeft=drag.left-dx;e.preventDefault()}
 }
 function up(e){if(!pts.has(e.pointerId))return;let q=pos(e);pts.delete(e.pointerId);
  if(pinch){if(!pts.size){readerPrefs.fit='custom';readerPrefs.zoom=zoom;storeReaderPrefs();scheduleReadingSave();pinch=null;drag=null;blockClickUntil=Date.now()+400}return}
  if(pts.size||!drag)return;let dx=q.x-drag.x,dy=q.y-drag.y,elapsed=Date.now()-drag.time;
  if(stroke&&markMode&&orig){let s=stroke;stopLive();if(moved&&s.length>1)commitMark(s);blockClickUntil=Date.now()+400;drag=null;return}
  let widthFits=sc.scrollWidth<=sc.clientWidth+3,edge=(dx<0&&drag.atRight||dx>0&&drag.atLeft),horizontal=Math.abs(dx)>65&&Math.abs(dx)>Math.abs(dy)*1.45;
  if(readerPrefs.swipe&&horizontal&&elapsed<950&&(widthFits||edge)){blockClickUntil=Date.now()+400;drag=null;changePage(dx<0?1:-1);return}
  if(moved){blockClickUntil=Date.now()+360;
   if(orig&&Date.now()-lastMove<80&&Math.hypot(velocity.x,velocity.y)>.15&&typeof requestAnimationFrame==='function'){let vx=limit(velocity.x,-2.4,2.4)*16,vy=limit(velocity.y,-2.4,2.4)*16,frame=()=>{if(gen!==readerGeneration)return;vx*=.88;vy*=.88;sc.scrollLeft+=vx;sc.scrollTop+=vy;if(Math.hypot(vx,vy)>.6)raf=requestAnimationFrame(frame)};raf=requestAnimationFrame(frame)}
  }else if(orig&&!e.target?.closest?.('button')){let now=Date.now();if(now-lastTap<280){zoom>1.2?setFit('width'):updateZoom(2,{x:q.x,y:q.y,nx:normalized(q)[0],ny:normalized(q)[1]});lastTap=0;blockClickUntil=now+300}else lastTap=now}
  drag=null;scheduleReadingSave();
 }
 function cancel(){pts.clear();drag=null;pinch=null;stopLive();blockClickUntil=Date.now()+300}
 add('pointerdown',down,{passive:false});add('pointermove',move,{passive:false});add('pointerup',up);add('pointercancel',cancel);add('click',e=>{if(Date.now()<blockClickUntil||markMode&&orig){e.preventDefault();e.stopImmediatePropagation()}},true);
 add('scroll',scheduleReadingSave,{passive:true});add('keydown',e=>{if(e.key==='ArrowLeft'){e.preventDefault();changePage(-1)}if(e.key==='ArrowRight'){e.preventDefault();changePage(1)}});
 if(orig){add('wheel',e=>{if(e.ctrlKey){e.preventDefault();let q=pos(e),n=normalized(q);updateZoom(zoom*(e.deltaY>0?.9:1.1),{...q,nx:n[0],ny:n[1]})}},{passive:false})}
 gestureStop=()=>{handlers.forEach(([n,f,o])=>sc.removeEventListener(n,f,o));if(raf)cancelAnimationFrame(raf);stopLive()};
}
