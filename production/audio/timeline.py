# Picture timeline of "The War Over One Pig" (mirrors src/videos/pigwar/story.ts): frame counts, shot spans, beats.
import json
FPS = 30
import os
TOTAL = int(os.environ.get("PW_TOTAL", 1982))  # 2022 for the ElevenLabs narration cut
DUR = TOTAL / FPS            # 66.067 s (67.4 s with PW_TOTAL=2022)
fr = lambda f: f / FPS
FLASH = fr(115)
SHOTS = {1: (0, 115), 2: (115, 278), 3: (278, 328), 4: (328, 449), 5: (449, 532), 6: (532, 656), 7: (656, 706), 8: (706, 873),
         9: (873, 950), 10: (950, 1115), 11: (1115, 1171), 12: (1171, 1234), 13: (1234, 1414), 14: (1414, 1571), 15: (1571, 1771),
         16: (1771, 1894), 17: (1894, TOTAL)}
GOLDEN = {12, 13, 15, 17}
BEAT = dict(because=2.12, bang1=3.02, pig1=3.48, catches=11.88, eating=12.9, so=14.02, bang2=14.38, offers=15.15, hundred=16.51,
            threaten=18.24, landing=19.38, sixtyfour=20.6, warships=22.84, more=23.55, fourHundred=25.15, cannons=27.9,
            governor=29.12, thrown=30.54, refuses=32.45, nations=34.09, squabble=35.94, lastpig1=36.83, luckily=37.17, unluckily=39.03,
            channel1=43.65, two=44.69, island=45.68, hedge=49.33, twoHedges=50.21, pigBetween=51.14, stayed=53.83, twelve=54.63,
            visiting=57.17, kaiser=60.54, pick=61.03, gave=62.15, america=63.07, casualty=64.03, lastPig=float(os.environ.get("PW_LASTPIG", 65.55)))


def shot_t(i):
    a, b = SHOTS[i]
    return fr(a), fr(b)


def words(path):
    return json.load(open(path, encoding="utf-8"))
