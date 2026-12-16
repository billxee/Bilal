#!/usr/bin/env python3
"""EP001 short cut: 16:9 4K, Urdu narration (voice "Bilal Urdu"), colourful kinetic English captions.

Inputs:  short.json (short.py), ../audio_short/<scene>.mp3 + timing.json,
         ../render/cards_png/*.png (cards.py), ../render/bg_png/*.png (backgrounds.py)
Makes:   ../render/short/...  and  ../out/EP001-short-what-is-islam-4k.mp4, ...-1080p.mp4, EP001-short.en.srt

  python3 short_build.py gfx        # keyword cards + chapter chips (HTML -> PNG)
  python3 short_build.py plan       # timeline + captions only
  python3 short_build.py seg <id>   # one segment
  python3 short_build.py all [--resume]
"""
import json, os, re, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
R = f"{EP}/render/short"
CARDS = f"{EP}/render/cards_png"
BG = f"{EP}/render/bg_png"
AUD = f"{EP}/audio_short"
OUT = f"{EP}/out"
FONTS = os.path.abspath(f"{EP}/../../brand/fonts")
LOGO = os.path.abspath(f"{EP}/../../brand/svg")
WHOOSH = os.path.abspath(f"{EP}/../../../sounds/little-whoosh-3_ch_ase_freesound-423798.mp3")
FPS, W, H = 30, 3840, 2160
TEMPO = 1.04            # narration sped up 4% (pitch kept) to land inside 4 minutes
PRE, POST, LAST_POST = 0.35, 0.6, 4.0
KW_DUR = 2.5

S = json.load(open(f"{HERE}/short.json"))
T = json.load(open(f"{AUD}/timing.json"))

CHAPTER = {"k02_word": ("01", "The word"), "k03_quran": ("02", "The Quran"), "k04_name": ("03", "Its name"),
           "k05_jibril": ("04", "In practice"), "k06_safety": ("05", "Safety"), "k07_close": ("06", "In short")}
INTRO = {"id": "intro", "bg": "title", "dur": 4.2,
         "layers": [("LOGO_INTRO", 0.15, 2.3, 0.5, 0.35, "card"), ("TITLE", 2.15, 4.2, 0.45, 0.0, "card")]}

# ------------------------------------------------------------------ graphics
KW = {
 "KW_PEACE": ("ISLAM <i>=</i> PEACE<b>?</b>", "إِسْلَام · سَلَام", "What does the word really mean?"),
 "KW_SOURCES": ("THE SOURCES", "", "The Quran  ·  Authentic Hadith"),
 "KW_PRACTICE": ("IN PRACTICE", "", "The Hadith of Jibril  ·  Sahih Muslim 8"),
 "KW_SALAM": ("SAFE FROM YOU", "مُسْلِم · سَلِمَ", "Sahih al-Bukhari 10  ·  Sahih Muslim 41"),
}
GFX_CSS = """
@font-face{font-family:Cinzel;src:url(file://%(F)s/Cinzel-Medium.ttf)}
@font-face{font-family:Cinzel;font-weight:600;src:url(file://%(F)s/Cinzel-SemiBold.ttf)}
@font-face{font-family:Inter;font-weight:500;src:url(file://%(F)s/Inter-Medium.ttf)}
@font-face{font-family:Amiri;font-weight:700;src:url(file://%(F)s/Amiri-Bold.ttf)}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;background:transparent;overflow:hidden;color:#F3EBDD;font-family:Inter}
.kw{position:absolute;left:0;right:0;top:300px;text-align:center}
.kw .ar{font-family:Amiri;font-weight:700;font-size:64px;color:#E4C978;direction:rtl;line-height:1.4;
  text-shadow:0 4px 24px rgba(0,0,0,.6)}
.kw h1{font-family:Cinzel;font-weight:600;font-size:150px;letter-spacing:.06em;line-height:1.1;
  background:linear-gradient(180deg,#FFF3CF 0%%,#E4C978 45%%,#B8862F 100%%);-webkit-background-clip:text;color:transparent;
  filter:drop-shadow(0 8px 30px rgba(0,0,0,.55))}
.kw h1 i{font-style:normal;color:#5FE0C8;-webkit-text-fill-color:#5FE0C8}
.kw h1 b{-webkit-text-fill-color:#FF9A76;color:#FF9A76}
.kw .rule{display:flex;align-items:center;gap:16px;width:760px;margin:26px auto 22px}
.kw .rule:before,.kw .rule:after{content:"";flex:1;height:2px;background:linear-gradient(90deg,transparent,#C9A24A,transparent)}
.kw .rule i{width:14px;height:14px;background:#C9A24A;transform:rotate(45deg)}
.kw p{font-size:38px;letter-spacing:.04em;color:#F3EBDD;text-shadow:0 3px 16px rgba(0,0,0,.7)}
.chip{position:absolute;left:70px;top:944px;display:flex;align-items:center;gap:18px;
  padding:12px 26px 12px 14px;background:rgba(14,42,34,.82);border:1.5px solid rgba(201,162,74,.6);border-radius:4px}
.chip .n{font-family:Cinzel;font-weight:600;font-size:22px;color:#0E2A22;background:#C9A24A;padding:6px 12px 4px;border-radius:3px}
.chip .t{font-family:Cinzel;font-size:23px;letter-spacing:.14em;color:#E4C978;text-transform:uppercase}
.chip img{height:34px}
"""


