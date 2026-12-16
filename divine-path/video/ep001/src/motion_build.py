"""EP001 short, v2: motion-graphics timeline (1080p, 30 fps).

Builds render/motion/index.html: one self-contained page that draws every frame
for a given time t (window.seek(t)); motion_capture.js screenshots it frame by
frame. All religious text comes from cards.py (verbatim from the source datasets);
excerpts shown here are cut with the same verbatim helpers (cards.ha / cards.hu /
cards.word) or taken whole from CARDS. Nothing Quranic or from a hadith is typed here.

Timing: audio_v2/timing.json (cue starts and word beats from the TTS alignment of
the "Bilal Urdu" takes). Layout constants are shared with motion_audio.py.

Usage: python3 motion_build.py   -> render/motion/index.html, render/motion/timeline.json
"""
import html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import cards as C  # noqa: E402

FONTS = C.FONTS
LOGO = os.path.abspath(os.path.join(EP, "../../brand/svg/logo-mark.svg"))
OUT = os.path.join(EP, "render/motion")
FPS = 30

SHORT = json.load(open(os.path.join(HERE, "short.json")))
TIM = json.load(open(os.path.join(EP, "audio_v2/timing.json")))
SC = {s["id"]: s for s in SHORT["scenes"]}

# ------------------------------------------------------------------ layout
LEAD = 0.6          # black/environment before the first word
TITLE_GAP = 0.35    # after the hook, before the title sting
TITLE_LEN = 3.4     # title sting
GAP = 0.75          # silence between scenes (transition sits here)
END_HOLD = 3.6      # after the last word
ORDER = ["k01_hook", "k02_word", "k03_quran", "k04_name", "k05_jibril", "k06_safety", "k07_close"]


def layout():
    off, t = {}, LEAD
    title = None
    for i, k in enumerate(ORDER):
        off[k] = t
        t += TIM[k]["end"]
        if k == "k01_hook":
            title = t + TITLE_GAP
            t = title + TITLE_LEN
        elif i < len(ORDER) - 1:
            t += GAP
    return off, title, t + END_HOLD


OFF, TITLE_AT, TOTAL = layout()

CHAPTERS = {"k02_word": "01 · The word", "k03_quran": "02 · In the Quran", "k04_name": "03 · The name of a religion",
            "k05_jibril": "04 · The Hadith of Jibril", "k06_safety": "05 · Safe from you", "k07_close": "06 · Summary"}
ENV = {"k01_hook": "desert", "k02_word": "geo", "k03_quran": "desert2", "k04_name": "night",
       "k05_jibril": "arches", "k06_safety": "city", "k07_close": "geo2"}


def e(s):
    return html.escape(s, quote=False)


def A(cls, a, t, out, d=0.7, tag="div", inner="", extra=""):
    """An animated element: appears at global time t with animation a, leaves with its shot at out."""
    return (f'<{tag} class="{cls}" data-in="{t:.3f}" data-out="{out:.3f}" data-a="{a}" data-d="{d}"{extra}>'
            f'{inner}</{tag}>')


def hl(text, needle, t, cls="hw"):
    """Wrap the verbatim occurrence of `needle` (an exact substring of `text`) for a highlight at time t."""
    i = text.find(needle)
    if i < 0:
        sys.exit(f"highlight not found: {needle!r}")
    return (e(text[:i]) + f'<span class="{cls}" data-hl="{t:.3f}">' + e(needle) + "</span>" + e(text[i + len(needle):]))


def ar_sub(text, plain):
    """Verbatim span of text that matches `plain` ignoring harakat."""
    return C._ar_excerpt(text, plain, plain, "highlight")


BORDER = '<i class="bt"></i><i class="bb"></i><i class="bl"></i><i class="br"></i>'


def panel(t, out, inner, w=1480, cls=""):
    return (f'<div class="panel {cls}" style="width:{w}px">'
            + A("pbg", "fade", t, out, 0.6) + A("pbd", "border", t, out, 1.1, inner=BORDER)
            + f'<div class="pin">{inner}</div></div>')


def head(t, out, badge, kicker, sub=""):
    return ('<div class="head">' + A("badge", "pop", t + .1, out, .5, tag="span", inner=e(badge))
            + A("kick", "left", t + .25, out, .7, tag="span", inner=e(kicker))
            + (A("sub", "left", t + .4, out, .7, tag="span", inner="· " + e(sub)) if sub else "") + "</div>")


def rule(t, out):
    return A("rule", "grow", t, out, .9, inner="<b></b><i></i><b></b>")


SHOTS = []


