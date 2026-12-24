"""Places the takes on the timeline and gives them their sound: warm close narrator, pinched shouting boss."""
import json, subprocess, sys
import numpy as np, soundfile as sf
D = "/home/claude/jet/voice/"
J = json.load(open(D + "lines.json"))
SR = 48000
N = int(64.2 * SR)
vo = {"n": np.zeros(N, np.float32), "b": np.zeros(N, np.float32)}
NARR = "highpass=f=75,equalizer=f=180:t=q:w=1.0:g=1.6,equalizer=f=420:t=q:w=1.2:g=-1.8,equalizer=f=3300:t=q:w=0.9:g=2.6,equalizer=f=9500:t=q:w=0.8:g=2.4,acompressor=threshold=-22dB:ratio=3.2:attack=6:release=90:makeup=3,deesser=i=0.25"
def boss(semi, drive):
    k = 2 ** (semi / 12)
    return f"asetrate={int(24000 * k)},aresample=48000:resampler=soxr,atempo={1 / k:.5f},highpass=f=130,equalizer=f=900:t=q:w=1.0:g=2.0,equalizer=f=2600:t=q:w=0.9:g=5.0,volume={drive}dB,asoftclip=type=tanh:param=1.2,acompressor=threshold=-20dB:ratio=4:attack=3:release=70:makeup=2,lowpass=f=11500"
for L in J["lines"]:
    i = L["i"]
    f = D + f"{J['tag']}/{i:02d}.wav"
    who = "b" if L["who"].startswith("b") else "n"
    af = NARR if who == "n" else (boss(2.2, 9) if i == 5 else boss(1.4, 4))
    x = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", af + ",aresample=48000", "-f", "f32le", "-ac", "1", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(x, np.float32).copy()
    r = np.sqrt(np.mean(x[np.abs(x) > 0.01] ** 2))
    x *= (0.125 if who == "n" else 0.135) / r
    n = len(x); fd = int(0.004 * SR); x[:fd] *= np.linspace(0, 1, fd); x[-fd:] *= np.linspace(1, 0, fd)
    a = int(L["s"] * SR); e = min(N, a + n)
    vo[who][a:e] += x[:e - a]
    print(i, L["who"], round(L["s"], 2), round(n / SR, 2), round(L["e"] - L["s"], 2))
sf.write(D + "vo_n.wav", vo["n"], SR, subtype="PCM_16"); sf.write(D + "vo_b.wav", vo["b"], SR, subtype="PCM_16"); sf.write(D + "mix.wav", np.clip(vo["n"] + vo["b"], -1, 1), SR, subtype="PCM_16")