def gfx():
    d = f"{R}/gfx_html"; os.makedirs(d, exist_ok=True)
    css = GFX_CSS % {"F": FONTS}
    def page(name, body):
        open(f"{d}/{name}.html", "w").write(
            f"<!doctype html><meta charset=utf-8><style>{css}</style><body>{body}"
            "<script>document.fonts.ready.then(()=>document.body.dataset.ready='1')</script>")
    for k, (h1, ar, p) in KW.items():
        page(k, f'<div class=kw>{f"<div class=ar>{ar}</div>" if ar else ""}<h1>{h1}</h1>'
                f'<div class=rule><i></i></div><p>{p}</p></div>')
    for sid, (n, t) in CHAPTER.items():
        page(f"CH_{sid}", f'<div class=chip><img src="file://{LOGO}/logo-mark.svg"><span class=n>{n}</span>'
                          f'<span class=t>{t}</span></div>')
    subprocess.run(["node", f"{HERE}/render_html.js", d, f"{R}/gfx_png"], check=True)


# ------------------------------------------------------------------ timeline
def plan():
    segs, t0 = [], 0.0
    scenes = S["scenes"]
    for si, sc in enumerate(scenes):
        sid = sc["id"]
        tm = T[sid]
        st = [x / TEMPO for x in tm["starts"]]; end = tm["end"] / TEMPO
        post = LAST_POST if si == len(scenes) - 1 else POST
        dur = round(PRE + end + post, 3)
        cues, cards, kws = [], [], []
        for i, c in enumerate(sc["cues"]):
            a = PRE + st[i]
            b = PRE + (st[i + 1] if i + 1 < len(st) else end)
            cues.append({"en": c["en"], "start": round(a, 3), "end": round(b - 0.05, 3)})
            if c.get("kw"):
                kws.append((c["kw"], a, c.get("kwhold", KW_DUR)))
            cid = c.get("card") or c.get("chip")
            if cid:
                if c.get("kw"):
                    a = a + KW_DUR          # keyword card first, then the source card
                cards.append((cid, a))
        layers = []
        for k, (cid, a) in enumerate(cards):
            b = cards[k + 1][1] if k + 1 < len(cards) else dur
            layers.append((cid, round(a, 3), round(b, 3), 0.55, 0.0 if k + 1 == len(cards) else 0.4, "card"))
        for kw, a, hold in kws:
            nxt = [x for _, x in cards if x > a + 0.01] + [x for _, x, _ in kws if x > a + 0.01] + [dur]
            b = min(a + hold, min(nxt))
            layers.append((kw, round(a, 3), round(b, 3), 0.45, 0.4 if b < dur else 0.0, "kw"))
        if sid in CHAPTER:
            layers.append((f"CH_{sid}", 0.4, round(min(5.4, dur - 0.3), 3), 0.5, 0.5, "chip"))
        segs.append({"id": sid, "bg": sc["bg"], "dur": dur, "start": round(t0, 3), "cues": cues,
                     "layers": layers, "audio": f"{AUD}/{sid}.mp3", "audio_at": PRE})
        t0 += dur
        if si == 0:                         # title sting right after the hook
            segs.append(dict(INTRO, start=round(t0, 3), cues=[], audio=None))
            t0 += INTRO["dur"]
    return segs, round(t0, 3)