def shot(scene, t0, t1, inner, cls="", y=None):
    """t0/t1 scene-local; returns global (in, out)."""
    a, b = OFF[scene] + t0, OFF[scene] + t1
    SHOTS.append((a, b, inner(a, b), cls))


def S(scene, t):
    return OFF[scene] + t


# ------------------------------------------------------------- shot makers
def verse_shot(scene, cid, t0, t1, ur0, ur1, his=(), en_show=True):
    c = C.CARDS[cid]

    def inner(a, b):
        ar = e(c["ar"])
        for needle, tt in his:
            ar = ar.replace(e(needle), f'<span class="hw" data-hl="{S(scene, tt):.3f}">{e(needle)}</span>', 1)
        dots = "… " if c.get("ellipsis") else ""
        body = (head(a, b, c["badge"], c["ref"], c["kicker"])
                + A("ar q", "wipeR", a + .35, b, min(2.6, .9 + len(c["ar"]) / 90), inner=ar)
                + rule(a + .9, b)
                + A("ur", "wipeR", S(scene, ur0), b, max(1.2, ur1 - ur0), inner=e(c["ur"]))
                + (A("en", "rise", min(a + 1.8, S(scene, ur0) + .6), b, .9, inner=e(c["en"])) if en_show else "")
                + A("credit", "fade", a + 1.4, b, 1, inner=e(c["credit"])))
        return panel(a, b, body)
    shot(scene, t0, t1, inner)


def kw_shot(scene, t0, t1, big, ar, sub, extra=None, cls="kw"):
    def inner(a, b):
        letters = "".join(f'<span>{"&nbsp;" if ch == " " else e(ch)}</span>' for ch in big)
        out = (A("kwbig", "letters", a + .1, b, .55, inner=letters, extra=' data-st="0.045"')
               + (A("kwar", "wipeR", a + .7, b, 1.2, inner=e(ar)) if ar else "")
               + A("kwline", "grow", a + .5, b, 1.0, inner="<b></b><i></i><b></b>")
               + A("kwsub", "rise", a + .9, b, .8, inner=e(sub)))
        if extra:
            out += extra(a, b)
        return f'<div class="{cls}">{out}</div>'
    shot(scene, t0, t1, inner)


# ---------------------------------------------------------------- k01 hook
T = TIM["k01_hook"]


def kw_peace(a, b):
    s = OFF["k01_hook"]
    w = lambda txt, cls, t, an="pop", d=.6: A(cls, an, s + t, b, d, tag="span", inner=txt)
    return ('<div class="kwp">'
            + '<div class="kwprow">'
            + w("ISLAM", "kp1 gold", .25, "rise", .8) + w("=", "kp2", 1.25) + w("PEACE", "kp3", 1.55, "rise", .8)
            + w("?", "kp4", 2.2, "pop", .5)
            + A("kstrike", "grow", s + 9.25, b, .55)
            + "</div>"
            + f'<div class="kwpsub">'
            + A("kpa", "wipeR", s + 3.4, b, 1.4, tag="span",
                inner='<span class="pw" data-hl="%.3f">سَلَام</span> &nbsp;·&nbsp; إِسْلَام' % (s + T["beats"]["aman"]))
            + "</div>"
            + A("kwpnote", "rise", s + 9.6, b, .8, inner="Related to peace. But not what the word <em>means</em>.")
            + "</div>")


shot("k01_hook", 0, T["starts"][3], lambda a, b: kw_peace(a, b))


def kw_sources(a, b):
    def box(t, title, ur, sub):
        return (A("srcbox", "rise", t, b, .8,
                  inner=A("pbd", "border", t, b, 1.0, inner=BORDER)
                  + f'<div class="srct">{e(title)}</div><div class="srcu">{e(ur)}</div><div class="srcs">{e(sub)}</div>'))
    s = OFF["k01_hook"]
    return ('<div class="srcs2">'
            + A("srchead", "rise", a + .1, b, .7, inner="Asking the sources")
            + '<div class="srcrow">'
            + box(s + 13.3, "The Quran", "قرآن", "Arabic text · verified translations")
            + A("srcand", "pop", s + 13.9, b, .5, inner="&amp;")
            + box(s + 14.4, "Authentic Hadith", "صحیح احادیث", "Sahih al-Bukhari · Sahih Muslim")
            + "</div></div>")


shot("k01_hook", T["starts"][3], T["end"] + .25, kw_sources)

# ---------------------------------------------------------------- k02 word
T = TIM["k02_word"]
ASLAMA = C.word(3, 83, "أَسْلَمَ")
SALAM = C.word(36, 58, "سَلَامٌ")


