import sys; sys.path[:0]=["/home/claude/jet/voice"]
import take
x=take.decode("takeA.mp3",16000)
print(" ".join("%s@%.2f"%(h[0],h[1]) for h in take.hear(x)))
for a,b in ((14.5,18.3),(16.0,18.6),(15.5,18.0)): print(a,b," ".join(h[0] for h in take.hear(x[int(a*16000):int(b*16000)])))
