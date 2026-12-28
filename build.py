#!/usr/bin/env python3
"""Build the self-contained WebView APK without an Android SDK."""
import struct as S, hashlib as H, zlib, zipfile, subprocess, pathlib, tempfile, sys, os, json
P=pathlib.Path(__file__).resolve().parent
VERSION=json.loads((P/'version.json').read_text(encoding='utf-8'))
def get_signing_material():
 key=pathlib.Path(os.environ.get('BNBC_SIGNING_KEY', P/'.local-signing/signing-key.pem')).resolve()
 cert=pathlib.Path(os.environ.get('BNBC_SIGNING_CERT', P/'.local-signing/signing-cert.pem')).resolve()
 if not key.is_file() or not cert.is_file():
  raise SystemExit('Signing material missing. Run scripts/create_dev_key.py for local testing, or supply your existing release key and certificate using environment variables.')
 pub1=subprocess.check_output(['openssl','pkey','-in',str(key),'-pubout'])
 pub2=subprocess.check_output(['openssl','x509','-in',str(cert),'-pubkey','-noout'])
 if pub1.strip()!=pub2.strip(): raise SystemExit('Signing key and certificate do not match.')
 return key,cert
def u16(v):return S.pack('<H',v)
def u32(v):return S.pack('<I',v)
def u64(v):return S.pack('<Q',v)
def pack(*v):return S.pack('<'+'I'*len(v),*v)
def lp(v):return u32(len(v))+v
def leb(v):
 b=bytearray()
 while v>=128:b.append((v&127)|128);v>>=7
 b.append(v);return bytes(b)
def align(b,n=4):
 while len(b)%n:b.append(0)
# DEX 035: tiny activity subclass, Android framework APIs only.
A='Landroid/app/Activity;'; M='Lbd/bnbc/navigator/MainActivity;'; B='Landroid/os/Bundle;'; W='Landroid/webkit/WebView;'; C='Landroid/content/Context;'; T='Landroid/webkit/WebSettings;'; V='Landroid/view/View;'; STR='Ljava/lang/String;'
WIN='Landroid/view/Window;'; CH='Landroid/webkit/WebChromeClient;'; F='Landroid/widget/FrameLayout;'
# Platform dialog and callback types; available since API 1.
AL='Landroid/app/AlertDialog;'; AB='Landroid/app/AlertDialog$Builder;'; CS='Ljava/lang/CharSequence;'; DI='Landroid/content/DialogInterface;'; LISTENER='Landroid/content/DialogInterface$OnClickListener;'
methods=[(A,'<init>','V',()),(M,'<init>','V',()),(A,'onCreate','V',(B,)),(M,'onCreate','V',(B,)),(A,'requestWindowFeature','Z',('I',)),(W,'<init>','V',(C,)),(W,'getSettings',T,()),(T,'setJavaScriptEnabled','V',('Z',)),(T,'setDomStorageEnabled','V',('Z',)),(T,'setAllowFileAccess','V',('Z',)),(T,'setAllowContentAccess','V',('Z',)),(T,'setAllowFileAccessFromFileURLs','V',('Z',)),(T,'setAllowUniversalAccessFromFileURLs','V',('Z',)),(T,'setBlockNetworkLoads','V',('Z',)),(F,'<init>','V',(C,)),(V,'setFitsSystemWindows','V',('Z',)),(V,'setBackgroundColor','V',('I',)),(F,'addView','V',(V,)),(A,'setContentView','V',(V,)),(W,'loadUrl','V',(STR,)),(CH,'<init>','V',()),(W,'setWebChromeClient','V',(CH,)),(A,'getWindow',WIN,()),(WIN,'setStatusBarColor','V',('I',)),(WIN,'setNavigationBarColor','V',('I',))]
methods += [
 (M,'onBackPressed','V',()),(M,'onClick','V',(DI,'I')),(A,'finish','V',()),
 (AB,'<init>','V',(C,)),(AB,'setTitle',AB,(CS,)),(AB,'setMessage',AB,(CS,)),
 (AB,'setPositiveButton',AB,(CS,LISTENER)),(AB,'setNegativeButton',AB,(CS,LISTENER)),
 (AB,'show',AL,())
]
# Local-only WebChromeClient bridge. Prompts are dispatched on Android's UI thread.
NC='Lbd/bnbc/navigator/ReaderChrome;'; JR='Landroid/webkit/JsPromptResult;'; OBJ='Ljava/lang/Object;'
SDK='Landroid/os/Build$VERSION;'; IC='Landroid/view/WindowInsetsController;'; IT='Landroid/view/WindowInsets$Type;'
methods += [
 (NC,'<init>','V',()),(NC,'onJsPrompt','Z',(W,STR,STR,STR,JR)),
 (T,'getUserAgentString',STR,()),(T,'setUserAgentString','V',(STR,)),(STR,'concat',STR,(STR,)),(STR,'equals','Z',(OBJ,)),
 (V,'getContext',C,()),(A,'setRequestedOrientation','V',('I',)),(WIN,'getDecorView',V,()),(V,'setSystemUiVisibility','V',('I',)),
 (WIN,'getInsetsController',IC,()),(IT,'systemBars','I',()),(IC,'setSystemBarsBehavior','V',('I',)),(IC,'hide','V',('I',)),(IC,'show','V',('I',)),
 (JR,'confirm','V',(STR,))
]
fields=[(SDK,'SDK_INT','I')]
extra_strings=['Exit app?','Are you sure you want to exit BNBC Navigator?','Exit app','Cancel',' BNBCNavigatorNative/2.2','BNBC_NATIVE_UI','immersive:on','immersive:off','rotate:landscape','rotate:portrait','rotate:auto','ok']
url='file:///android_asset/index.html'
def short(r,ps):return ''.join('L' if x.startswith('L') or x.startswith('[') else x for x in (r,*ps))
types=sorted({x for c,n,r,ps in methods for x in (c,r,*ps)}|{x for c,n,t in fields for x in (c,t)})
strings=sorted(set(types)|{n for c,n,r,ps in methods}|{short(r,ps) for c,n,r,ps in methods}|{url}|set(extra_strings)|{n for c,n,t in fields})
si={x:i for i,x in enumerate(strings)};ti={x:i for i,x in enumerate(types)}
protos=sorted({(r,ps) for c,n,r,ps in methods},key=lambda p:(ti[p[0]],tuple(ti[x] for x in p[1])))
pi={p:i for i,p in enumerate(protos)}
methods.sort(key=lambda m:(ti[m[0]],si[m[1]],pi[(m[2],m[3])]))
mi={m:i for i,m in enumerate(methods)}; fi={f:i for i,f in enumerate(fields)}
def inv(op,m,*regs):
 v=list(regs)+[0]*(5-len(regs))
 return [op|(len(regs)<<12)|(v[4]<<8),mi[m],v[0]|v[1]<<4|v[2]<<8|v[3]<<12]