def root_intro(a, b):
    s = OFF["k02_word"]
    means = [("to submit", 5.0), ("to surrender", 6.6), ("to give yourself over completely", 8.1)]
    return ('<div class="rootint">'
            + head(a, b, "LANGUAGE NOTE", "The word Islām", "not a verse or a hadith")
            + A("bigar", "wipeR", s + 1.9, b, 1.3, inner=e(ASLAMA))
            + A("tr", "rise", s + 2.6, b, .8, inner="<b>aslama</b> &nbsp;·&nbsp; Arabic verb &nbsp;·&nbsp; as in Quran 3:83")
            + '<div class="means">' + "".join(A("mean", "pop", s + t, b, .55, tag="span", inner=e(m)) for m, t in means)
            + "</div></div>")


shot("k02_word", 0, T["starts"][2], root_intro)


def root_tree(a, b):
    s = OFF["k02_word"]
    bt = T["beats"]
    L = [("س", "sīn", 960, bt["sin"]), ("ل", "lām", 700, bt["lam"]), ("م", "mīm", 440, bt["mim"])]
    lines = (f'<path d="M700 175 L960 262"/><path d="M700 175 L700 262"/><path d="M700 175 L440 262"/>')
    lines2 = '<path d="M700 452 C700 490 470 470 470 512"/><path d="M700 452 C700 490 930 470 930 512"/>'
    out = ('<div class="tree">'
           + A("tword", "wipeR", a + .2, b, 1.0, inner=e(ASLAMA) + '<small>aslama · to submit</small>')
           + A("tsvg", "draw", s + bt["sin"] - .5, b, 1.0,
               inner=f'<svg viewBox="0 0 1400 700">{lines}</svg>')
           + A("tsvg", "draw", s + bt["salam"] - .4, b, 1.2,
               inner=f'<svg viewBox="0 0 1400 700">{lines2}</svg>'))
    for ch, name, x, t in L:
        out += A("tl", "pop", s + t, b, .5, inner=f'<span>{ch}</span><small>{name}</small>',
                 extra=f' style="left:{x - 85}px"')
    out += A("tb", "rise", s + bt["salam"], b, .7, inner=f'<span>{e(SALAM)}</span><b>salām</b><small>peace · Quran 36:58</small>',
             extra=' style="left:300px"')
    out += A("tb", "rise", s + bt["salama"], b, .7, inner='<span>سَلَامَة</span><b>salāmah</b><small>safety · Arabic lexicon</small>',
             extra=' style="left:760px"')
    out += A("tcap", "fade", a + .4, b, .8, inner="LANGUAGE NOTE · ARABIC ROOT S-L-M")
    return out + "</div>"


shot("k02_word", T["starts"][2], T["starts"][4], root_tree)


def honest(a, b):
    s = OFF["k02_word"]
    bt = T["beats"]
    return ('<div class="honest">'
            + head(a, b, "LANGUAGE NOTE", "The honest answer")
            + A("hl1", "rise", s + 24.3, b, .8,
                inner=f'Islam does <span class="neg" data-hl="{s + bt["notpeace"]:.3f}">not</span> simply mean “peace”.')
            + A("hu", "wipeR", s + 24.7, b, 1.0, inner=e("اسلام کا مطلب محض ”امن“ نہیں۔"))
            + A("hl2", "rise", s + bt["submission"] - .3, b, .8,
                inner=f'It means <span class="hw" data-hl="{s + bt["submission"]:.3f}">submission to God</span>.')
            + A("hu", "wipeR", s + bt["submission"], b, 1.0, inner=e("اس کا مطلب ہے اللہ کے آگے سرِ تسلیم خم کرنا۔"))
            + A("hl3", "rise", s + 29.4, b, .8, inner="It shares a root with <em class='tl2'>peace</em> and <em class='tl2'>safety</em>.")
            + "</div>")


shot("k02_word", T["starts"][4], T["end"] + .2, honest)

# --------------------------------------------------------------- k03 quran
T = TIM["k03_quran"]
verse_shot("k03_quran", "Q_2_131", 0, T["starts"][3], T["starts"][2], T["starts"][3] - .4,
           his=[(C.word(2, 131, "أَسْلِمْ"), T["beats"]["aslim"]), (C.word(2, 131, "أَسْلَمْتُ"), T["beats"]["aslamtu"])])
