#!/usr/bin/env python3
"""Voice-over version of Bijli Ka Gyaan #2 (3-pin plug): re-times edit43/build.py to the user's ElevenLabs voice
(34.8 s, sped up x1.12). Line starts measured from the voice pauses: labels pop on 'Laal wala Live', 'Neela Neutral',
'Aur mota wala? Earth!'; the earth pin touches on 'sabse pehle judta', the plug is pulled on 'sabse baad me nikalta';
MCB trips on 'aur MCB trip!'; the subscribe end page runs under 'Aise hi aur facts... subscribe karo!' and the
SUBSCRIBE button is pressed on 'subscribe'. Music + SFX ducked under the voice.
Usage: python3 edit43/build_voice.py [preview FRAMES OUT]"""
import importlib.util
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("b43", os.path.join(HERE, "build.py"))
m = importlib.util.module_from_spec(sp)
sp.loader.exec_module(m)

VOICE = os.path.join(HERE, "assets", "voice.mp3")
TEMPO = 1.12


def fr(sec):
    return int(round(sec / TEMPO * m.FPS))


m.S_PINS = fr(4.5)
m.LAB_N = fr(7.33) - m.S_PINS
m.LAB_E = fr(10.41) - m.S_PINS
m.S_IN = fr(12.1)
m.IN_DELAY, m.IN_FR, m.PULL_AT = 22, 60, fr(15.61) - m.S_IN
m.S_FAULT = fr(17.5)
m.TRIP_AT = fr(22.16)
m.S_NOEARTH = fr(23.1)
m.S_CTA = fr(27.1)
m.CLIP = fr(30.45)
m.OUTRO = fr(34.77) - m.CLIP + 14
m.TOTAL = m.CLIP + m.OUTRO
m.b31.BTN_POP = (6, 14, 22)
m.b31.BTN_PRESS = (fr(31.6) - m.CLIP, fr(32.8) - m.CLIP, fr(33.95) - m.CLIP)   # like / share / SUBSCRIBE on the words
m.OUT = os.path.join(HERE, "output", "plug-3-pin-why-earth-pin-VOICE-SHORT.mp4")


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
    print(dict(S_PINS=m.S_PINS, LAB_N=m.LAB_N, LAB_E=m.LAB_E, S_IN=m.S_IN, PULL_AT=m.PULL_AT, S_FAULT=m.S_FAULT,
               TRIP_AT=m.TRIP_AT, S_NOEARTH=m.S_NOEARTH, S_CTA=m.S_CTA, CLIP=m.CLIP, OUTRO=m.OUTRO,
               BTN=m.b31.BTN_PRESS), "TOTAL", m.TOTAL / m.FPS, "s")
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