def ins_method(c,n,r,*p):return (c,n,r,tuple(p))
def make_dex():
 ns,nt,np,nm=len(strings),len(types),len(protos),len(methods)
 so=112;to=so+4*ns;po=to+4*nt;fo=po+12*np;mo=fo+8*len(fields);co=mo+8*nm;do=co+64
 b=bytearray(do);maps=[(0x0000,1,0),(0x0001,ns,so),(0x0002,nt,to),(0x0003,np,po),(0x0004,len(fields),fo),(0x0005,nm,mo),(0x0006,2,co)]
 sl=[]
 for s in strings:
  sl.append(len(b));b+=leb(len(s))+s.encode()+b'\0'
 maps.append((0x2002,ns,sl[0]));align(b)
 plist={}
 for ps in [ps for _,ps in protos]+[(LISTENER,)]:
  if ps and ps not in plist:
   align(b);plist[ps]=len(b);b+=u32(len(ps))+b''.join(u16(ti[x]) for x in ps)
 if plist:maps.append((0x1001,len(plist),min(plist.values())))
 def code(ins,regs,inputs,outs,catch=None):
  align(b);off=len(b);b.extend(S.pack('<HHHHII',regs,inputs,outs,1 if catch else 0,0,len(ins)));b.extend(b''.join(u16(x) for x in ins))
  if catch:
   start,stop,handler=catch
   if len(ins)%2:b.extend(b'\0\0')
   b.extend(S.pack('<IHH',start,stop-start,1));b.extend(leb(1)+b'\0'+leb(handler))
  return off
 ctor=code(inv(0x70,ins_method(A,'<init>','V'),0)+[0x000e],1,1,1)
 i=inv(0x6f,ins_method(A,'onCreate','V',B),3,4)
 i += [0x1212] # const/4 v2, #1
 i += inv(0x6e,ins_method(A,'requestWindowFeature','Z','I'),3,2)
 i += inv(0x6e,ins_method(A,'getWindow',WIN),3)+[0x000c] # move-result-object v0
 i += [0x0114,0x1c1b,0xff10] # const v1, 0xff173943
 i += inv(0x6e,ins_method(WIN,'setStatusBarColor','V','I'),0,1)
 i += [0x0114,0x1c1b,0xff10]
 i += inv(0x6e,ins_method(WIN,'setNavigationBarColor','V','I'),0,1)
 i += [0x0022,ti[W]]+inv(0x70,ins_method(W,'<init>','V',C),0,3)
 i += [0x0122,ti[NC]]+inv(0x70,ins_method(NC,'<init>','V'),1)+inv(0x6e,ins_method(W,'setWebChromeClient','V',CH),0,1)
 i += inv(0x6e,ins_method(W,'getSettings',T),0)+[0x010c]
 i += inv(0x6e,ins_method(T,'getUserAgentString',STR),1)+[0x020c,0x041a,si[' BNBCNavigatorNative/2.2']]
 i += inv(0x6e,ins_method(STR,'concat',STR,STR),2,4)+[0x020c]+inv(0x6e,ins_method(T,'setUserAgentString','V',STR),1,2)+[0x1212]
 i += inv(0x6e,ins_method(T,'setJavaScriptEnabled','V','Z'),1,2)
 i += inv(0x6e,ins_method(T,'setDomStorageEnabled','V','Z'),1,2)
 i += inv(0x6e,ins_method(T,'setBlockNetworkLoads','V','Z'),1,2)
 i += [0x0212] # const/4 v2, 0
 for name in ('setAllowFileAccess','setAllowContentAccess','setAllowFileAccessFromFileURLs','setAllowUniversalAccessFromFileURLs'):
  i += inv(0x6e,ins_method(T,name,'V','Z'),1,2)
 i += [0x0122,ti[F]]+inv(0x70,ins_method(F,'<init>','V',C),1,3)
 i += [0x0214,0x1c1b,0xff10]+inv(0x6e,ins_method(V,'setBackgroundColor','V','I'),1,2)
 i += [0x1212]+inv(0x6e,ins_method(V,'setFitsSystemWindows','V','Z'),1,2)
 i += inv(0x6e,ins_method(F,'addView','V',V),1,0)
 i += inv(0x6e,ins_method(A,'setContentView','V',V),3,1)
 i += [0x011a,si[url]]+inv(0x6e,ins_method(W,'loadUrl','V',STR),0,1)+[0x000e]
 on=code(i,5,2,3)
 # Native Activity.onBackPressed: create an ordinary Android modal confirmation.
 # v3 is this Activity; v0 holds the builder, v1 the label, v2 null.
 j=[0x0022,ti[AB]]+inv(0x70,ins_method(AB,'<init>','V',C),0,3)
 for method,label in [('setTitle','Exit app?'),('setMessage','Are you sure you want to exit BNBC Navigator?')]:
  j += [0x011a,si[label]]+inv(0x6e,ins_method(AB,method,AB,CS),0,1)
 j += [0x011a,si['Exit app']]+inv(0x6e,ins_method(AB,'setPositiveButton',AB,CS,LISTENER),0,1,3)
 j += [0x011a,si['Cancel'],0x0212]+inv(0x6e,ins_method(AB,'setNegativeButton',AB,CS,LISTENER),0,1,2)
 j += inv(0x6e,ins_method(AB,'show',AL),0)+[0x000e]
 back=code(j,4,1,3)
 # DialogInterface.OnClickListener.onClick: BUTTON_POSITIVE is -1.
 # v1=this, v2=dialog, v3=which. Any other choice returns without closing.
 k=[0xf012,0x0333,5]+inv(0x6e,ins_method(A,'finish','V'),1)+[0x000e]
 clicked=code(k,4,3,1)
 # Chrome constructor and onJsPrompt: strict local URL and fixed commands only.
 nc_ctor=code(inv(0x70,ins_method(CH,'<init>','V'),0)+[0x000e],1,1,1)
 q=[];labels={};fixups=[]
 def emit(*u):q.extend(u)
 def call(op,c,n,r,ps,regs):q.extend(inv(op,ins_method(c,n,r,*ps),*regs))
 def label(name):labels[name]=len(q)
 def branch(op,name):fixups.append((len(q),name));emit(op,0)
 def equals(value,reg):
  emit(0x011a,si[value]);call(0x6e,STR,'equals','Z',(OBJ,),(1,reg));emit(0x020a)
 # p0=v6, view=v7, url=v8, message=v9, command=v10, result=v11.
 equals(url,8);branch(0x0238,'unhandled')
 equals('BNBC_NATIVE_UI',9);branch(0x0238,'unhandled')
 call(0x6e,V,'getContext',C,(),(7,));emit(0x000c,0x001f,ti[A])
 for command,dest in [('immersive:on','hide'),('immersive:off','show'),('rotate:landscape','landscape'),('rotate:portrait','portrait'),('rotate:auto','auto')]:
  equals(command,10);branch(0x0239,dest)
 branch(0x0029,'unhandled')
 for dest,orientation in [('landscape',6),('portrait',7),('auto',-1)]:
  label(dest);emit(0x0213,orientation&0xffff);call(0x6e,A,'setRequestedOrientation','V',('I',),(0,2));branch(0x0029,'handled')
 # v5 is the hide/show selector. On API 30+ use platform WindowInsetsController;
 # older devices use the immersive-sticky system UI flags.
 label('hide');emit(0x1512);branch(0x0029,'bars')
 label('show');emit(0x0512)
 label('bars');call(0x6e,A,'getWindow',WIN,(),(0,));emit(0x030c)
 emit(0x0260,fi[(SDK,'SDK_INT','I')],0x0413,30);branch(0x4234,'legacy')
 call(0x6e,WIN,'getInsetsController',IC,(),(3,));emit(0x040c);branch(0x0438,'legacy')
 call(0x71,IT,'systemBars','I',(),());emit(0x020a);branch(0x0538,'modern_show')
 emit(0x2112);call(0x72,IC,'setSystemBarsBehavior','V',('I',),(4,1))
 call(0x72,IC,'hide','V',('I',),(4,2));branch(0x0029,'handled')
 label('modern_show');call(0x72,IC,'show','V',('I',),(4,2));branch(0x0029,'handled')
 label('legacy');call(0x6e,WIN,'getDecorView',V,(),(3,));emit(0x030c,0x0212);branch(0x0538,'legacy_set')
 emit(0x0213,0x1706)
 label('legacy_set');call(0x6e,V,'setSystemUiVisibility','V',('I',),(3,2))
 label('handled');emit(0x011a,si['ok']);call(0x6e,JR,'confirm','V',(STR,),(11,1));emit(0x1212,0x020f)
 label('unhandled');emit(0x0212,0x020f)
 for at,dest in fixups:q[at+1]=(labels[dest]-at)&0xffff
 prompt_code=code(q,12,6,2)
 maps.append((0x2001,6,ctor))
 def class_data(c,ctor_off,virtuals):
  at=len(b);b.extend(bytes([0,0,1,len(virtuals)])+leb(mi[ins_method(c,'<init>','V')])+leb(0x10001)+leb(ctor_off))
  prev=0
  for method_index,access,offset in sorted(virtuals):
   b.extend(leb(method_index-prev)+leb(access)+leb(offset));prev=method_index
  return at
 cd=class_data(M,ctor,[(mi[ins_method(M,'onCreate','V',B)],4,on),(mi[ins_method(M,'onBackPressed','V')],1,back),(mi[ins_method(M,'onClick','V',DI,'I')],1,clicked)])
 nc_cd=class_data(NC,nc_ctor,[(mi[ins_method(NC,'onJsPrompt','Z',W,STR,STR,STR,JR)],1,prompt_code)])
 maps.append((0x2000,2,cd));align(b);mapoff=len(b);maps.append((0x1000,1,mapoff));maps.sort(key=lambda m:m[2])
 b+=u32(len(maps))+b''.join(S.pack('<HHII',typ,0,num,off) for typ,num,off in maps)
 for j,off in enumerate(sl):b[so+j*4:so+j*4+4]=u32(off)
 for j,x in enumerate(types):b[to+j*4:to+j*4+4]=u32(si[x])
 for j,(r,ps) in enumerate(protos):b[po+j*12:po+j*12+12]=pack(si[short(r,ps)],ti[r],plist.get(ps,0))
 for j,(c,n,t) in enumerate(fields):b[fo+j*8:fo+j*8+8]=S.pack('<HHI',ti[c],ti[t],si[n])
 for j,(c,n,r,ps) in enumerate(methods):b[mo+j*8:mo+j*8+8]=S.pack('<HHI',ti[c],pi[(r,ps)],si[n])
 for j,values in enumerate(sorted([(ti[M],1,ti[A],plist[(LISTENER,)],0xffffffff,0,cd,0),(ti[NC],1,ti[CH],0,0xffffffff,0,nc_cd,0)])):
  b[co+j*32:co+(j+1)*32]=pack(*values)
 b[:8]=b'dex\n035\0';b[32:112]=pack(len(b),112,0x12345678,0,0,mapoff,ns,so,nt,to,np,po,len(fields),fo,nm,mo,2,co,len(b)-do,do)
 b[12:32]=H.sha1(b[32:]).digest();b[8:12]=u32(zlib.adler32(b[12:])&0xffffffff)
 return bytes(b)
