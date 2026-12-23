import os,sys,ssl,socket,threading,datetime,re,json

F={"DFIntDebugFRMQualityLevelOverride":"1","FIntDebugFRMQualityLevelOverride":"1",
   "DFFlagDebugForceDeferredSignalBehavior":"True","FFlagDebugForceDeferredSignalBehavior":"True",
   "FFlagFileMeshToChunks2":"False","DFFlagFileMeshToChunks2":"False",
   "FFlagMeshCompression":os.environ.get("BNUY_V7","False"),"DFFlagMeshCompression":os.environ.get("BNUY_V7","False")}
V=dict(zip(("version","clientVersionUpload","bootstrapperVersion"),os.environ.get("BNUY_MAC","0.749.0.7491426,version-b1d67a8b6a484cff,").split(",")))
M={}
if os.environ.get("BNUY_MBASE"):
    with open(os.environ["BNUY_MBASE"],encoding="utf-8") as f: M=json.loads(f.read().split("?>",1)[1])["applicationSettings"]
M.update(json.loads(os.environ.get("BNUY_MFLAGS","{}")))
import hashlib,subprocess
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import rsa

D=os.path.dirname(os.path.abspath(__file__))
CAK=os.path.join(D,"ca.key"); CAC=os.path.join(D,"ca.crt")
CD=os.path.join(D,"certs"); os.makedirs(CD,exist_ok=True)
L=os.path.join(D,"proxy.log")
P=int(os.environ.get("BNUY_PROXY_PORT","58443"))
UP=("127.0.0.1",443)

cak=serialization.load_pem_private_key(open(CAK,"rb").read(),None)
cac=x509.load_pem_x509_certificate(open(CAC,"rb").read())
lkp=os.path.join(CD,"leaf.key")
if os.path.exists(lkp):
    lk=serialization.load_pem_private_key(open(lkp,"rb").read(),None)
else:
    lk=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    open(lkp,"wb").write(lk.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.TraditionalOpenSSL,serialization.NoEncryption()))
    os.chmod(lkp,0o600)
k=threading.Lock()

def lg(s):
    try:
        with open(L,"a") as f: f.write(s+"\n")
    except Exception: pass

def m(n): lg(f"################# MALFUNCTION {n} #################")

def cf(h):
    p=os.path.join(CD,h+".pem")
    if os.path.exists(p): return p
    with k:
        if os.path.exists(p): return p
        t=datetime.datetime.now(datetime.timezone.utc)
        n=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,h)])
        b=(x509.CertificateBuilder().subject_name(n).issuer_name(cac.subject)
           .public_key(lk.public_key()).serial_number(x509.random_serial_number())
           .not_valid_before(t-datetime.timedelta(days=1))
           .not_valid_after(t+datetime.timedelta(days=825))
           .add_extension(x509.SubjectAlternativeName([x509.DNSName(h)]),critical=False)
           .sign(cak,hashes.SHA256()))
        x=p+".t"
        with open(x,"wb") as f:
            f.write(b.public_bytes(serialization.Encoding.PEM))
            f.write(cac.public_bytes(serialization.Encoding.PEM))
        os.replace(x,p)
    return p

RH={"clientsettingscdn.roblox.com","clientsettings.roblox.com"}
rc={}
def ri(h):
    if h in rc: return rc[h]
    q=b"\xab\xcd\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00"
    for s in h.split("."): q+=bytes([len(s)])+s.encode()
    q+=b"\x00\x00\x01\x00\x01"
    a=None
    for ns in ("1.1.1.1","8.8.8.8"):
        try:
            u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); u.settimeout(5)
            u.sendto(q,(ns,53)); d=u.recv(512); u.close()
            n=(d[6]<<8)|d[7]; i=12
            while d[i]!=0: i+=d[i]+1
            i+=5
            for _ in range(n):
                while d[i]&0xc0!=0xc0 and d[i]!=0: i+=d[i]+1
                i+=2 if d[i]&0xc0==0xc0 else 1
                t=(d[i]<<8)|d[i+1]; rl=(d[i+8]<<8)|d[i+9]; rd=i+10
                if t==1 and rl==4: a=".".join(str(b) for b in d[rd:rd+4]); break
                i=rd+rl
            if a: break
        except Exception: pass
    rc[h]=a
    return a

def rw(h):
    return re.sub(r'roblox\.com$','rbolock.tk',h)

def rh(s):
    d=b""
    while b"\r\n\r\n" not in d:
        c=s.recv(4096)
        if not c: break
        d+=c
    i=d.find(b"\r\n\r\n")
    if i<0: return d,b""
    return d[:i+4],d[i+4:]

def cl(h):
    r=re.search(rb'(?im)^content-length:\s*(\d+)',h)
    return int(r.group(1)) if r else 0

def hd(cs):
    try:
        h,_=rh(cs)
        if not h: return
        l=h.split(b"\r\n",1)[0].decode("latin1")
        w=l.split()
        if len(w)<2 or w[0]!="CONNECT":
            cs.sendall(b"HTTP/1.1 405 Method Not Allowed\r\n\r\n"); return
        hp=w[1]; ho=hp.split(":")[0]
        po=int(hp.split(":")[1]) if ":" in hp else 443
        cs.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
        if P==58444 and ho in RH:
            a=ri(ho)
            if a: lg("REAL "+ho+" -> "+a); pt(cs,a,po); return
            m(22)
        if not ho.endswith(("roblox.com","rbolock.tk")):
            pt(cs,ho,po); return
        x=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        x.load_cert_chain(cf(ho),lkp)
        tc=x.wrap_socket(cs,server_side=True)
        mi(tc,ho)
    except Exception:
        m(21)
    finally:
        try: cs.close()
        except Exception: pass

