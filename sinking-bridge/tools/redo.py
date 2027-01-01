"""Delete the finished frames of these pictures (cuts included) so that they are made again: redo.py shot ..."""
import sys, os
sys.path.insert(0,"/home/claude/jet/bridge"); import make8 as make4
ids=set(sys.argv[1:]); d="/home/claude/jet/bridge/frames"; n=0
for i in range(make4.N):
    if ids & set(make4.need(i)):
        p=f"{d}/{i:05d}.png"
        if os.path.exists(p): os.remove(p); n+=1
print("removed",n)