# Binary AndroidManifest XML, with framework attribute resource-map entries.
def manifest():
 uri='http://schemas.android.com/apk/res/android'
 attrs={'label':0x01010001,'icon':0x01010002,'name':0x01010003,'exported':0x01010010,'configChanges':0x0101001f,'screenOrientation':0x0101001e,'minSdkVersion':0x0101020c,'targetSdkVersion':0x01010270,'versionCode':0x0101021b,'versionName':0x0101021c,'allowBackup':0x01010280,'usesCleartextTraffic':0x010104ec,'enableOnBackInvokedCallback':0x0101066c}
 ss=list(attrs)+['android',uri,'manifest','package','bd.bnbc.navigator',VERSION['versionName'],'uses-sdk','application',"BNBC Navigator",'activity','bd.bnbc.navigator.MainActivity','intent-filter','action','android.intent.action.MAIN','category','android.intent.category.LAUNCHER']
 idx={s:i for i,s in enumerate(ss)};nil=0xffffffff
 def ix(s):return nil if s is None else idx[s]
 def chunk(t,hs,body):return S.pack('<HHI',t,hs,8+len(body))+body
 data=b'';offs=[]
 for s in ss:
  a=s.encode('utf-8');offs.append(len(data));data+=bytes([len(s),len(a)])+a+b'\0'
 data+=b'\0'*(-len(data)%4)
 sp=chunk(1,28,pack(len(ss),0,0x100,28+4*len(ss),0)+b''.join(u32(x)for x in offs)+data)
 rm=chunk(0x180,8,b''.join(u32(x) for x in attrs.values()))
 def node(t,body):return chunk(t,16,pack(1,nil)+body)
 def ns(t):return node(t,pack(ix('android'),ix(uri)))
 def att(name,typ,val,ns=uri):
  return pack(ix(ns),ix(name),ix(val) if typ==3 else nil)+S.pack('<HBBI',8,0,typ,ix(val) if typ==3 else val)
 def st(tag,aa=[]):return node(0x102,pack(nil,ix(tag))+S.pack('<HHHHHH',20,20,len(aa),0,0,0)+b''.join(aa))
 def en(tag):return node(0x103,pack(nil,ix(tag)))
 body=sp+rm+ns(0x100)+st('manifest',[att('package',3,'bd.bnbc.navigator',None),att('versionCode',16,VERSION['versionCode']),att('versionName',3,VERSION['versionName'])])+st('uses-sdk',[att('minSdkVersion',16,VERSION['minSdk']),att('targetSdkVersion',16,VERSION['targetSdk'])])+en('uses-sdk')+st('application',[att('label',3,"BNBC Navigator"),att('icon',1,0x7f010000),att('allowBackup',18,0),att('usesCleartextTraffic',18,0),att('enableOnBackInvokedCallback',18,0)])+st('activity',[att('name',3,'bd.bnbc.navigator.MainActivity'),att('exported',18,0xffffffff),att('configChanges',17,0xde0)])+st('intent-filter')+st('action',[att('name',3,'android.intent.action.MAIN')])+en('action')+st('category',[att('name',3,'android.intent.category.LAUNCHER')])+en('category')+en('intent-filter')+en('activity')+en('application')+en('manifest')+ns(0x101)
 return chunk(3,8,body)