# ------------------------------------------------------------------ captions
GOLD, TEAL, SKY, CORAL = "&H78C9E4&", "&HC8E05F&", "&HFFC58E&", "&H769AFF&"   # ASS = &HBBGGRR&
KEYS = {
    GOLD: "islam islām allah submission submit submits submitted submitting submitted. muslim muslims aslama "
          "aslam lord religion god",
    TEAL: "peace safety safe salām salāmah salima sīn lām mīm good",
    SKY: "quran hadith hadiths sahih bukhari al-bukhari chapter verse surah al-baqarah",
    CORAL: "prayer zakah fast ramadan pilgrimage testify jibril ibrahim abraham nuh noah ‘umar five two "
           "tongue hand words",
}
KEYMAP = {w: col for col, ws in KEYS.items() for w in ws.split()}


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
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CAP,Inter Medium,96,&H00DDEBF3,&H000000FF,&H00140F0A,&H8C000000,0,0,0,0,100,100,0,0,1,5,4,2,200,200,150,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def chunks(text, maxc=40):
    """Split at punctuation where possible, else at the last space that fits."""
    words, out, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > maxc:
            out.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
        if len(cur) >= 16 and re.search(r"[,:;.?!]”?$", w):
            out.append(cur); cur = ""
    if cur:
        out.append(cur)
    if len(out) > 1 and len(out[-1]) < 10 and len(out[-2]) + len(out[-1]) < maxc + 8:
        last = out.pop(); out[-1] = out[-1] + " " + last
    return out


def esc(w):
    w = w.replace("\\", "").replace("{", "(").replace("}", ")")
    return w.replace("ﷺ", "{\\fnAmiri}ﷺ{\\fnInter Medium}")


def kinetic_line(text, dur_ms):
    """Words rise in one after another; key words get a colour and a small pop."""
    words = text.split()
    n = len(words)
    span = min(dur_ms * 0.55, 90 * n + 120)
    parts = []
    for i, w in enumerate(words):
        t0 = int(span * i / max(n, 1))
        key = re.sub(r"[^\wāīūḥṣṭ‘’-]", "", w.lower()).strip("’'")
        col = KEYMAP.get(key)
        tag = f"{{\\alpha&HFF&\\t({t0},{t0 + 160},\\alpha&H00&)"
        if col:
            tag += f"\\c{col}\\fscx112\\fscy112\\t({t0},{t0 + 220},\\fscx100\\fscy100)"
        tag += "}"
        reset = "{\\c&HDDEBF3&}" if col else ""
        parts.append(tag + esc(w) + reset)
    return " ".join(parts)


def write_captions(segs):
    os.makedirs(f"{R}/ass", exist_ok=True); os.makedirs(OUT, exist_ok=True)
    srt, n = [], 0
    for sg in segs:
        lines = [ASS_HEAD]
        for c in sg["cues"]:
            n += 1
            a, b = c["start"], c["end"]
            srt.append(f"{n}\n{ts_srt(sg['start'] + a)} --> {ts_srt(sg['start'] + b)}\n{c['en']}\n")
            ch = chunks(c["en"])
            tot = sum(len(x) for x in ch)
            t = a
            for x in ch:
                d = (b - a) * len(x) / tot
                ms = int(d * 1000)
                txt = "{\\fad(0,120)\\move(1920,2030,1920,2010,0,220)}" + kinetic_line(x, ms)
                lines.append(f"Dialogue: 0,{ts_ass(t)},{ts_ass(t + d - 0.02)},CAP,,0,0,0,,{txt}\n")
                t += d
        open(f"{R}/ass/{sg['id']}.ass", "w").write("".join(lines))
    open(f"{OUT}/EP001-short.en.srt", "w").write("\n".join(srt))