P1, P2 = C.CARDS["NOTE_TWO"]["parts"][0][0], C.CARDS["NOTE_TWO"]["parts"][1][0]
verse_shot("k03_quran", "Q_2_112", T["starts"][3], T["starts"][5], T["starts"][4], T["starts"][5] - .4,
           his=[(P1, T["beats"]["part1"]), (P2, T["beats"]["part2"])])


def two(a, b):
    s = OFF["k03_quran"]
    c = C.CARDS["NOTE_TWO"]
    cells = ""
    for i, ((ar, en, ur), t) in enumerate(zip(c["parts"], [T["beats"]["two1"], T["beats"]["two2"]]), 1):
        cells += A("tcell", "rise", s + t - .25, b, .8,
                   inner=A("pbd", "border", s + t - .25, b, 1.0, inner=BORDER)
                   + f'<div class="n">{i}</div><div class="a">{e(ar)}</div><div class="e">{e(en)}</div><div class="u">{e(ur)}</div>')
        if i == 1:
            cells += A("tplus", "pop", s + T["beats"]["two2"] - .5, b, .5, inner="+")
    return ('<div class="twowrap">' + head(a, b, c["badge"], "Two parts in one verse", "Quran 2:112")
            + f'<div class="tworow">{cells}</div>'
            + A("foot", "rise", s + T["end"] - .9, b, .7, inner=e(c["foot"])) + "</div>")


shot("k03_quran", T["starts"][5], T["end"] + .25, two)

# ---------------------------------------------------------------- k04 name
T = TIM["k04_name"]
verse_shot("k04_name", "Q_3_19", 0, T["starts"][1], 2.3, T["starts"][1] - .4,
           his=[(C.word(3, 19, "الْإِسْلَامُ"), 5.2)])
verse_shot("k04_name", "Q_5_3", T["starts"][1], T["starts"][4], T["starts"][2], T["starts"][4] - .5,
           his=[(C.word(5, 3, "الْإِسْلَامَ"), T["starts"][3] + 1.6)])
verse_shot("k04_name", "Q_10_72", T["starts"][4], T["end"] + .25, T["starts"][4] + 1.6, T["end"] - 2.4,
           his=[(C.word(10, 72, "الْمُسْلِمِينَ"), T["end"] - 4.2)])

# --------------------------------------------------------------- k05 jibril
T = TIM["k05_jibril"]
kw_shot("k05_jibril", 0, T["starts"][1], "IN PRACTICE", "", "The Hadith of Jibril  ·  Sahih Muslim 8")


def m8_scene(a, b):
    s = OFF["k05_jibril"]
    c = C.CARDS["H_M8_SCENE"]
    times = [4.4, 5.6, 6.6, 7.6]
    rows = "".join(A("frow", "left", s + t, b, .7, inner=f'<span>{e(k)}</span><b>{e(v)}</b>')
                   for (k, v), t in zip(c["facts"], times))
    return panel(a, b, head(a, b, c["badge"], c["kicker"], "the source") + f'<div class="facts2">{rows}</div>'
                 + A("foot sm", "rise", s + 9.2, b, .8, inner=e(c["foot"])), w=1300)


shot("k05_jibril", T["starts"][1], T["starts"][2], m8_scene)

Q_AR = C.ha("muslim", 8, "يَا مُحَمَّدُ", "عَنِ الإِسْلاَمِ")
Q_UR = C.hu("muslim", 8, "اے محمد", "بتائیے")
ANS_AR = C.ha("muslim", 8, "الإِسْلاَمُ أَنْ تَشْهَدَ", "سَبِيلاً")
assert Q_AR in C.CARDS["H_M8"]["ar"] and ANS_AR in C.CARDS["H_M8"]["ar"] and Q_UR in C.CARDS["H_M8"]["ur"]


def m8_q(a, b):
    s = OFF["k05_jibril"]
    body = (head(a, b, "HADITH", "The question", "Sahih Muslim 8 · Sahih")
            + A("ar h big", "wipeR", a + .3, b, 1.3, inner=e(Q_AR))
            + rule(a + .8, b)
            + A("ur", "wipeR", a + .5, b, T["starts"][3] - T["starts"][2] - .6, inner=e(Q_UR))
            + A("en", "rise", a + 1.4, b, .8, inner="“O Muhammad, tell me about Islam.”")
            + A("credit", "fade", a + 1.6, b, 1, inner=e(C.HADITH_CREDIT)))
    return panel(a, b, body, w=1400)


shot("k05_jibril", T["starts"][2], T["starts"][3], m8_q)

