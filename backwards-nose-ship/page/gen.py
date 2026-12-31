"""Makes the samples page: gen.py "<state line>"   (pictures in pics/, words from the plan)"""
import sys, os, glob, json; sys.path.insert(0, "/home/claude/jet/ship")
import plan
items = []
for p in sorted(glob.glob("pics/*.jpg")):
    n, i = os.path.basename(p)[:-4].split("_"); s = plan.S[i]; w = "" if isinstance(s.at, str) else " ".join(x[0] for L in plan.WT for x in L if s.t0 - 1e-6 <= x[1] < s.t1 - 1e-6)
    items.append(dict(f=p, n=int(n), w=w or {"31b": "(no words) The boss realises.", "32": "(no words) His ship hangs on the biggest wave.", "33": "(no words) The biggest belly flop.", "34": "(no words) Through the roof, back to picture 1."}[i], t="%d:%04.1f" % (int(s.t0 // 60), s.t0 % 60)))
H = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Backwards nose ship samples</title>
<meta name="claude:search" content="Gallery of sample pictures from a short cartoon video about a ship with its nose on backwards. Each picture shows its moment in the video and the words spoken there. Tap a picture to see it large.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Alfa+Slab+One&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
body{margin:0;color-scheme:light;background:#cfe3e6;color:#1c1c22;font:16px/1.5 Inter,system-ui,sans-serif;overflow-x:clip}*{box-sizing:border-box;min-width:0}
header{background:#0f3f4c;color:#fff;padding:34px 20px 30px}header>div,main{max-width:1240px;margin:auto}h1{font:400 clamp(30px,6vw,50px)/1.05 "Alfa Slab One",serif;margin:0 0 10px}header p{margin:0;max-width:62ch}
main{padding:24px 16px 60px;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,210px),1fr));gap:20px 16px}
@media(max-width:560px){main{grid-template-columns:repeat(2,minmax(0,1fr));gap:16px 10px}}
button{all:unset;display:block;cursor:zoom-in;border-radius:14px;overflow:hidden;background:#1c1c22;width:100%}button:focus-visible{outline:4px solid #1c1c22;outline-offset:3px}img{display:block;width:100%;aspect-ratio:9/16;object-fit:cover}
figure{margin:0}figcaption{padding:8px 2px 0;font-size:15px;line-height:1.35}b{font-weight:600}
dialog{border:0;padding:0;background:none;max-width:none;max-height:none}dialog img{height:min(94vh,1280px);width:auto;max-width:96vw;object-fit:contain;border-radius:14px;cursor:zoom-out}dialog::backdrop{background:rgba(20,16,12,.86)}
</style></head><body><header><div><h1>Why Some Ships Have Their Nose On Backwards</h1><p>@@</p></div></header><main id="g"></main><dialog id="d"><img id="i" alt=""></dialog>
<script>{const L=##;const g=document.getElementById('g'),d=document.getElementById('d'),im=document.getElementById('i');
for(const p of L){const f=document.createElement('figure'),b=document.createElement('button'),m=document.createElement('img'),c=document.createElement('figcaption'),t=document.createElement('b');m.src=p.f;m.alt='Picture '+p.n+': '+p.w;m.loading='lazy';b.append(m);b.onclick=()=>{im.src=m.src;im.alt=m.alt;d.showModal()};t.textContent=p.t+'  ';c.append(t,p.w);f.append(b,c);g.append(f)}
d.onclick=()=>d.close()}</script></body></html>"""
v = int(max(os.path.getmtime(q["f"]) for q in items)) % 100000
for q in items: q["v"] = v
open("index.html", "w").write(H.replace("@@", sys.argv[1]).replace("##", json.dumps(items))); print(len(items), [q["f"] for q in items])