def resource_table():
 def ch(t,hs,body):return S.pack('<HHI',t,hs,len(body)+8)+body
 def sp(strings):
  data=b'';offs=[]
  for q in strings:
   v=q.encode();offs.append(len(data));data+=bytes([len(q),len(v)])+v+b'\0'
  data+=b'\0'*(-len(data)%4)
  return ch(1,28,pack(len(strings),0,0x100,28+4*len(strings),0)+b''.join(u32(x) for x in offs)+data)
 glob=sp(['res/drawable/bnbc_icon.png']);ts=sp(['drawable']);ks=sp(['bnbc_icon'])
 spec=ch(0x202,16,S.pack('<BBHI',1,0,0,1)+u32(0x40000000))
 cfg=u32(64)+bytes(60);hdrsize=20+len(cfg)
 typ=ch(0x201,hdrsize,S.pack('<BBHII',1,0,0,1,hdrsize+4)+cfg+u32(0)+S.pack('<HHI',8,0,0)+S.pack('<HBBI',8,0,3,0))
 name='bd.bnbc.navigator'.encode('utf-16le').ljust(256,b'\0')
 pkg=ch(0x200,288,u32(0x7f)+name+pack(288,1,288+len(ts),1,0)+ts+ks+spec+typ)
 return ch(2,12,u32(1)+glob+pkg)
