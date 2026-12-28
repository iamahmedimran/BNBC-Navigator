#!/usr/bin/env python3
"""Check APK v2 signature, content digest, DEX, manifest metadata, and bundled asset bytes."""
import argparse, hashlib, json, pathlib, struct, subprocess, tempfile, zipfile, zlib
from verify_native_exit import verify_native_exit
ROOT = pathlib.Path(__file__).resolve().parents[1]
U32 = lambda b, p=0: struct.unpack_from("<I", b, p)[0]
U64 = lambda b, p=0: struct.unpack_from("<Q", b, p)[0]
P32 = lambda n: struct.pack("<I", n)
def lp(b, p=0):
    n=U32(b,p); start=p+4; end=start+n
    assert end <= len(b), "Truncated length-prefixed value"
    return b[start:end],end

def verify(path, require_v1):
    apk = path.read_bytes()
    e = apk.rfind(b"PK\x05\x06")
    assert e >= 0 and e+22+struct.unpack_from("<H",apk,e+20)[0] == len(apk), "Invalid EOCD"
    cd = U32(apk,e+16)
    assert apk[cd-16:cd] == b"APK Sig Block 42"
    size=U64(apk,cd-24); start=cd-size-8
    assert U64(apk,start)==size
    p=start+8; v2=None
    while p<cd-24:
        n=U64(apk,p); k=U32(apk,p+8)
        assert n>=4 and p+8+n<=cd-24
        if k==0x7109871a: v2=apk[p+12:p+8+n]
        p+=8+n
    assert v2 is not None and p==cd-24
    signers,end=lp(v2); assert end==len(v2)
    signer,end=lp(signers); assert end==len(signers)
    sd, pos=lp(signer)
    signatures, pos=lp(signer,pos)
    pub, pos=lp(signer,pos); assert pos==len(signer)
    sigrec,end=lp(signatures); assert end==len(signatures)
    assert U32(sigrec)==0x0103
    sig,end=lp(sigrec,4); assert end==len(sigrec)
    digests,pos=lp(sd); certs,pos=lp(sd,pos); attrs,pos=lp(sd,pos)
    assert pos==len(sd)
    dr,end=lp(digests); assert end==len(digests) and U32(dr)==0x0103
    expected,end=lp(dr,4); assert end==len(dr)
    cert,end=lp(certs); assert end==len(certs)
    eocd=bytearray(apk[e:]); struct.pack_into("<I",eocd,16,start)
    chunks=[]
    for section in (apk[:start],apk[cd:e],eocd):
        for off in range(0,len(section),1<<20):
            c=section[off:off+(1<<20)]
            chunks.append(hashlib.sha256(b"\xa5"+P32(len(c))+c).digest())
    assert expected==hashlib.sha256(b"\x5a"+P32(len(chunks))+b"".join(chunks)).digest()
    with tempfile.TemporaryDirectory() as t:
        t=pathlib.Path(t)
        (t/"cert.der").write_bytes(cert)
        cert_pub=subprocess.check_output(["openssl","x509","-inform","DER","-in",str(t/"cert.der"),"-pubkey","-noout"])
        key_der=subprocess.check_output(["openssl","pkey","-pubin","-outform","DER"],input=cert_pub)
        assert pub==key_der
        (t/"pub.pem").write_bytes(cert_pub);(t/"sig").write_bytes(sig);(t/"sd").write_bytes(sd)
        subprocess.run(["openssl","dgst","-sha256","-verify",str(t/"pub.pem"),"-signature",str(t/"sig"),str(t/"sd")],check=True)
    if require_v1:
        original=subprocess.check_output(["openssl","x509","-in",str(ROOT/"certificates/v1-public-cert.pem"),"-outform","DER"])
        assert original==cert, "The APK is not signed by the original v1 certificate"
    ver=json.loads((ROOT/"version.json").read_text())
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        dex=z.read("classes.dex")
        assert dex[:8]==b"dex\n035\0" and U32(dex,32)==len(dex)
        assert U32(dex,8)==zlib.adler32(dex[12:])&0xffffffff and dex[12:32]==hashlib.sha1(dex[32:]).digest()
        verify_native_exit(dex)
        b=z.read("AndroidManifest.xml")
        assert U32(b,4)==len(b)
        # Decode this project's UTF-8 binary XML string pool and start-element attributes.
        p=8; strs=[]; nodes={}
        while p<len(b):
            kind,hs,sz=struct.unpack_from("<HHI",b,p)
            assert sz>=hs>=8
            if kind==1:
                count=U32(b,p+8); flags=U32(b,p+16); base=p+U32(b,p+20)
                assert flags & 0x100
                for i in range(count):
                    off=base+U32(b,p+hs+4*i)
                    size=b[off+1]; strs.append(b[off+2:off+2+size].decode("utf-8"))
            if kind==0x102:
                tag=strs[U32(b,p+20)]
                start_attr,step,count=struct.unpack_from("<HHH",b,p+24)
                for i in range(count):
                    a=p+16+start_attr+step*i
                    name=strs[U32(b,a+4)]
                    typ=b[a+15]; value=U32(b,a+16)
                    nodes[(tag,name)]=strs[value] if typ==3 else value
            p+=sz
        assert nodes[("manifest","package")]=="bd.bnbc.navigator"
        assert nodes[("manifest","versionCode")]==ver["versionCode"]
        assert nodes[("manifest","versionName")]==ver["versionName"]
        assert nodes[("uses-sdk","minSdkVersion")]==ver["minSdk"]
        assert nodes[("uses-sdk","targetSdkVersion")]==ver["targetSdk"]
        assert not any(tag.startswith("uses-permission") for tag,name in nodes)
        assert nodes[("application","enableOnBackInvokedCallback")]==0
        assert nodes[("activity","configChanges")] & 0x480 == 0x480
        assert nodes[("application","icon")]==0x7f010000
        assert z.read("res/drawable/bnbc_icon.png")==z.read("assets/logo.png")
        assert b'APP TESTING AND CORRECTIONS' in z.read('assets/app.js')
        assert b'APP TESTING & CORRECTION' not in z.read('assets/app.js')
        assert sum(n.startswith("assets/pages/") and n.endswith(".webp") for n in z.namelist())==2464
        for file in (ROOT/"assets").rglob("*"):
            if not file.is_file() or (file.parent.name=="pages" and file.suffix!=".webp") or any(x.startswith(".") for x in file.relative_to(ROOT/"assets").parts):
                continue
            assert z.read("assets/"+file.relative_to(ROOT/"assets").as_posix())==file.read_bytes(), file
    print(f"PASS: signed APK, ZIP/DEX integrity, target API {ver['targetSdk']}, {ver['versionName']}, 2464 source pages")
    print("Signing certificate SHA-256:",hashlib.sha256(cert).hexdigest())
    print("APK SHA-256:",hashlib.sha256(apk).hexdigest())

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("apk",type=pathlib.Path)
    p.add_argument("--require-v1-key",action="store_true")
    a=p.parse_args()
    verify(a.apk,a.require_v1_key)
