import sys, os, glob, json, time
sys.path.insert(0,"/home/claude/jet/ship"); os.chdir("/home/claude/jet/ship")
import plan, motion7 as motion
miss={}; 
for s in list(plan.ORDER)+[plan.X34, plan.X28]:
    n=len(s.keys); d=sum(os.path.exists(f"plates/{s.id}/{k:02d}.json") for k in range(n))
    if d<n and s.set not in ("storm","grey","clear","wrap"): miss[s.id]=(s.set,n-d)
by={}
for k,(a,b) in miss.items(): by[a]=by.get(a,0)+b
L=[f"{s}_{k}" for s,c in motion.M.items() for k in c]; ld=[q for q in L if os.path.exists(f"layers/{q}/done")]
nl=sum(motion.KEY[q.split("_")[0]][0] for q in L); dl=sum(len([x for x in glob.glob(f"layers/{q}/*.json") if ".patch" not in x]) for q in L)
fr=len(glob.glob("frames/*.png"))
rd=[s.id for s in plan.ORDER if s.id not in miss and s.id != "26" and not (s.id=="34" and "34h" in miss or s.id=="28b" and "28s" in miss) and all(f"{s.id}_{k}" in ld for k in motion.M.get(s.id,()))]
print(time.strftime("%H:%M:%S"),"plates missing",sum(by.values()),by,"| layer pictures",dl,"/",nl,"| frames",fr,"| ready",len(rd),rd)
