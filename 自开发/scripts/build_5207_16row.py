import sys, os, hashlib
repo = r"C:\Users\ASUS\OneDrive\Desktop\fuji固件\_work\xt3-cfw\repo\xt3-cfw-main"
sys.path.insert(0, os.path.join(repo,"palette")); os.chdir(repo)
import engine as G

tbl = open(r"C:\Users\ASUS\OneDrive\Desktop\fuji固件\_work\xt3-cfw\inputs\vision3_250d_table.bin","rb").read()
identity = G.identity_table()
eng = G.Engine()
rows = []
rows.append(dict(name="KODAK 5207", lines=["Vision3 250D negative","2383 print emulation","Kodak film look"], lut=tbl, icon="K5", base="PRO Neg. Std", plain=False))
small_chars = "23456789ABCDEFG"
for i, ch in enumerate(small_chars):   # rows 2..16
    rows.append(dict(name=f"NEUTRAL {i+2:02d}", lines=["Neutral reference","No colour change","Test row"], lut=identity, icon="N"+ch, base="PRO Neg. Std", plain=False))
assert len(rows) == 16, len(rows)
image = G.apply(eng, rows)
changed = G.check_diff(eng, image)
G.require(eng.code_hash(image) == eng.code_hash(), "code changed")
G.check_store_sum(eng, image)
std_ffinit = G.make_ffinit(eng, image); G.check_pair(eng, image, std_ffinit)
fast_ffinit, small = G.make_fast(eng, image); G.check_fast(eng, image, fast_ffinit, small)
back = G.read_rows(eng, lambda a,s: image[a:a+s])
print("rows:", [r["name"] for r in back])
print("changed bytes:", changed)
out = r"C:\Users\ASUS\OneDrive\Desktop\fuji固件\_work\xt3-cfw\build_5207_16row"
os.makedirs(os.path.join(out,"fast"), exist_ok=True); os.makedirs(os.path.join(out,"standard"), exist_ok=True)
open(os.path.join(out,"standard","ffboot.bin"),"wb").write(image)
open(os.path.join(out,"standard","ffinit.bin"),"wb").write(std_ffinit)
open(os.path.join(out,"fast","ffboot.bin"),"wb").write(small)
open(os.path.join(out,"fast","ffinit.bin"),"wb").write(fast_ffinit)
for p in ("fast/ffboot.bin","fast/ffinit.bin","standard/ffboot.bin","standard/ffinit.bin"):
    fp=os.path.join(out,p); print(p, os.path.getsize(fp), hashlib.sha256(open(fp,'rb').read()).hexdigest())
