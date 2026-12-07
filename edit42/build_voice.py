#!/usr/bin/env python3
"""Voice-over version of the bird-on-wire short: re-times every scene of edit42/build.py to the user's
ElevenLabs voice (Roger, 31.5 s, sped up x1.12 so the Short stays tight). Line starts were measured from the
voice's pauses (silencedetect) and mapped to the script lines. Music + SFX are ducked under the voice.
Usage: python3 edit42/build_voice.py [preview FRAMES OUT]"""
import importlib.util
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("b42", os.path.join(HERE, "build.py"))
m = importlib.util.module_from_spec(sp)
sp.loader.exec_module(m)

VOICE = os.path.join(HERE, "assets", "voice.mp3")
TEMPO = 1.12
# line starts in the ORIGINAL voice (s): hook, 'Kyunki current...', 'Chidiya ke dono pair...', 'Aur current hamesha...',
# 'Par agar...', 'ZAP!', 'Aur hum?', 'Ye pata tha?', end of speech
RAW = dict(S_PATH=3.45, S_ZERO=6.6, S_ROAD=11.5, S_ZAP=17.5, ZAP_AT=20.4, S_SAFE=22.65, S_CTA=28.3, CLIP=31.75)
for k, v in RAW.items():
    setattr(m, k, int(round(v / TEMPO * m.FPS)))
m.TOTAL = m.CLIP + m.OUTRO
m.OUT = os.path.join(HERE, "output", "bird-on-wire-why-no-shock-VOICE-SHORT.mp4")


def build_audio():
    m.build_audio()                                               # music + SFX on the new timings -> work/mix.wav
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
    print({k: getattr(m, k) for k in RAW}, "TOTAL", m.TOTAL, "=", m.TOTAL / m.FPS, "s")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        sys.argv = [sys.argv[0]] + sys.argv[1:]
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