# APK Signature Scheme v2, RSA PKCS#1 v1.5 SHA-256, content digests per 1 MiB.
def sign_v2(apk,key,cert):
 e=apk.rfind(b'PK\x05\x06');assert e>=0;cd=S.unpack_from('<I',apk,e+16)[0];sections=[apk[:cd],apk[cd:e],apk[e:]]
 parts=[]
 for sec in sections:
  for offset in range(0,len(sec),1048576):
   a=sec[offset:offset+1048576];parts.append(H.sha256(b'\xa5'+u32(len(a))+a).digest())
 digest=H.sha256(b'\x5a'+u32(len(parts))+b''.join(parts)).digest()
 alg=0x0103;certder=subprocess.check_output(['openssl','x509','-in',str(cert),'-outform','DER'])
 pubpem=subprocess.check_output(['openssl','x509','-in',str(cert),'-pubkey','-noout'])
 pubder=subprocess.check_output(['openssl','pkey','-pubin','-outform','DER'],input=pubpem)
 sd=lp(lp(u32(alg)+lp(digest)))+lp(lp(certder))+lp(b'')
 sig=subprocess.check_output(['openssl','dgst','-sha256','-sign',str(key)],input=sd)
 signer=lp(sd)+lp(lp(u32(alg)+lp(sig)))+lp(pubder)
 value=lp(lp(signer))
 pair=u64(4+len(value))+u32(0x7109871a)+value
 size=len(pair)+24
 block=u64(size)+pair+u64(size)+b'APK Sig Block 42'
 eocd=bytearray(apk[e:]);S.pack_into('<I',eocd,16,cd+len(block))
 return apk[:cd]+block+apk[cd:e]+eocd
