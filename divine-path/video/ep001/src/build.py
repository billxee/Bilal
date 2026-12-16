#!/usr/bin/env python3
"""Assemble EP001: timeline -> per-segment 4K video (background pan + cards +
English captions) -> concat -> mux with the loudness-normalised Urdu voiceover.

Inputs (made by the other scripts in this folder):
  narration.json  timing.json        cues and cue start times (seconds, per section)
  ../audio/<section>.mp3             Urdu voiceover, one file per section
  ../render/cards_png/<CARD>.png     3840x2160 transparent cards  (cards.py + render_html.js)
  ../render/bg_png/<bg>.png          4224x2376 backgrounds         (backgrounds.py + render_html.js)
Outputs: ../out/EP001-what-is-islam.mp4, EP001.en.srt, EP001.ur.srt, timeline.json

  python3 build.py plan           # timeline, captions, SRTs only
  python3 build.py seg <name>     # render one segment
  python3 build.py all            # everything
"""
import json, os, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
R = f"{EP}/render"
OUT = f"{EP}/out"
FONTS = os.path.abspath(f"{EP}/../../brand/fonts")
WHOOSH = os.path.abspath(f"{EP}/../../../sounds/little-whoosh-3_ch_ase_freesound-423798.mp3")
FPS, W, H = 30, 3840, 2160
sys.path.insert(0, HERE)
from cards import CARDS, EXTRA, word  # noqa: E402
SOURCED = {"اَسْلِمْ": word(2, 131, "أَسْلِمْ"), "اَسْلَمْتُ": word(2, 131, "أَسْلَمْتُ"),
           "اَسْلَمَ": word(3, 83, "أَسْلَمَ")}

N = json.load(open(f"{HERE}/narration.json"))
T = json.load(open(f"{HERE}/timing.json"))
PRE, POST, LAST_POST = 0.6, 1.0, 6.0
FADE_IN, FADE_OUT = 0.5, 0.45
INTRO = {"id": "intro", "bg": "title", "dur": 8.0,
         "layers": [("LOGO_INTRO", 0.6, 4.4, 0.9, 0.6), ("TITLE", 4.2, 8.0, 0.8, 0.0)],
         "whoosh_at": 1.45}          # logo fully revealed ~1.5 s into the intro


def plan():
    segs, t0 = [], 0.0
    order = [s["id"] for s in N["sections"]]
    for s in N["sections"]:
        if s["id"] == "s02_word":          # title sequence after the cold open
            segs.append(dict(INTRO, start=t0, cues=[], audio=None))
            t0 += INTRO["dur"]
        tm = T[s["id"]]
        post = LAST_POST if s["id"] == order[-1] else POST
        dur = round(PRE + tm["end"] + post, 3)
        st = tm["starts"]
        cues, cardpts = [], []
        for i, c in enumerate(s["cues"]):
            a = PRE + st[i]
            b = PRE + (st[i + 1] if i + 1 < len(st) else tm["end"])
            cues.append({"en": c["en"], "ur": c["ur"], "start": round(a, 3), "end": round(b - 0.04, 3)})
            cid = EXTRA.get((s["id"], i), c.get("card"))
            if cid:
                cardpts.append((a, cid))
        layers = []
        for k, (a, cid) in enumerate(cardpts):
            b = cardpts[k + 1][0] if k + 1 < len(cardpts) else dur
            last = k + 1 == len(cardpts)
            layers.append((cid, round(a, 3), round(b, 3), FADE_IN, 0.0 if last else FADE_OUT))
        segs.append({"id": s["id"], "bg": s["bg"], "dur": dur, "start": round(t0, 3), "cues": cues,
                     "layers": layers, "audio": f"{EP}/audio/{s['id']}.mp3", "audio_at": PRE})
        t0 += dur
    return segs, round(t0, 3)


