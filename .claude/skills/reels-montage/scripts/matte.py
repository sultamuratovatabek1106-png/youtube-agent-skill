import sys, os, glob
from rembg import new_session, remove
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
sess = new_session("u2net_human_seg")
fs = sorted(glob.glob(src+"/*.png"))
for i,f in enumerate(fs):
    out = os.path.join(dst, os.path.basename(f))
    if os.path.exists(out): continue
    m = remove(Image.open(f), session=sess, only_mask=True)
    m.save(out)
    if i%100==0: print(i, flush=True)
print("MATTE_DONE")