def mr(tc,u):
    p=u.split("?")[0]
    if p.startswith("/v2/client-version/MacPlayer"):
        b=json.dumps(V).encode(); ct=b"application/json"
    elif p.startswith("/v2/settings/application/MacDesktopClient"):
        b=json.dumps({"applicationSettings":M}).encode(); ct=b"application/json"
    elif p.startswith("/v2/settings-compressed/application/MacDesktopClient"):
        from compression import zstd
        b=zstd.compress(json.dumps({"applicationSettings":M}).encode()); ct=b"application/octet-stream"
    else: return False
    tc.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: "+ct+b"\r\nContent-Length: "+str(len(b)).encode()+b"\r\nConnection: close\r\n\r\n"+b)
    lg("MAC "+p)
    return True

def mi(tc,ho):
    h,b=rh(tc)
    if not h: return
    r=h.split(b"\r\n",1)[0].decode("latin1","replace").split(" ")
    u=r[1] if len(r)>1 else ""
    if mr(tc,u): return
    if "/v2/settings/application" in u:
        y=json.dumps({"applicationSettings":F}).encode()
        tc.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: "+str(len(y)).encode()+b"\r\nConnection: close\r\n\r\n"+y)
        lg("INJECT %s -> %d FRM flags" % (u, len(F)))
        return
    n=cl(h)
    while len(b)<n:
        c=tc.recv(4096)
        if not c: break
        b+=c
    th=rw(ho)
    t=h.decode("latin1")
    t=re.sub(r'(?im)^(Host:\s*).*$',lambda x:x.group(1)+th,t,count=1)
    t=re.sub(r'(?i)([a-z0-9.-]+)\.roblox\.com',lambda x:x.group(1)+".rbolock.tk",t)
    t=re.sub(r'(?im)^Connection:.*\r\n','',t)
    t=re.sub(r'(?im)^Proxy-Connection:.*\r\n','',t)
    t=t[:-2]+"Connection: close\r\n\r\n" if t.endswith("\r\n") else t
    q=t.encode("latin1")+b
    l=h.split(b"\r\n",1)[0].decode("latin1")
    lg("%s %s -> %s %d" % (l.split()[0] if l.split() else "?", ho, th, n))
    x=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    x.check_hostname=False; x.verify_mode=ssl.CERT_NONE
    s=socket.create_connection(UP,timeout=30)
    us=x.wrap_socket(s,server_hostname=th)
    try:
        us.sendall(q)
        if u.startswith("/v1/asset"):
            r=b""
            while True:
                c=us.recv(65536)
                if not c: break
                r+=c
            tc.sendall(v4(r,u)); return
        while True:
            c=us.recv(65536)
            if not c: break
            tc.sendall(c)
    finally:
        try: us.close()
        except Exception: pass

VC=os.path.join(D,"v4cache"); os.makedirs(VC,exist_ok=True)
def v4(r,u):
    i=r.find(b"\r\n\r\n")
    if i<0 or not r[i+4:i+17]==b"version 7.00\n": return r
    h,b=r[:i+4],r[i+4:]
    if re.search(rb'(?im)^(transfer|content)-encoding:',h): lg("V4 SKIP encoded "+u); return r
    p=os.path.join(VC,hashlib.sha256(b).hexdigest())
    if not os.path.exists(p):
        q=subprocess.run(["node",os.path.join(D,"v7tov4.mjs")],input=b,capture_output=True,timeout=60)
        if q.returncode or not q.stdout:
            m(23); return r
        open(p+".t","wb").write(q.stdout); os.replace(p+".t",p)
    o=open(p,"rb").read()
    h=re.sub(rb'(?im)^content-length:.*\r\n',b'',h)[:-2]+b"Content-Length: "+str(len(o)).encode()+b"\r\n\r\n"
    lg("V4 %s %d -> %d" % (u,len(b),len(o)))
    return h+o

def pt(cs,h,p):
    try:
        up=socket.create_connection((h,p),timeout=30)
    except Exception:
        return
    def pu(a,b):
        try:
            while True:
                c=a.recv(65536)
                if not c: break
                b.sendall(c)
        except Exception: pass
        finally:
            for s in (a,b):
                try: s.shutdown(socket.SHUT_RDWR)
                except Exception: pass
    t=threading.Thread(target=pu,args=(cs,up),daemon=True); t.start()
    pu(up,cs); t.join(timeout=1)
    try: up.close()
    except Exception: pass

def main():
    s=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
    s.bind(("127.0.0.1",P)); s.listen(128)
    lg("=== proxy up on 127.0.0.1:%d ===" % P)
    print("proxy up on 127.0.0.1:%d" % P,flush=True)
    while True:
        cs,_=s.accept()
        threading.Thread(target=hd,args=(cs,),daemon=True).start()

if __name__=="__main__":
    main()