# ------------------------------------------------------------ captions
def ts_srt(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def ts_ass(t):
    cs = int(round(t * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"


ASS_HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 3840
PlayResY: 2160
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: EN,Inter Medium,76,&H00F3EBDD,&H000000FF,&H00100C08,&H96000000,0,0,0,0,100,100,0,0,1,4,3,2,560,560,120,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def ass_text(s):
    s = s.replace("\\", "").replace("{", "(").replace("}", ")")
    return s.replace("ﷺ", "{\\fnAmiri}ﷺ{\\fnInter Medium}")   # Inter has no ﷺ glyph


def write_captions(segs):
    os.makedirs(f"{R}/ass", exist_ok=True); os.makedirs(OUT, exist_ok=True)
    en, ur, n = [], [], 0
    ar_b10 = CARDS["H_B10"]["ar"]
    for sg in segs:
        lines = [ASS_HEAD]
        for c in sg["cues"]:
            lines.append(f"Dialogue: 0,{ts_ass(c['start'])},{ts_ass(c['end'])},EN,,0,0,0,,{ass_text(c['en'])}\n")
            n += 1
            a, b = sg["start"] + c["start"], sg["start"] + c["end"]
            en.append(f"{n}\n{ts_srt(a)} --> {ts_srt(b)}\n{c['en']}\n")
            u = c["ur"]
            if u.startswith("عربی میں:"):          # use the dataset's Arabic, not a typed copy
                u = "عربی میں: " + ar_b10
            for typed, src in SOURCED.items():     # Quranic word forms: Tanzil spelling
                u = u.replace(typed, src)
            ur.append(f"{n}\n{ts_srt(a)} --> {ts_srt(b)}\n{u}\n")
        open(f"{R}/ass/{sg['id']}.ass", "w").write("".join(lines))
    open(f"{OUT}/EP001.en.srt", "w").write("\n".join(en))
    open(f"{OUT}/EP001.ur.srt", "w").write("\n".join(ur))


# ------------------------------------------------------------ video
def cropped(cid):
    """Crop a full-frame card to its visible box (even-aligned) to keep overlays cheap."""
    os.makedirs(f"{R}/cards_crop", exist_ok=True)
    src, dst = f"{R}/cards_png/{cid}.png", f"{R}/cards_crop/{cid}.png"
    im = Image.open(src)
    x0, y0, x1, y1 = im.getchannel("A").getbbox()
    x0, y0 = x0 // 2 * 2, y0 // 2 * 2
    x1, y1 = min(W, (x1 + 1) // 2 * 2), min(H, (y1 + 1) // 2 * 2)
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        im.crop((x0, y0, x1, y1)).save(dst)
    return dst, x0, y0


def render_segment(sg, k, preset="medium"):
    D = sg["dur"]
    ins = ["-framerate", str(FPS), "-i", f"{R}/bg_png/{sg['bg']}.png"]
    dx, dy = 4224 - W, 2376 - H
    # slow pan, direction alternates per segment
    xs = f"{dx}*t/{D}" if k % 2 == 0 else f"{dx}*(1-t/{D})"
    ys = f"{dy}*(0.25+0.5*t/{D})"
    f = [f"[0]loop=loop=-1:size=1:start=0,setpts=N/{FPS}/TB,crop={W}:{H}:x='{xs}':y='{ys}',format=yuv420p[v0]"]
    last = "v0"
    for i, (cid, a, b, fi, fo) in enumerate(sg["layers"], 1):
        path, x, y = cropped(cid)
        ins += ["-framerate", str(FPS), "-i", path]
        chain = f"[{i}]loop=loop=-1:size=1:start=0,setpts=N/{FPS}/TB,format=yuva420p,fade=in:st={a}:d={fi}:alpha=1"
        if fo:
            chain += f",fade=out:st={b - fo}:d={fo}:alpha=1"
        f.append(chain + f"[c{i}]")
        f.append(f"[{last}][c{i}]overlay=x={x}:y={y}:enable='between(t,{a},{b})':eof_action=pass[v{i}]")
        last = f"v{i}"
    tail = f"[{last}]"
    if sg["cues"]:
        tail += f"subtitles={R}/ass/{sg['id']}.ass:fontsdir={FONTS},"
    tail += f"fade=in:st=0:d=0.5,fade=out:st={D - 0.6}:d=0.6[out]"
    f.append(tail)
    os.makedirs(f"{R}/seg", exist_ok=True)
    out = f"{R}/seg/{k:02d}_{sg['id']}.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(f), "-map", "[out]",
           "-t", str(D), "-r", str(FPS), "-c:v", "libx264", "-preset", preset, "-crf", "18",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.1", "-g", "60", "-an", out]
    subprocess.run(cmd, check=True)
    return out


# ------------------------------------------------------------ audio
def build_audio(segs, total):
    ins, f, labels = [], [], []
    for sg in segs:
        if sg.get("audio"):
            ms = int(round((sg["start"] + sg["audio_at"]) * 1000))
            ins += ["-i", sg["audio"]]
            f.append(f"[{len(labels)}]aresample=48000,aformat=channel_layouts=mono,adelay={ms}[a{len(labels)}]")
            labels.append(f"[a{len(labels)}]")
        if sg["id"] == "intro":
            ms = int(round((sg["start"] + sg["whoosh_at"] - 0.85) * 1000))
            ins += ["-i", WHOOSH]
            f.append(f"[{len(labels)}]aresample=48000,aformat=channel_layouts=mono,volume=-14dB,adelay={ms}[a{len(labels)}]")
            labels.append(f"[a{len(labels)}]")
    f.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,apad=whole_dur={total}[m]")
    mix = f"{R}/mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(f), "-map", "[m]",
                    "-t", str(total), "-ac", "1", mix], check=True)
    # two-pass loudness normalisation to -14 LUFS integrated, -1.5 dBTP (YouTube)
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", mix, "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = json.loads(p[p.rindex("{"):p.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    final = f"{R}/voice.m4a"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mix, "-af", ln + ",aresample=48000", "-ac", "2",
                    "-c:a", "aac", "-b:a", "256k", final], check=True)
    return final


def concat_and_mux(seg_files, audio, total):
    lst = f"{R}/seg/list.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in seg_files))
    vid = f"{R}/video_only.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    out = f"{OUT}/EP001-what-is-islam.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", audio, "-map", "0:v", "-map", "1:a",
                    "-c", "copy", "-t", str(total), "-movflags", "+faststart",
                    "-metadata", "title=What is Islam? | Divine Path EP 1", out], check=True)
    return out


if __name__ == "__main__":
    segs, total = plan()
    json.dump({"total": total, "segments": segs}, open(f"{R}/timeline.json", "w"), ensure_ascii=False, indent=1)
    write_captions(segs)
    mode = sys.argv[1] if len(sys.argv) > 1 else "plan"
    print(f"total {total:.2f}s, {len(segs)} segments")
    if mode == "seg":
        k = [s["id"] for s in segs].index(sys.argv[2])
        print(render_segment(segs[k], k, *(sys.argv[3:4] or [])))
    elif mode == "audio":
        print(build_audio(segs, total))
    elif mode == "all":
        files = []
        for k, sg in enumerate(segs):
            o = f"{R}/seg/{k:02d}_{sg['id']}.mp4"
            if os.path.exists(o) and "--resume" in sys.argv:
                files.append(o); continue
            print("render", sg["id"], sg["dur"], flush=True)
            files.append(render_segment(sg, k))
        a = build_audio(segs, total)
        print(concat_and_mux(files, a, total))
