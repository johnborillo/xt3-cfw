import sys, os, hashlib, numpy as np
repo = r"C:\Users\ASUS\OneDrive\Desktop\fuji固件\_work\xt3-cfw\repo\xt3-cfw-main"
sys.path.insert(0, os.path.join(repo,"palette")); os.chdir(repo)
import engine as G
LUTDIR = r"C:\Users\ASUS\OneDrive\Desktop\fuji固件\_work\xt3-cfw\inputs\luts"
TBLDIR = os.path.join(LUTDIR, "tables"); os.makedirs(TBLDIR, exist_ok=True)

def cube_to_table(path):
    raw = open(path, "r", encoding="utf-8", errors="replace").read()
    size = None
    # find numeric start: after last header line
    lines = raw.splitlines()
    start = 0
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith("LUT_3D_SIZE"): size = int(s.split()[1]); start = i+1; continue
        if s.startswith(("TITLE","#","DOMAIN_MIN","DOMAIN_MAX")): continue
        if s and (s[0].isdigit() or s[0] in "-+."): start = i; break
    data = "\n".join(lines[start:])
    arr = np.fromstring(data.replace("\n"," "), sep=" ")
    assert size and arr.size == size**3*3, (path, size, arr.size)
    arr = arr.reshape(-1,3)
    n=16; g=np.linspace(0.0,1.0,n)
    grid=np.stack(np.meshgrid(g,g,g,indexing="ij"),-1).reshape(-1,3)
    x=grid*(size-1); i0=np.clip(np.floor(x).astype(int),0,size-2); f=x-i0
    out=np.zeros((len(grid),3))
    for dr in (0,1):
        for dg in (0,1):
            for db in (0,1):
                w=(f[:,0] if dr else 1-f[:,0])*(f[:,1] if dg else 1-f[:,1])*(f[:,2] if db else 1-f[:,2])
                idx=(i0[:,2]+db)*(size*size)+(i0[:,1]+dg)*size+(i0[:,0]+dr)
                out += w[:,None]*arr[idx]
    return np.clip(np.rint(out*255),0,255).astype(np.uint8).reshape(n,n,n,3).tobytes()

LOOKS = [
 ("KODAK 5207", "vision3-250d-2383-v1", "K5", ["Kodak Vision3 250D","2383 print emulation","Third-party look"]),
 ("PORTRA 400", "portra-400-endura-v1",        "P4", ["Kodak Portra 400","Warm skin tones","Third-party look"]),
 ("PORTRA 800", "portra-800-push2-v1",         "P8", ["Kodak Portra 800","Pushed look","Third-party look"]),
 ("PRO 400H",   "pro-400h-crystal-v1",         "H4", ["Fujifilm Pro 400H","Soft pastel look","Third-party look"]),
 ("EKTAR 100",  "ektar-100-edge-v1",           "E1", ["Kodak Ektar 100","Vivid fine grain","Third-party look"]),
 ("VELVIA 100", "velvia-100-v1",               "V1", ["Fujifilm Velvia 100","High saturation","Third-party look"]),
 ("EKTACHROME", "ektachrome-e100-v1",          "E2", ["Kodak Ektachrome","Slide film look","Third-party look"]),
 ("VISION3 500T","vision3-500t-supra-v1",      "T5", ["Kodak Vision3 500T","Tungsten cinema","Third-party look"]),
 ("KODACHROME", "kodachrome-64-v1",            "KC", ["Kodachrome 64","Classic slide look","Third-party look"]),
 ("GOLD 200",   "gold-200-premier-v1",         "G2", ["Kodak Gold 200","Warm consumer look","Third-party look"]),
 ("SUPERIA 400",   "xtra-400-crystal-v1",         "X4", ["Kodak UltraMax 400","Everyday colour","Third-party look"]),
 ("AEROCOLOR",  "aerocolor-iv-v1",             "A4", ["Aerocolor IV","Aviation film look","Third-party look"]),
 ("ETERNA 500T","eterna-500t-3523xd-v1",       "E5", ["Fujifilm Eterna 500T","Cinema tungsten","Third-party look"]),
 ("AMBER",      "Amber",                       "AM", ["Amber creative look","Warm grade","Third-party look"]),
 ("FADE",       "Fade",                        "FD", ["Fade creative look","Matte grade","Third-party look"]),
 ("NEUTRAL",    None,                          "NE", ["Neutral reference","No colour change","Third-party look"]),
]
rows=[]
for name, lut, icon, lines in LOOKS:
    if lut is None:
        tbl = G.identity_table()
    else:
        cache = os.path.join(TBLDIR, lut + ".table")
        if os.path.exists(cache): tbl = open(cache,"rb").read()
        else:
            tbl = cube_to_table(os.path.join(LUTDIR, lut + ".cube")); open(cache,"wb").write(tbl)
        print(f"{name:12s} table {len(tbl)}B sha {hashlib.sha256(tbl).hexdigest()[:12]}")
    rows.append(dict(name=name, lines=lines, lut=tbl, icon=icon, base="PRO Neg. Std", plain=False))
eng = G.Engine()
image = G.apply(eng, rows)
changed = G.check_diff(eng, image)
G.require(eng.code_hash(image) == eng.code_hash(), "code changed")
G.check_store_sum(eng, image)
std_ff = G.make_ffinit(eng, image); G.check_pair(eng, image, std_ff)
fast_ff, small = G.make_fast(eng, image); G.check_fast(eng, image, fast_ff, small)
back = G.read_rows(eng, lambda a,s: image[a:a+s])
print("rows:", [r["name"] for r in back])
print("changed bytes:", changed)
out=r"C:\Users\ASUS\OneDrive\Desktop\fuji固件\_work\xt3-cfw\build_16looks"
for sub in ("fast","standard"): os.makedirs(os.path.join(out,sub), exist_ok=True)
open(os.path.join(out,"standard","ffboot.bin"),"wb").write(image)
open(os.path.join(out,"standard","ffinit.bin"),"wb").write(std_ff)
open(os.path.join(out,"fast","ffboot.bin"),"wb").write(small)
open(os.path.join(out,"fast","ffinit.bin"),"wb").write(fast_ff)
for p in ("fast/ffboot.bin","fast/ffinit.bin","standard/ffboot.bin","standard/ffinit.bin"):
    fp=os.path.join(out,p); print(p, os.path.getsize(fp), hashlib.sha256(open(fp,'rb').read()).hexdigest())