# ------------------------------------------------------------------ video
def cropped(cid, kind):
    os.makedirs(f"{R}/crop", exist_ok=True)
    src = f"{CARDS}/{cid}.png" if kind == "card" else f"{R}/gfx_png/{cid}.png"
    dst = f"{R}/crop/{cid}.png"
    im = Image.open(src)
    x0, y0, x1, y1 = im.getchannel("A").getbbox()
    x0, y0 = max(0, x0 // 2 * 2 - 40), max(0, y0 // 2 * 2 - 40)
    x1, y1 = min(W, (x1 + 1) // 2 * 2 + 40), min(H, (y1 + 1) // 2 * 2 + 40)
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        im.crop((x0, y0, x1, y1)).save(dst)
    return dst, x0, y0


def render_segment(sg, k, preset="medium"):
    D = sg["dur"]
    ins = ["-framerate", str(FPS), "-i", f"{BG}/{sg['bg']}.png"]
    dx, dy = 4224 - W, 2376 - H
    xs = f"{dx}*t/{D}" if k % 2 == 0 else f"{dx}*(1-t/{D})"
    ys = f"{dy}*(0.2+0.6*t/{D})" if k % 3 else f"{dy}*(0.8-0.6*t/{D})"
    f = [f"[0]loop=loop=-1:size=1:start=0,setpts=N/{FPS}/TB,crop={W}:{H}:x='{xs}':y='{ys}',format=yuv420p[v0]"]
    last = "v0"
    for i, (cid, a, b, fi, fo, kind) in enumerate(sg["layers"], 1):
        path, x, y = cropped(cid, kind)
        ins += ["-framerate", str(FPS), "-i", path]
        chain = f"[{i}]loop=loop=-1:size=1:start=0,setpts=N/{FPS}/TB,format=yuva420p,fade=in:st={a}:d={fi}:alpha=1"
        if fo:
            chain += f",fade=out:st={max(a, b - fo)}:d={fo}:alpha=1"
        f.append(chain + f"[c{i}]")
        if kind == "chip":      # slides in from the left
            xe = f"{x}-260*pow(max(0\\,1-(t-{a})/0.6)\\,3)"
            ye = str(y)
        else:                   # rises into place with an ease-out
            rise = 120 if kind == "kw" else 70
            xe = str(x)
            ye = f"{y}+{rise}*pow(max(0\\,1-(t-{a})/0.7)\\,3)"
        f.append(f"[{last}][c{i}]overlay=x='{xe}':y='{ye}':enable='between(t,{a},{b})':eof_action=pass[v{i}]")
        last = f"v{i}"
    tail = f"[{last}]"
    if sg["cues"]:
        tail += f"subtitles={R}/ass/{sg['id']}.ass:fontsdir={FONTS},"
    tail += f"fade=in:st=0:d=0.3,fade=out:st={D - 0.3}:d=0.3[out]"
    f.append(tail)
    os.makedirs(f"{R}/seg", exist_ok=True)
    out = f"{R}/seg/{k:02d}_{sg['id']}.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(f), "-map", "[out]",
           "-t", str(D), "-r", str(FPS), "-c:v", "libx264", "-preset", preset, "-crf", "17",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.1", "-g", "60", "-an", out]
    subprocess.run(cmd, check=True)
    return out


# ------------------------------------------------------------------ audio
def build_audio(segs, total):
    ins, f, labels = [], [], []
    def add(path, ms, chain):
        ins.extend(["-i", path]); j = len(labels)
        f.append(f"[{j}]aresample=48000,aformat=channel_layouts=mono,{chain}adelay={ms}[a{j}]")
        labels.append(f"[a{j}]")
    for k, sg in enumerate(segs):
        if sg.get("audio"):
            add(sg["audio"], int(round((sg["start"] + sg["audio_at"]) * 1000)), f"atempo={TEMPO},")
        if k > 0:                                   # soft whoosh into each new scene
            vol = "-16dB" if sg["id"] == "intro" else "-24dB"
            add(WHOOSH, max(0, int(round((sg["start"] - 0.45) * 1000))), f"volume={vol},")
    f.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,apad=whole_dur={total}[m]")
    mix = f"{R}/mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(f), "-map", "[m]",
                    "-t", str(total), "-ac", "1", mix], check=True)
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", mix, "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = json.loads(p[p.rindex("{"):p.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    final = f"{R}/voice.m4a"
    lin = f"{R}/voice_linear.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mix, "-af", ln + ",aresample=48000", "-ac", "2", lin], check=True)
    # linear loudnorm stops short of -14 when peaks hit the ceiling: +1.3 dB into a gentle limiter (~-1.7 dBFS)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", lin, "-af",
                    "volume=1.3dB,alimiter=limit=0.82:attack=3:release=60:level=disabled,aresample=48000",
                    "-c:a", "aac", "-b:a", "256k", final], check=True)
    return final


def concat_and_mux(files, audio, total):
    lst = f"{R}/seg/list.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in files))
    vid = f"{R}/video_only.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    out = f"{OUT}/EP001-short-what-is-islam-4k.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", audio, "-map", "0:v", "-map", "1:a",
                    "-c", "copy", "-t", str(total), "-movflags", "+faststart",
                    "-metadata", "title=What is Islam? | Divine Path EP 1 (short cut)", out], check=True)
    hd = f"{OUT}/EP001-short-what-is-islam-1080p.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-vf", "scale=1920:1080:flags=lanczos",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-c:a", "copy", "-movflags", "+faststart", hd], check=True)
    return out, hd


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "plan"
    if mode == "gfx":
        gfx(); sys.exit()
    segs, total = plan()
    os.makedirs(R, exist_ok=True)
    json.dump({"total": total, "segments": segs}, open(f"{R}/timeline.json", "w"), ensure_ascii=False, indent=1)
    write_captions(segs)
    print(f"total {total:.2f}s ({int(total // 60)}:{total % 60:04.1f}), {len(segs)} segments")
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
        print(concat_and_mux(files, build_audio(segs, total), total))
