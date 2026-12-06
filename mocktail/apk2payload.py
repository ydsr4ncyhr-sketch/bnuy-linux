import sys, os, json, zipfile, hashlib, shutil, subprocess, time

R = os.path.expanduser("~/.local/share/mocktail")
P = R + "/payloads"
T = P + "/3222-a67a91ef96c700c0730acd36a250c2f93cfafbc1/roblox_payload.json"

def m(n):
    print(f"################# MALFUNCTION {n} #################", file=sys.stderr)
    sys.exit(1)

def h(p):
    s = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            s.update(b)
    return s.hexdigest()

def tree(d):
    f = sorted(os.path.relpath(os.path.join(a, x), d) for a, _, n in os.walk(d) for x in n)
    return len(f), hashlib.sha256("".join(h(os.path.join(d, r)) + "  " + r + "\0" for r in f).encode()).hexdigest()

def ro(d):
    for a, s, n in os.walk(d, topdown=False):
        for x in n:
            os.chmod(os.path.join(a, x), 0o444)
        os.chmod(a, 0o555)

def rw(d):
    for a, s, n in os.walk(d):
        os.chmod(a, 0o755)
        for x in n:
            os.chmod(os.path.join(a, x), 0o644)

def build(a, vn, vc, o):
    if os.path.exists(o):
        m(12)
    os.makedirs(o + "/sober_apk")
    bp = sp = a
    if a.endswith(".apkm"):
        k = zipfile.ZipFile(a)
        if "split_config.x86_64.apk" not in k.namelist():
            m(11)
        for n in ("base.apk", "split_config.x86_64.apk"):
            with k.open(n) as s, open(o + "/sober_apk/" + n, "wb") as d:
                shutil.copyfileobj(s, d)
        bp, sp = o + "/sober_apk/base.apk", o + "/sober_apk/split_config.x86_64.apk"
    y = zipfile.ZipFile(sp)
    if "lib/x86_64/libroblox.so" not in y.namelist():
        m(11)
    with y.open("lib/x86_64/libroblox.so") as s, open(o + "/libroblox.so", "wb") as d:
        shutil.copyfileobj(s, d)
    z = zipfile.ZipFile(bp)
    for n in z.namelist():
        if n.startswith("assets/") and not n.endswith("/"):
            d = os.path.join(o, n)
            os.makedirs(os.path.dirname(d), exist_ok=True)
            with z.open(n) as s, open(d, "wb") as f:
                shutil.copyfileobj(s, f)
    if bp == a:
        shutil.copy(a, o + "/sober_apk/base.apk")
        shutil.copy(a, o + "/sober_apk/split_config.x86_64.apk")
    e = subprocess.run(["readelf", "-n", o + "/libroblox.so"], capture_output=True, text=True).stdout
    b = [l.split()[-1] for l in e.splitlines() if "Build ID" in l]
    if not b:
        m(13)
    j = json.load(open(T))
    c, t = tree(o + "/assets")
    j["assets"] = {"file_count": c, "sha256_tree": t}
    j["elf_build_id"] = b[0]
    j["imported_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    j["sha256"] = {"base_apk": h(o + "/sober_apk/base.apk"), "libroblox": h(o + "/libroblox.so"), "x86_64_split_apk": h(o + "/sober_apk/split_config.x86_64.apk")}
    j["version_code"] = vc
    j["version_name"] = vn
    json.dump(j, open(o + "/roblox_payload.json", "w"), indent=2)
    return j

def act(i, j):
    for f in ("current.json", "update.json"):
        if not os.path.exists(f"{R}/{f}.bnuy-bak"):
            shutil.copy2(f"{R}/{f}", f"{R}/{f}.bnuy-bak")
    c = json.load(open(R + "/current.json"))
    c.update(activated_at_epoch=int(time.time()), elf_build_id=j["elf_build_id"], payload_id=i,
             payload_path="payloads/" + i, payload_sha256=j["sha256"]["libroblox"],
             version_code=j["version_code"], version_name=j["version_name"])
    json.dump(c, open(R + "/current.json", "w"), indent=2)
    u = json.load(open(R + "/update.json"))
    u["active"] = {"payload_id": i, "version_code": j["version_code"], "version_name": j["version_name"]}
    json.dump(u, open(R + "/update.json", "w"), indent=2)

def revert():
    for f in ("current.json", "update.json"):
        if not os.path.exists(f"{R}/{f}.bnuy-bak"):
            m(14)
        shutil.copy2(f"{R}/{f}.bnuy-bak", f"{R}/{f}")
    print("restored 3222")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--revert"]:
        revert()
    elif len(a) == 4 and a[0] == "--check":
        j = build(a[1], a[2], int(a[3]), a[1] + ".check")
        print(json.dumps(j, indent=2))
        rw(a[1] + ".check")
        shutil.rmtree(a[1] + ".check")
    elif len(a) == 3:
        z = build(a[0], a[1], int(a[2]), P + "/.building")
        i = f"{z['version_code']}-{z['elf_build_id']}"
        if os.path.exists(P + "/" + i):
            rw(P + "/.building")
            shutil.rmtree(P + "/.building")
            m(12)
        os.rename(P + "/.building", P + "/" + i)
        ro(P + "/" + i)
        act(i, z)
        print("active:", i)
    else:
        m(15)
