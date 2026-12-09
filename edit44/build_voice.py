#!/usr/bin/env python3
"""Voice-over version of Bijli Ka Gyaan #3 (MCB trip): re-times edit44/build.py to the user's ElevenLabs voice
(52.3 s, sped up x1.12). Line starts measured from the voice pauses: the hook MCB trips on 'trip', each appliance
switches on as it is named ('Bulb, TV, fan... geyser aur heater'), the overload trip lands on 'aur MCB trip!', the
wires touch on 'takrate hain' and the MCB trips on 'MCB turant trip!', the fix card on 'Load baanto', the bypass
warning on 'Aur haan', the question on 'Aapka MCB kitni baar...'; the subscribe page runs under the closing line
and SUBSCRIBE is pressed on 'subscribe'. Music + SFX ducked under the voice.
Usage: python3 edit44/build_voice.py [preview FRAMES OUT]"""
import importlib.util
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("b44", os.path.join(HERE, "build.py"))
m = importlib.util.module_from_spec(sp)
sp.loader.exec_module(m)

VOICE = os.path.join(HERE, "assets", "voice.mp3")
TEMPO = 1.12


def fr(sec):
    return int(round(sec / TEMPO * m.FPS))


m.HOOK_TRIP = fr(1.4)
m.S_GUARD = fr(4.32)
m.S_OVER = fr(10.72)
m.APP_ON = [fr(x) - m.S_OVER for x in (12.75, 13.6, 14.35, 16.45, 17.15)]
m.OVER_TRIP = fr(23.4)
m.S_SHORT = fr(24.46)
m.SHORT_AT = fr(28.4)
m.SHORT_CLOSE = m.SHORT_AT - m.S_SHORT
m.SHORT_TRIP = fr(32.4) - m.SHORT_AT
m.S_FIX = fr(33.75)
m.FIX2 = fr(38.76) - m.S_FIX
m.S_CTA = fr(41.82)
m.CTA_Q = fr(45.0) - m.S_CTA
m.CLIP = fr(48.05)
m.OUTRO = fr(52.35) - m.CLIP + 14
m.TOTAL = m.CLIP + m.OUTRO
m.b31.BTN_POP = (6, 14, 22)
m.b31.BTN_PRESS = (fr(49.3) - m.CLIP, fr(50.2) - m.CLIP, fr(51.2) - m.CLIP)   # like / share / SUBSCRIBE on the words
m.OUT = os.path.join(HERE, "output", "mcb-trip-kyun-hota-hai-VOICE-SHORT.mp4")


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
    print(dict(HOOK=m.HOOK_TRIP, S_GUARD=m.S_GUARD, S_OVER=m.S_OVER, APP_ON=m.APP_ON, OVER_TRIP=m.OVER_TRIP,
               S_SHORT=m.S_SHORT, SHORT_AT=m.SHORT_AT, SHORT_TRIP=m.SHORT_TRIP, S_FIX=m.S_FIX, FIX2=m.FIX2,
               S_CTA=m.S_CTA, CTA_Q=m.CTA_Q, CLIP=m.CLIP, OUTRO=m.OUTRO, BTN=m.b31.BTN_PRESS), "TOTAL", m.TOTAL / m.FPS, "s")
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