ICONS = {
    "shahada": '<path d="M18 22h64a8 8 0 0 1 8 8v32a8 8 0 0 1-8 8H46l-15 13V70H18a8 8 0 0 1-8-8V30a8 8 0 0 1 8-8z"/><path d="M28 40h44M28 52h30"/>',
    "salah": '<path d="M14 90H86"/><path d="M24 90V48Q24 18 50 10Q76 18 76 48V90"/><path d="M36 90V54Q36 32 50 26Q64 32 64 54V90"/>',
    "zakah": '<ellipse cx="50" cy="74" rx="26" ry="8"/><path d="M24 74v8a26 8 0 0 0 52 0v-8"/><ellipse cx="50" cy="56" rx="26" ry="8"/><path d="M24 56v8M76 56v8"/><ellipse cx="50" cy="38" rx="26" ry="8"/><path d="M24 38v8M76 38v8"/><path d="M50 8v14M43 15l7-7 7 7"/>',
    "sawm": '<path d="M60 14A36 36 0 1 0 86 72A28 28 0 1 1 60 14Z"/><path d="M78 24l3 7 7 3-7 3-3 7-3-7-7-3 7-3z"/>',
    "hajj": '<path d="M50 14L86 30V70L50 88L14 70V30Z"/><path d="M14 30L50 46L86 30M50 46V88"/><path d="M14 40L50 56L86 40"/>',
}


def pillars(a, b):
    s = OFF["k05_jibril"]
    c = C.CARDS["NOTE_FIVE"]
    bt = T["beats"]
    keys = ["shahada", "salah", "zakah", "sawm", "hajj"]
    tiles = ""
    for i, ((en, tr, ur), k) in enumerate(zip(c["items"], keys), 1):
        t = s + bt[k] - .15
        pulse = f' data-hl="{s + bt["hajj_word"]:.3f}"' if k == "hajj" else ""
        tiles += A("tile", "rise", t, b, .7,
                   inner=A("pbd", "border", t, b, .9, inner=BORDER)
                   + A("ico", "draw", t + .05, b, 1.1, inner=f'<svg viewBox="0 0 100 100">{ICONS[k]}</svg>')
                   + f'<div class="n">{i}</div><div class="e"{pulse}>{e(en)}</div><div class="t">{e(tr)}</div>'
                     f'<div class="u">{e(ur)}</div>')
    return ('<div class="five2">'
            + head(a, b, "HADITH", "The answer", "Sahih Muslim 8 · Sahih")
            + A("ar h ans", "wipeR", s + T["starts"][4], b, T["starts"][6] + 3.6 - T["starts"][4], inner=e(ANS_AR))
            + A("fivecap", "fade", a + .5, b, .8, inner="THE PRACTICAL SHAPE OF ISLAM")
            + f'<div class="tiles">{tiles}</div></div>')


shot("k05_jibril", T["starts"][3], T["starts"][7], pillars)
JIB = ar_sub(C.CARDS["H_M8_END"]["ar"], "جبريل")


def m8_end(a, b):
    s = OFF["k05_jibril"]
    c = C.CARDS["H_M8_END"]
    ar = hl(c["ar"], JIB, s + T["beats"]["jibril"])
    body = (head(a, b, "HADITH", "Who was the questioner?", "Sahih Muslim 8 · Sahih")
            + A("ar h big", "wipeR", a + .3, b, 1.4, inner="… " + ar)
            + rule(a + .8, b)
            + A("ur", "wipeR", s + T["starts"][8], b, T["end"] - T["starts"][8] - .5, inner=e(c["ur"]))
            + A("en", "rise", s + T["starts"][8] + .5, b, .8, inner=e(c["en"]))
            + A("credit", "fade", a + 1.6, b, 1, inner=e(C.HADITH_CREDIT)))
    chip = C.CARDS["H_B50_REF"]
    lower = A("lower", "left", s + T["starts"][8] + .8, b, .8,
              inner=f'<b>ALSO NARRATED</b><span>Sahih al-Bukhari 50 · narrated by Abu Hurayrah · '
                    f'the wording differs; this video quotes Muslim 8</span>')
    return panel(a, b, body, w=1400) + lower


shot("k05_jibril", T["starts"][7], T["end"] + .25, m8_end)

# --------------------------------------------------------------- k06 safety
T = TIM["k06_safety"]
kw_shot("k06_safety", 0, 3.4, "SAFE FROM YOU", "مُسْلِم · سَلِمَ", "Sahih al-Bukhari 10  ·  Sahih Muslim 41")
B10 = C.CARDS["H_B10"]
TONGUE, HAND = ar_sub(B10["ar"], "لسانه"), ar_sub(B10["ar"], "ويده")


