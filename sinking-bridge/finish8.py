"""Puts the words on and makes the video. finish8.py <frames dir> <out.mp4> [first last+1] [crf]"""
import os
import subprocess as sp
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, "/home/claude/jet/bridge")
import cv2

import plan
from captions8 import Captions, FPS

END = plan.END

d, out = sys.argv[1], sys.argv[2]
a, b = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, int(round(END * FPS)))
crf = sys.argv[5] if len(sys.argv) > 5 else "15"
cv2.setNumThreads(1)
miss = [i for i in range(a, b) if not os.path.exists(f"{d}/{i:05d}.png")]
assert not miss, f"{len(miss)} frames missing, first {miss[:5]}"
cap = Captions()
A = "/home/claude/jet/bridge/audio/master.wav"
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
       "-ss", "%.4f" % (a / FPS), "-t", "%.4f" % ((b - a) / FPS), "-i", A, "-map", "0:v", "-map", "1:a",
       "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p",
       "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-profile:v", "high", "-level", "4.2", "-g", "60", "-bf", "2",
       "-x264-params", "aq-mode=3:aq-strength=0.9", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
       "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", out]
p = sp.Popen(cmd, stdin=sp.PIPE)


def get(i):
    im = cv2.cvtColor(cv2.imread(f"{d}/{i:05d}.png"), cv2.COLOR_BGR2RGB)
    return cap.put(im, i).tobytes()


with ThreadPoolExecutor(3) as ex:
    q = []
    n = a
    while n < b or q:
        while n < b and len(q) < 9:
            q.append(ex.submit(get, n)); n += 1
        p.stdin.write(q.pop(0).result())
p.stdin.close()
assert p.wait() == 0
print("made", out, b - a, "frames", "%.1f MB" % (os.path.getsize(out) / 1e6))