def main():
 out=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else P/'dist/BNBC_Navigator.apk').resolve()
 out.parent.mkdir(parents=True,exist_ok=True)
 if not (P/'assets/data/code.js').is_file() or not (P/'assets/data/overlays.js').is_file() or len(list((P/'assets/pages').glob('*.webp')))!=2464 or not all((P/'assets/images'/n).is_file() for n in ('ahmed.webp','soumya.webp')):
  raise SystemExit('Offline content incomplete. Extract the BNBC offline assets package into this repository before building.')
 with tempfile.TemporaryDirectory() as tmp:
  tmp=pathlib.Path(tmp);key,cert=get_signing_material()
  a=tmp/'unsigned.apk'
  with zipfile.ZipFile(a,'w',zipfile.ZIP_DEFLATED) as z:
   z.writestr('AndroidManifest.xml',manifest());z.writestr('classes.dex',make_dex());
   for f in sorted((P/'assets').rglob('*')):
    if f.is_file() and not any(x.startswith('.') for x in f.relative_to(P/'assets').parts) and not (f.parent.name=='pages' and f.suffix!='.webp'): z.write(f,'assets/'+f.relative_to(P/'assets').as_posix())
   info=zipfile.ZipInfo('resources.arsc');info.compress_type=zipfile.ZIP_STORED;pad=(-(z.fp.tell()+30+len(info.filename)+4))%4;info.extra=S.pack('<HH',0xa11e,pad)+bytes(pad);z.writestr(info,resource_table());z.write(P/'assets/logo.png','res/drawable/bnbc_icon.png')
  out.write_bytes(sign_v2(a.read_bytes(),key,cert))
 print(out)
if __name__=='__main__':main()
