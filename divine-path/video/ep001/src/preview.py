#!/usr/bin/env python3
"""Voice-test preview: ~20 s clip in the EP001 style, voiced with the cloned
ElevenLabs voice "Bilal Urdu", with synced Urdu + English captions and the
Quran 2:131 card (Arabic / Urdu / English) since the passage quotes that verse.
Passage: narration.py s03_act cues 1-3. Cue starts = ElevenLabs word timestamps."""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build  # noqa: E402
from build import R, FONTS, ts_ass, ts_srt, ass_text  # noqa: E402
import narration  # noqa: E402

P = f"{os.path.dirname(HERE)}/preview"
AUDIO = f"{P}/voice-test-bilal-urdu.mp3"
STARTS, END = [0.0, 5.28, 9.6], 18.88        # words 0, 11, 22 of the TTS text
PRE, POST = 0.8, 1.4
cues_src = [c for s in narration.SECTIONS if s["id"] == "s03_act" for c in s["cues"]][1:4]
D = round(PRE + END + POST, 2)

cues = []
for i, c in enumerate(cues_src):
    a = PRE + STARTS[i]
    b = PRE + (STARTS[i + 1] if i + 1 < len(STARTS) else END) - 0.04
    cues.append({"en": c["en"], "ur": narration.tts_line(c).rstrip("،"), "start": a, "end": b})

HEAD = build.ASS_HEAD.replace(
    "Style: EN,", "Style: UR,Noto Nastaliq Urdu,74,&H00BFDDEA,&H000000FF,&H00100C08,&H96000000,0,0,0,0,100,100,0,0,1,4,3,2,420,420,250,1\n"
                  "Style: TAG,Cinzel,40,&H004AA2C9,&H000000FF,&H00100C08,&H00000000,0,0,0,0,100,100,0,0,1,2,0,7,90,90,80,1\n"
                  "Style: EN,").replace(",2,560,560,120,1", ",2,560,560,90,1")
lines = [HEAD, f"Dialogue: 1,{ts_ass(0)},{ts_ass(D)},TAG,,0,0,0,,VOICE TEST · BILAL URDU\n"]
for c in cues:
    lines.append(f"Dialogue: 0,{ts_ass(c['start'])},{ts_ass(c['end'])},EN,,0,0,0,,{ass_text(c['en'])}\n")
os.makedirs(f"{R}/ass", exist_ok=True)
open(f"{R}/ass/preview.ass", "w").write("".join(lines))
for lang in ("en", "ur"):
    open(f"{P}/voice-test.{lang}.srt", "w").write("\n".join(
        f"{i}\n{ts_srt(c['start'])} --> {ts_srt(c['end'])}\n{c[lang]}\n" for i, c in enumerate(cues, 1)))

# Urdu captions: typeset by Chromium (libass cannot shape Nastaliq), overlaid as images
import html as _h
os.makedirs(f"{R}/capt", exist_ok=True)
for i, c in enumerate(cues):
    open(f"{R}/capt/CAP_PV_{i}.html", "w").write(
        "<!DOCTYPE html><html><head><meta charset=utf-8><style>"
        f"@font-face{{font-family:N;src:url(file://{FONTS}/NotoNastaliqUrdu-Regular.ttf)}}"
        "*{margin:0}html,body{width:1920px;height:1080px;background:transparent}"
        "div{position:absolute;left:180px;right:180px;bottom:118px;text-align:center;direction:rtl;"
        "font-family:N;font-size:38px;line-height:2.05;color:#EADDBF;"
        "text-shadow:0 0 3px #100C08,0 0 3px #100C08,0 3px 6px rgba(0,0,0,.8)}</style></head>"
        f"<body><div>{_h.escape(c['ur'])}</div><script>document.fonts.ready.then(()=>document.body.dataset.ready=1)</script></body></html>")
subprocess.run(["node", f"{HERE}/render_html.js", f"{R}/capt", f"{R}/cards_png"], check=True, capture_output=True)

seg = {"id": "preview", "bg": "dawn_desert2", "dur": D, "cues": cues,
       "layers": [("Q_2_131", PRE, D, 0.6, 0.0)] +
       [(f"CAP_PV_{i}", c["start"], c["end"] + 0.04, 0.12, 0.12) for i, c in enumerate(cues)]}
vid = build.render_segment(seg, 0)

# loudness: two-pass to -14 LUFS / -1.5 dBTP
p = subprocess.run(["ffmpeg", "-hide_banner", "-i", AUDIO, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                    "-f", "null", "-"], capture_output=True, text=True).stderr
m = json.loads(p[p.rindex("{"):p.rindex("}") + 1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
out = f"{P}/EP001-voice-test-bilal-urdu.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", AUDIO, "-filter_complex",
                f"[1]aresample=48000,{ln},adelay={int(PRE * 1000)},apad=whole_dur={D}[a]", "-map", "0:v", "-map", "[a]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ac", "2", "-t", str(D), "-movflags", "+faststart", out],
               check=True)
print(out, D)
