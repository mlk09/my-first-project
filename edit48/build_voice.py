#!/usr/bin/env python3
"""Voice-over version of Bijli Ka Gyaan #7 (kitna current khatarnak): re-times edit48/build.py to the user's ElevenLabs
voice (46.3 s, sped up x1.12). Line starts measured from the voice pauses: the bulb sticker on 'ek sau watt ke bulb',
the 'kitna khatarnak' line on 'Toh sharir ke liye...', the series tag on 'Countdown shuru'; each card slams in on
'Number paanch / chaar / ...', the mA counter reaches its value as the amount is spoken and the stamp lands on the
effect ('jhunjhunahat', 'Haath chipak...', 'RCCB trip', 'Saans rukne...', 'Dil ruk sakta hai'); the RCCB pill on
'Isliye ghar mein...', the comment line on 'Comment karo!'; the subscribe page runs under the closing line and
SUBSCRIBE is pressed on 'subscribe'. Music + SFX ducked under the voice.
Usage: python3 edit48/build_voice.py [preview FRAMES OUT]"""
import importlib.util
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("b48", os.path.join(HERE, "build.py"))
m = importlib.util.module_from_spec(sp)
sp.loader.exec_module(m)

VOICE = os.path.join(HERE, "assets", "voice.mp3")
TEMPO = 1.12


def fr(sec):
    return int(round(sec / TEMPO * m.FPS))


m.HOOK_EQ = fr(4.30)
m.HOOK_BILL = fr(8.36)
m.HOOK_TAG = fr(11.19)
starts = [12.73, 17.12, 22.16, 27.12, 31.02]
stamps = [15.06, 19.36, 24.39, 29.29, 33.36]
fills = [14.4, 18.8, 23.9, 28.9, 32.9]
m.ITEM_STARTS = [fr(x) for x in starts]
m.S_ITEMS = m.ITEM_STARTS[0]
m.STAMPS = [fr(x) - fr(s) for x, s in zip(stamps, starts)]
m.FILL_ENDS = [fr(x) - fr(s) for x, s in zip(fills, starts)]
m.S_CTA = fr(34.87)
m.CTA_PILL = fr(35.1) - m.S_CTA
m.CTA_C = fr(40.68) - m.S_CTA
m.CLIP = fr(41.68)
m.OUTRO = fr(46.29) - m.CLIP + 14
m.TOTAL = m.CLIP + m.OUTRO
m.b31.BTN_POP = (6, 14, 22)
m.b31.BTN_PRESS = (fr(43.0) - m.CLIP, fr(44.0) - m.CLIP, fr(45.3) - m.CLIP)   # like / share / SUBSCRIBE on the words
m.OUT = os.path.join(HERE, "output", "kitna-current-khatarnak-VOICE-SHORT.mp4")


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