def b10(a, b):
    s = OFF["k06_safety"]
    ar = e(B10["ar"])
    for needle, tt in [(TONGUE, T["beats"]["tongue"]), (HAND, T["beats"]["hand"])]:
        ar = ar.replace(e(needle), f'<span class="hw" data-hl="{s + tt:.3f}">{e(needle)}</span>', 1)
    body = (head(a, b, "HADITH", "The Muslim and safety", "al-Bukhari 10 · Muslim 41 · Sahih")
            + A("ar h big", "wipeR", a + .3, b, 1.4, inner=ar)
            + rule(a + .8, b)
            + A("ur", "wipeR", s + T["starts"][1], b, T["starts"][2] - T["starts"][1] - .5, inner=e(B10["ur"]))
            + A("en", "rise", a + 1.8, b, .8, inner=e(B10["en"]))
            + A("credit", "fade", a + 1.6, b, 1, inner=e(B10["credit"])))
    return panel(a, b, body, w=1400)


shot("k06_safety", 3.4, T["starts"][2], b10)
W_MUSLIM, W_SALIMA = B10["ar"].split()[0], B10["ar"].split()[2]


def root2(a, b):
    s = OFF["k06_safety"]
    bt = T["beats"]
    return ('<div class="pair2">' + head(a, b, "LANGUAGE NOTE", "Listen to the root", "s-l-m")
            + '<div class="prow">'
            + A("pw2", "rise", s + bt["muslim"] - .2, b, .8,
                inner=f'<span class="hw" data-hl="{s + bt["muslim"]:.3f}">{e(W_MUSLIM)}</span><b>al-muslim</b><small>the one who submits</small>')
            + A("pdot", "pop", s + bt["salima"] - .4, b, .5, inner="·")
            + A("pw2", "rise", s + bt["salima"] - .2, b, .8,
                inner=f'<span class="hw tq" data-hl="{s + bt["salima"]:.3f}">{e(W_SALIMA)}</span><b>salima</b><small>are safe</small>')
            + "</div>"
            + A("foot", "rise", s + 18.6, b, .8, inner="Same root: the one who submits is the one others are safe from.")
            + A("credit", "fade", s + 18.9, b, 1, inner="Words as they occur in Sahih al-Bukhari 10"))


shot("k06_safety", T["starts"][2], T["starts"][3], lambda a, b: root2(a, b) + "</div>")


def ripple(a, b):
    s = OFF["k06_safety"]
    t2 = s + T["starts"][4]
    dots = ""
    import math
    for i in range(16):
        ang = i / 16 * 2 * math.pi + .2
        r = 250 + (i % 3) * 70
        x, y = 700 + math.cos(ang) * r * 1.35, 330 + math.sin(ang) * r * .72
        dots += A("pdot2", "pop", t2 + .3 + (i * 7 % 16) * .12, b, .5, extra=f' style="left:{x - 9:.0f}px;top:{y - 9:.0f}px"')
    rings = "".join(A("ring", "ring", t2 + k * 1.1, b, 3.3, extra=' data-loop="3.3"') for k in range(3))
    return ('<div class="rip">' + rings + dots
            + A("you", "pop", a + .3, b, .6, inner="YOU")
            + A("upline", "growY", a + .9, b, 1.2)
            + A("uplab", "rise", a + 1.6, b, .8, inner="SUBMISSION TO ALLAH")
            + A("riplab", "rise", t2 + .6, b, .9, inner="… and it shows in how <em class='tl2'>safe</em> people are from you")
            + "</div>")


shot("k06_safety", T["starts"][3], T["end"] + .25, ripple)

# ---------------------------------------------------------------- k07 close
T = TIM["k07_close"]


def summary(a, b):
    s = OFF["k07_close"]
    items = C.CARDS["SUM_4"]["items"]
    times = [.5, 4.2, T["beats"]["five"] - .2, 12.6]
    rows = "".join(A("sumr", "left", s + t, b, .8,
                     inner=f'<div class="n">{i}</div><div><div class="e">{e(x)}</div><div class="r">{e(r)}</div></div>')
                   for i, ((x, r), t) in enumerate(zip(items, times), 1))
    return panel(a, b, head(a, b, "SUMMARY", "So, what is Islam?") + rows, w=1480)


shot("k07_close", 0, T["starts"][2], summary)


