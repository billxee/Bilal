"""EP001 short v2 audio: voice clean-up per scene ("Bilal Urdu" takes in audio_v2/),
placed on the motion timeline, soft transition whooshes, loudness -14 LUFS.
Usage: python3 motion_audio.py  -> render/motion/mix.wav
"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import motion_build as M  # noqa: E402

OUT = os.path.join(EP, "render/motion"); os.makedirs(OUT, exist_ok=True)
WHOOSH = os.path.abspath(os.path.join(EP, "../../../sounds/little-whoosh-3_ch_ase_freesound-423798.mp3"))
VOICE = ("highpass=f=70,equalizer=f=120:t=q:w=1:g=2,equalizer=f=350:t=q:w=1.2:g=-2,"
         "equalizer=f=3500:t=q:w=1.5:g=1.5,deesser=i=0.35,"
         "acompressor=threshold=-21dB:ratio=3:attack=8:release=140:makeup=2")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    return r.stderr


inputs, filt = [], []
for i, k in enumerate(M.ORDER):
    pre = "rubberband=pitch=0.94:formant=preserved," if k == "k01_hook" else ""
    inputs += ["-i", os.path.join(EP, "audio_v2", k + ".mp3")]
    ms = int(round(M.OFF[k] * 1000))
    filt.append(f"[{i}:a]aresample=48000,{pre}{VOICE},adelay={ms}|{ms}[v{i}]")
n = len(M.ORDER)
whs = [M.TITLE_AT - .25] + [t - .1 for t in M.TRANS[1:]]
for j, t in enumerate(whs):
    inputs += ["-i", WHOOSH]
    ms = int(round(max(0, t) * 1000))
    filt.append(f"[{n + j}:a]aresample=48000,pan=mono|c0=0.5*c0+0.5*c1,volume=0.22,afade=t=out:st=0.9:d=0.4,adelay={ms}|{ms}[w{j}]")
# low swell under the title sting
inputs += ["-f", "lavfi", "-i", "sine=f=55:d=2.6:sample_rate=48000"]
ms = int(round((M.TITLE_AT - .1) * 1000))
filt.append(f"[{n + len(whs)}:a]volume=0.20,afade=t=in:d=0.15,afade=t=out:st=0.6:d=2.0,adelay={ms}|{ms}[sw]")
labels = "".join(f"[v{i}]" for i in range(n)) + "".join(f"[w{j}]" for j in range(len(whs))) + "[sw]"
filt.append(f"{labels}amix=inputs={n + len(whs) + 1}:normalize=0,apad,atrim=0:{M.TOTAL:.3f}[mix]")
raw = os.path.join(OUT, "mix_raw.wav")
run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[mix]", "-ac", "1", "-ar", "48000", raw])
st = run(["ffmpeg", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"])
js = json.loads(st[st.rfind("{"):st.rfind("}") + 1])
lf = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
      f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
out = os.path.join(OUT, "mix.wav")
run(["ffmpeg", "-y", "-i", raw, "-af", lf + ",aresample=48000", "-ac", "2", "-ar", "48000", out])
st = run(["ffmpeg", "-i", out, "-af", "loudnorm=print_format=json,astats=metadata=0", "-f", "null", "-"])
j2 = json.loads(st[st.rfind("{"):st.rfind("}") + 1])
gain = -14.0 - float(j2["input_i"])
if abs(gain) > .2 and float(j2["input_tp"]) + gain < -1.0:
    tmp = out.replace(".wav", "_g.wav")
    run(["ffmpeg", "-y", "-i", out, "-af", f"volume={gain:.2f}dB,apad=whole_dur={M.TOTAL:.3f}", tmp]); os.replace(tmp, out)
    st = run(["ffmpeg", "-i", out, "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    j2 = json.loads(st[st.rfind("{"):st.rfind("}") + 1])
print("final I", j2["input_i"], "TP", j2["input_tp"], "LRA", j2["input_lra"])
