#!/usr/bin/env python3
"""Voice-over version of Bijli Ka Gyaan #5 (standby bijli ke chor): re-times edit46/build.py to the user's ElevenLabs
voice (43.8 s, sped up x1.12). Line starts measured from the voice pauses: 'Standby = chupke...' on 'Standby mode mein
bhi', the meter line on 'plug laga hai', the series tag on 'Toh ek mahine mein...'; each card slams in on 'Number
paanch / chaar / ...', the meter fills while the appliance is named and the stamp lands on the spoken amount ('Lagbhag
zero', 'Sirf ek unit', 'Chhe unit', 'Nau unit', 'Baais unit'); the SWITCH OFF pill on 'Toh jo cheez...', the comment
line on 'Comment karo!'; the subscribe page runs under the closing line and SUBSCRIBE is pressed on 'subscribe'.
Usage: python3 edit46/build_voice.py [preview FRAMES OUT]"""
import importlib.util
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("b46", os.path.join(HERE, "build.py"))
m = importlib.util.module_from_spec(sp)
sp.loader.exec_module(m)

VOICE = os.path.join(HERE, "assets", "voice.mp3")
TEMPO = 1.12


def fr(sec):
    return int(round(sec / TEMPO * m.FPS))


m.HOOK_EQ = fr(5.26)
m.HOOK_BILL = fr(6.9)
m.HOOK_TAG = fr(9.03)
starts = [13.38, 18.87, 22.78, 26.18, 29.46]
stamps = [15.75, 21.15, 24.98, 28.4, 31.44]
fills = [15.6, 21.0, 24.8, 28.2, 31.3]
m.ITEM_STARTS = [fr(x) for x in starts]
m.S_ITEMS = m.ITEM_STARTS[0]
m.STAMPS = [fr(x) - fr(s) for x, s in zip(stamps, starts)]
m.FILL_ENDS = [fr(x) - fr(s) for x, s in zip(fills, starts)]
m.S_CTA = fr(33.32)
m.CTA_PILL = fr(33.8) - m.S_CTA
m.CTA_C = fr(38.53) - m.S_CTA
m.CLIP = fr(39.40)
m.OUTRO = fr(43.81) - m.CLIP + 14
m.TOTAL = m.CLIP + m.OUTRO
m.b31.BTN_POP = (6, 14, 22)
m.b31.BTN_PRESS = (fr(40.8) - m.CLIP, fr(41.7) - m.CLIP, fr(42.9) - m.CLIP)   # like / share / SUBSCRIBE on the words
m.OUT = os.path.join(HERE, "output", "standby-bijli-chor-VOICE-SHORT.mp4")


def build_audio():
    m.build_audio()
    bed = os.path.join(m.WORK, "bed.wav")
    os.replace(os.path.join(m.WORK, "mix.wav"), bed)
    total = m.TOTAL / m.FPS
    fc = (f"[1:a]atempo={TEMPO},aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-16:TP=-2,asplit=2[v][vk];"
          "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.55[b];"
          "[b][vk]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350[bd];"
          "[bd][v]amix=inputs=2:normalize=0,"
          f"loudnorm=I=-14:TP=-1:LRA=9,aresample=48000,apad=whole_dur={total:.3f}[out]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", bed, "-i", VOICE, "-filter_complex", fc, "-map", "[out]",
                    "-t", f"{total:.3f}", os.path.join(m.WORK, "mix.wav")], check=True)


if __name__ == "__main__":
    print(dict(HOOK=(m.HOOK_BILL, m.HOOK_EQ, m.HOOK_TAG), STARTS=m.ITEM_STARTS, STAMPS=m.STAMPS, FILLS=m.FILL_ENDS,
               S_CTA=m.S_CTA, PILL=m.CTA_PILL, C=m.CTA_C, CLIP=m.CLIP, OUTRO=m.OUTRO, BTN=m.b31.BTN_PRESS),
          "TOTAL", m.TOTAL / m.FPS, "s")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        from PIL import Image
        fs = [int(v) for v in sys.argv[2].split(",")]
        ims = [Image.fromarray(m.frame(f)).resize((300, 533)) for f in fs]
        c = Image.new("RGB", (300 * len(ims), 533))
        for i, im in enumerate(ims):
            c.paste(im, (i * 300, 0))
        c.save(sys.argv[3])
    else:
        build_audio()
        m.build_video()