def endq(a, b):
    c = C.CARDS["END_Q"]
    (l1, u1), (l2, u2) = c["lines"]
    return ('<div class="honest">' + head(a, b, c["badge"], c["kicker"])
            + A("hl1", "rise", a + .3, b, .8, inner=l1) + A("hu", "wipeR", a + .7, b, 1.0, inner=e(u1))
            + A("hl2 big", "rise", a + 2.1, b, .9, inner=l2) + A("hu", "wipeR", a + 2.5, b, 1.0, inner=e(u2)) + "</div>")


shot("k07_close", T["starts"][2], T["starts"][3], endq)


def endnext(a, b):
    s = OFF["k07_close"]
    c = C.CARDS["END_NEXT"]
    letters = "".join(f'<span>{"&nbsp;" if ch == " " else e(ch)}</span>' for ch in c["title"])
    return ('<div class="nx">' + A("badge", "pop", a + .2, b, .5, tag="span", inner=e(c["badge"]))
            + A("nxt", "letters", s + T["beats"]["who"] - 1.2, b, .5, inner=letters, extra=' data-st="0.05"')
            + A("nxs", "rise", s + T["beats"]["who"] - .2, b, .8, inner=e(c["sub"]).upper())
            + A("nxu", "wipeR", s + T["beats"]["who"] + .2, b, 1.0, inner=e(c["ur"])) + "</div>")


shot("k07_close", T["starts"][3], T["starts"][4], endnext)


def endlogo(a, b):
    c = C.CARDS["END_LOGO"]
    return ('<div class="endl">'
            + A("elogo", "scale", a + .2, b, 1.2, inner=f'<img src="file://{LOGO}">')
            + A("ering", "draw", a + .1, b, 1.6, inner='<svg viewBox="0 0 300 300"><circle cx="150" cy="150" r="140"/></svg>')
            + A("ename", "letters", a + .8, b, .5, inner="".join(f"<span>{'&nbsp;' if ch == ' ' else ch}</span>" for ch in "DIVINE PATH"),
                extra=' data-st="0.05"')
            + A("el2", "rise", a + 1.6, b, .8, inner=e(c["line2"]))
            + A("elu", "wipeR", a + 2.0, b, 1.0, inner=e(c["ur"]))
            + A("el1", "fade", a + 2.8, b, 1.0, inner=e(c["line1"])) + "</div>")


shot("k07_close", T["starts"][4], T["end"] + END_HOLD + 1, endlogo)


# ---------------------------------------------------------------- title sting
def title(a, b):
    c = C.CARDS["TITLE"]
    letters = "".join(f'<span>{"&nbsp;" if ch == " " else e(ch)}</span>' for ch in c["title"].upper())
    return ('<div class="ttl">'
            + A("tlogo", "scale", a + .05, b, .9, inner=f'<img src="file://{LOGO}">')
            + A("tring", "draw", a, b, 1.3, inner='<svg viewBox="0 0 300 300"><circle cx="150" cy="150" r="140"/></svg>')
            + A("tep", "fade", a + .45, b, .7, inner=e(c["ep"]))
            + A("tt", "letters", a + .55, b, .45, inner=letters, extra=' data-st="0.04"')
            + A("tu", "wipeR", a + 1.2, b, .9, inner=e(c["ur"]))
            + A("ts", "rise", a + 1.5, b, .8, inner=e(c["sub"]))
            + "</div>")


SHOTS.append((TITLE_AT, TITLE_AT + TITLE_LEN, title(TITLE_AT, TITLE_AT + TITLE_LEN), "title"))

# ---------------------------------------------------------------- captions
GOLD = {"islam", "islām", "allah", "submission", "submit", "submits", "submitted", "surrender", "aslama", "god",
        "muslim", "muslims", "religion", "him"}
TEAL = {"peace", "safe", "safety", "salām", "salāmah", "salima", "sīn", "lām", "mīm"}
SKY = {"quran", "hadith", "sahih", "bukhari", "al-bukhari", "surah", "al-baqarah", "chapter", "verse", "sources"}
CORAL = {"prayer", "zakah", "fast", "ramadan", "pilgrimage", "testify", "ibrahim", "abraham", "nuh", "noah",
         "jibril", "muhammad", "‘umar", "prophet", "five", "practice"}


def wclass(w):
    k = re.sub(r"[^\w‘’\-āīūḥṣ]", "", w.lower()).strip("’‘") if w else ""
    k2 = w.lower().strip("“”\"',.:;?!()")
    for key in (k, k2):
        if key in TEAL:
            return "c-teal"
        if key in GOLD:
            return "c-gold"
        if key in SKY:
            return "c-sky"
        if key in CORAL:
            return "c-coral"
    return ""


