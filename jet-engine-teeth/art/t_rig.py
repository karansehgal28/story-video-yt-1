import sys, time
from rig import *
from rig import _knife, _file, _binoc, _cloth
def grid(items, s=95, cols=6, out="/tmp/rig.jpg", w=5.4, h=7.4, ox=2.6, oy=2.1):
    from PIL import Image
    ims = []
    for n, p in items:
        t = time.time()
        a = Art(w, h, ox, oy, s, "#7fb4c9")
        DRAW[n](a, p)
        ims.append(Image.fromarray(a.rgba()).convert("RGB"))
        print(n, round(time.time() - t, 2), end=" ")
    W, H = ims[0].size
    r = (len(ims) + cols - 1) // cols
    im = Image.new("RGB", (W * cols, H * r))
    for i, q in enumerate(ims):
        im.paste(q, ((i % cols) * W, (i // cols) * H))
    im.save(out, quality=88); print(im.size)
if __name__ == "__main__":
    k = snips(0.6)
    grid([(n, pose(n)) for n in ("beard", "bun", "laugher", "pilot")] + [
        ("hero", pose("hero", pr=snips(0.3))),
        ("boss", pose("boss", pr=mug(), sr="none")),
        ("hero", pose("hero", hr=(1.3, 0.2), pr=snips(1.0), hl=(0.7, 0.3), sl="open", mouth="smile", lid=0.1, lid2=0.1, front="lr")),
        ("hero", pose("hero", gog=1.0, mouth="flat", hl=(-0.9, 0.0), front="l", pr=snips(0))),
        ("hero", pose("hero", sweat=0.4, mouth="worry", eyes="wide", look=-1, pr=snips(0))),
        ("boss", pose("boss", flush=1.0, steam=1.0, mouth="yell", open=1.0, hr=(1.7, 0.1), pr=bar_prop("knife", _knife), t=0.3, vein=1, eyes="wide")),
        ("boss", pose("boss", mouth="grin", muffs=1.0, hat=1.0, lid=0.3, browA=0.2, hl=(-0.7, 1.7), hr=(0.7, 1.7), pr=bar_prop("bin", _binoc), front="lr")),
        ("boss", pose("boss", hat=0, hair=1.0, muffs=0.3, eyes="wide", mouth="wobble", browA=0.2, t=0.4, hl=(-1.4, -0.4), hr=(1.4, -0.4))),
        ("boss", pose("boss", walk=0.1, face=-1, pr=mug(), sr="none", mouth="flat")),
        ("pilot", pose("pilot", walk=0.65, face=1)),
        ("beard", pose("beard", hl=(-1.3, 0.6), hr=(1.2, 1.0), pl=cloth, pr=cloth)),
        ("laugher", pose("laugher", hl=(-1.4, 0.6), pl=cloth, hr=(1.5, 0.3), sr="fist")),
        ("bun", pose("bun", hl=(-1.2, 0.8), pl=cloth, hr=(1.1, 0.4), pr=cloth, plans=False)),
        ("hero", pose("hero", hl=(-1.4, 0.8), hr=(1.2, 1.4), pr=bar_prop("file", _file, 0), mouth="flat", lid=0.5, lid2=0.5)),
    ])
