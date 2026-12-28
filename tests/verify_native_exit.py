"""Bytecode-level checks for the native exit confirmation in the SDK-free builder."""
import struct
def u16(b,p):return struct.unpack_from('<H',b,p)[0]
def u32(b,p):return struct.unpack_from('<I',b,p)[0]
def leb(b,p):
    value=0;shift=0
    while True:
        a=b[p];p+=1;value|=(a&127)<<shift
        if a<128:return value,p
        shift+=7
        assert shift<35
def verify_native_exit(dex):
    ns,so,nt,to,np,po,nf,fo,nm,mo,nc,co=struct.unpack_from('<12I',dex,56)
    strings=[]
    for i in range(ns):
        at=u32(dex,so+4*i);n,at=leb(dex,at)
        strings.append(dex[at:dex.index(0,at)].decode('utf-8'))
        assert len(strings[-1])==n
    types=[strings[u32(dex,to+4*i)] for i in range(nt)]
    def type_list(at):
        if not at:return ()
        return tuple(types[u16(dex,at+4+2*i)] for i in range(u32(dex,at)))
    proto=[]
    for i in range(np):
        short,rt,ps=struct.unpack_from('<3I',dex,po+12*i)
        proto.append((types[rt],type_list(ps)))
    methods=[]
    for i in range(nm):
        cl,pr,na=struct.unpack_from('<HHI',dex,mo+8*i)
        methods.append((types[cl],strings[na],*proto[pr]))
    assert nc==2
    defs={types[u32(dex,co+32*i)]:struct.unpack_from('<8I',dex,co+32*i) for i in range(nc)}
    classidx,flags,parent,interfaces,source,ann,at,static=defs['Lbd/bnbc/navigator/MainActivity;']
    assert types[classidx]=='Lbd/bnbc/navigator/MainActivity;'
    assert types[parent]=='Landroid/app/Activity;'
    assert type_list(interfaces)==('Landroid/content/DialogInterface$OnClickListener;',)
    sizes=[]
    for _ in range(4):v,at=leb(dex,at);sizes.append(v)
    assert sizes==[0,0,1,3]
    codes={}
    for count in sizes[2:]:
        method_index=0
        for _ in range(count):
            delta,at=leb(dex,at);access,at=leb(dex,at);code,at=leb(dex,at)
            method_index+=delta
            regs,ins,outs,tries,debug,length=struct.unpack_from('<HHHHII',dex,code)
            units=list(struct.unpack_from('<%dH'%length,dex,code+16))
            codes[methods[method_index][1]]=(access,regs,ins,outs,units)
    assert set(codes)=={'<init>','onCreate','onBackPressed','onClick'}
    access,regs,ins,outs,j=codes['onBackPressed']
    assert (access,regs,ins,outs)==(1,4,1,3)
    def decode(units):
        pos=0;out=[]
        while pos<len(units):
            w=units[pos];op=w&255
            if op in (0x22,0x1a):
                out.append((op,w>>8,types[units[pos+1]] if op==0x22 else strings[units[pos+1]]));pos+=2
            elif op in (0x6e,0x70):
                count=w>>12;rq=units[pos+2]
                regs=[(rq>>(4*i))&15 for i in range(min(count,4))]
                if count==5:regs.append((w>>8)&15)
                out.append((op,methods[units[pos+1]],regs));pos+=3
            elif op==0x12:
                literal=(w>>12)&15
                if literal>=8:literal-=16
                out.append((op,(w>>8)&15,literal));pos+=1
            elif op==0x0e:out.append((op,));pos+=1
            elif op==0x33:out.append((op,(w>>8)&15,w>>12,units[pos+1]));pos+=2
            else:raise AssertionError(('Unexpected instruction',hex(op)))
        return out
    ir=decode(j)
    assert ir[0]==(0x22,0,'Landroid/app/AlertDialog$Builder;')
    calls=[(q[1][1],q[2]) for q in ir if q[0] in (0x6e,0x70)]
    assert calls==[('<init>',[0,3]),('setTitle',[0,1]),('setMessage',[0,1]),('setPositiveButton',[0,1,3]),('setNegativeButton',[0,1,2]),('show',[0])]
    assert [q[2] for q in ir if q[0]==0x1a]==['Exit app?','Are you sure you want to exit BNBC Navigator?','Exit app','Cancel']
    assert (0x12,2,0) in ir # negative button null listener => dismiss only
    access,regs,ins,outs,k=codes['onClick']
    assert (access,regs,ins,outs)==(1,4,3,1)
    callback=decode(k)
    assert callback==[(0x12,0,-1),(0x33,3,0,5),(0x6e,('Landroid/app/Activity;','finish','V',()),[1]),(0x0e,)]
    # Validate branch destination at return. Only BUTTON_POSITIVE (-1) reaches finish.
    assert k[1]&255==0x33 and 1+k[2]==len(k)-1 and k[-1]==0x000e
    print('PASS: native Android Back dialog bytecode, positive finish and cancel-dismiss callback')

    # Verify the second framework subclass, command dispatch, resolved branches and native calls.
    cl,flags,supertype,interfaces,src,ann,at,static=defs['Lbd/bnbc/navigator/ReaderChrome;']
    assert types[supertype]=='Landroid/webkit/WebChromeClient;'
    sizes=[]
    for _ in range(4):v,at=leb(dex,at);sizes.append(v)
    assert sizes==[0,0,1,1]
    chrome={}
    for count in sizes[2:]:
        idx=0
        for _ in range(count):
            delta,at=leb(dex,at);access,at=leb(dex,at);code,at=leb(dex,at);idx+=delta
            regs,ins,outs,tries,debug,length=struct.unpack_from('<HHHHII',dex,code)
            chrome[methods[idx][1]]=(methods[idx],regs,ins,outs,list(struct.unpack_from('<%dH'%length,dex,code+16)))
    method,regs,ins,outs,q=chrome['onJsPrompt']
    assert method[2:] == ('Z',('Landroid/webkit/WebView;','Ljava/lang/String;','Ljava/lang/String;','Ljava/lang/String;','Landroid/webkit/JsPromptResult;'))
    assert (regs,ins,outs)==(12,6,2)
    pos=0;heads=set();branches=[];calls=[];literal_strings=[];values=[]
    while pos<len(q):
        heads.add(pos);w=q[pos];op=w&255
        if op in (0x6e,0x70,0x71,0x72):
            calls.append(methods[q[pos+1]][1]);pos+=3
        elif op==0x1a:literal_strings.append(strings[q[pos+1]]);pos+=2
        elif op in (0x29,0x34,0x38,0x39):
            offset=struct.unpack('<h',struct.pack('<H',q[pos+1]))[0];branches.append(pos+offset);pos+=2
        elif op==0x13:values.append(q[pos+1]);pos+=2
        elif op in (0x1f,0x60):pos+=2
        elif op in (0x0a,0x0c,0x0f,0x12):pos+=1
        else:raise AssertionError(('Unexpected native bridge opcode',hex(op),pos))
    assert all(t in heads for t in branches)
    assert literal_strings[:7]==['file:///android_asset/index.html','BNBC_NATIVE_UI','immersive:on','immersive:off','rotate:landscape','rotate:portrait','rotate:auto']
    assert calls.count('setRequestedOrientation')==3
    assert all(m in calls for m in ['getInsetsController','systemBars','hide','show','setSystemBarsBehavior','getDecorView','setSystemUiVisibility','confirm'])
    assert all(v in values for v in [6,7,65535,30,0x1706])
    assert q[-2:]==[0x0212,0x020f]
    print('PASS: native UI-thread bridge, command allowlist, orientation, API 30+ immersive and legacy immersive branches')