def chunks(text, maxc=44):
    words = text.split()
    out, cur = [], []
    for w in words:
        if cur and len(" ".join(cur + [w])) > maxc:
            # break at the last punctuation inside cur if it leaves a reasonable chunk
            cut = None
            for j in range(len(cur) - 1, 0, -1):
                if re.search(r"[,.;:?!”]$", cur[j - 1]) and len(" ".join(cur[:j])) >= 14:
                    cut = j
                    break
            if cut:
                out.append(cur[:cut]); cur = cur[cut:]
            else:
                out.append(cur); cur = []
        cur.append(w)
        if re.search(r"[.;?!]”?$", w) and len(" ".join(cur)) >= 18:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    # avoid a tiny last chunk
    if len(out) > 1 and len(" ".join(out[-1])) < 10:
        last = out.pop(); out[-1] += last
    return out


CAPS = []
for k in ORDER:
    sc, tm = SC[k], TIM[k]
    starts = tm["starts"] + [tm["end"]]
    for i, cue in enumerate(sc["cues"]):
        a, b = OFF[k] + starts[i], OFF[k] + starts[i + 1] - .12
        chs = chunks(cue["en"])
        tot = sum(len(" ".join(c)) + 6 for c in chs)
        t = a
        for ch in chs:
            d = (b - a) * (len(" ".join(ch)) + 6) / tot
            wl = sum(len(w) + 2 for w in ch)
            ws, tw = [], t
            for w in ch:
                ws.append([w, round(tw, 3), wclass(w)])
                tw += d * (len(w) + 2) / wl
            CAPS.append({"a": round(t, 3), "b": round(t + d, 3), "w": ws})
            t += d

# ---------------------------------------------------------------- scenes, chapters
SCN = []
for i, k in enumerate(ORDER):
    a = OFF[k] - (LEAD if i == 0 else GAP / 2 + .2)
    b = (OFF[ORDER[i + 1]] - GAP / 2 + .2) if i + 1 < len(ORDER) else TOTAL + 1
    if k == "k01_hook":
        b = TITLE_AT + TITLE_LEN - .3
    SCN.append({"id": k, "env": ENV[k], "a": round(a, 3), "b": round(b, 3), "ch": CHAPTERS.get(k, "")})
# the title sting sits on its own environment
SCN.insert(1, {"id": "title", "env": "geo", "a": round(TITLE_AT - .4, 3), "b": round(OFF["k02_word"] - GAP / 2 + .2, 3), "ch": ""})
SCN[2]["a"] = round(OFF["k02_word"] - .5, 3)
TRANS = [round(s["a"], 3) for s in SCN[1:]]


def build():
    os.makedirs(OUT, exist_ok=True)
    tpl = open(os.path.join(HERE, "motion_page.html")).read()
    shots = "\n".join(f'<div class="shot {cls}" data-in="{a:.3f}" data-out="{b:.3f}" data-a="shot">{inner}</div>'
                      for a, b, inner, cls in SHOTS)
    data = {"total": round(TOTAL, 3), "fps": FPS, "scenes": SCN, "caps": CAPS, "trans": TRANS,
            "title": [round(TITLE_AT, 3), TITLE_LEN]}
    page = (tpl.replace("%FONTS%", FONTS).replace("%LOGO%", LOGO).replace("%SHOTS%", shots)
            .replace("%DATA%", json.dumps(data, ensure_ascii=False)))
    open(os.path.join(OUT, "index.html"), "w").write(page)
    json.dump({"offsets": OFF, "title_at": TITLE_AT, "title_len": TITLE_LEN, "total": TOTAL, "trans": TRANS,
               "shots": [[round(a, 3), round(b, 3), cls] for a, b, _, cls in SHOTS]},
              open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
    print("total", round(TOTAL, 2), "s  shots", len(SHOTS), "captions", len(CAPS))
    print("offsets", {k: round(v, 2) for k, v in OFF.items()}, "title", round(TITLE_AT, 2))


def srt(path):
    """Full-sentence English subtitles (one per narration cue) for the upload."""
    def ts(x):
        ms = int(round(x * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    out, n = [], 0
    for k in ORDER:
        st = TIM[k]["starts"] + [TIM[k]["end"]]
        for i, cue in enumerate(SC[k]["cues"]):
            n += 1
            out.append(f"{n}\n{ts(OFF[k] + st[i])} --> {ts(OFF[k] + st[i + 1] - .1)}\n{cue['en']}\n")
    open(path, "w").write("\n".join(out))


if __name__ == "__main__":
    build()
    srt(os.path.join(EP, "out/EP001-short-v2.en.srt"))
