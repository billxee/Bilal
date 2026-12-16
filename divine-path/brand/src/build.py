#!/usr/bin/env python3
"""Generate Divine Path brand SVGs. Run: python3 build.py (writes ../svg/)."""
import base64, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "svg"); os.makedirs(OUT, exist_ok=True)
GREEN, GREEN2, GOLD, GOLD2, PARCH = "#0E2A22", "#163B30", "#C9A24A", "#E4C978", "#F3EBDD"

def font(name, fam, weight):
    b = base64.b64encode(open(os.path.join(HERE, "..", "fonts", name), "rb").read()).decode()
    return f"@font-face{{font-family:'{fam}';font-weight:{weight};src:url(data:font/ttf;base64,{b}) format('truetype');}}"
FONTS = (font("Cinzel-SemiBold.ttf", "Cinzel", 600) + font("Inter-Regular.ttf", "Inter", 400)
         + font("Inter-Medium.ttf", "Inter", 500))

def star(cx, cy, r, inner=0.76):
    """8-point star polygon (two overlapping squares outline)."""
    pts = []
    for i in range(16):
        a = math.pi / 8 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * inner
        pts.append(f"{cx + rr*math.cos(a):.2f},{cy + rr*math.sin(a):.2f}")
    return " ".join(pts)

def mark(gold=GOLD, road=PARCH, light=GOLD2):
    """The mark in a 200x200 box: a pointed arch (doorway) with a path
    rising through it toward a star of light. No figures, no text."""
    return f'''
  <g fill="none" stroke="{gold}" stroke-linejoin="round" stroke-linecap="round">
    <path d="M44 176 V98 C44 62 74 40 100 20 C126 40 156 62 156 98 V176" stroke-width="7"/>
    <path d="M58 176 V100 C58 72 80 54 100 38 C120 54 142 72 142 100 V176" stroke-width="2.2" opacity=".55"/>
    <line x1="30" y1="176" x2="170" y2="176" stroke-width="7"/>
  </g>
  <path d="M66 172 C80 152 98 142 95 124 C93 112 97 100 100 90 C103 100 107 112 110 124 C114 142 124 154 134 172 Z" fill="{road}"/>
  <path d="M100 168 C100 156 102 146 102.5 134 C102.8 126 101.5 118 100.8 110" stroke="{gold}" stroke-width="2.2" fill="none" stroke-dasharray="5 6" stroke-linecap="round" opacity=".85"/>
  <polygon points="{star(100, 64, 13)}" fill="{light}"/>'''

def pattern(pid, size, opacity):
    s = size
    return f'''<pattern id="{pid}" width="{s}" height="{s}" patternUnits="userSpaceOnUse">
      <polygon points="{star(s/2, s/2, s*0.42, 0.72)}" fill="none" stroke="{GOLD}" stroke-width="1.4" opacity="{opacity}"/>
      <polygon points="{star(0, 0, s*0.16, 0.72)}" fill="none" stroke="{GOLD}" stroke-width="1.2" opacity="{opacity}"/>
      <polygon points="{star(s, 0, s*0.16, 0.72)}" fill="none" stroke="{GOLD}" stroke-width="1.2" opacity="{opacity}"/>
      <polygon points="{star(0, s, s*0.16, 0.72)}" fill="none" stroke="{GOLD}" stroke-width="1.2" opacity="{opacity}"/>
      <polygon points="{star(s, s, s*0.16, 0.72)}" fill="none" stroke="{GOLD}" stroke-width="1.2" opacity="{opacity}"/>
    </pattern>'''

def svg(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<defs><style>{FONTS}</style>{defs}</defs>{body}</svg>')

def write(name, s):
    open(os.path.join(OUT, name), "w").write(s)

GLOW = f'''<radialGradient id="glow" cx="50%" cy="50%" r="50%">
  <stop offset="0" stop-color="{GOLD}" stop-opacity=".22"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
  <radialGradient id="bg" cx="50%" cy="42%" r="75%">
  <stop offset="0" stop-color="{GREEN2}"/><stop offset="1" stop-color="{GREEN}"/></radialGradient>'''

def wordmark(x, y, size, color=PARCH, anchor="start", spacing=0.08):
    return (f'<text x="{x}" y="{y}" font-family="Cinzel" font-weight="600" font-size="{size}" '
            f'letter-spacing="{size*spacing:.1f}" fill="{color}" text-anchor="{anchor}">DIVINE PATH</text>')

def tag(x, y, size, text, color=GOLD, anchor="start", spacing=0.22, weight=500):
    return (f'<text x="{x}" y="{y}" font-family="Inter" font-weight="{weight}" font-size="{size}" '
            f'letter-spacing="{size*spacing:.1f}" fill="{color}" text-anchor="{anchor}">{text}</text>')

# 1. Mark only, transparent (gold + parchment): for overlays / watermark
write("logo-mark.svg", svg(200, 200, mark()))
# 2. Mark on round green tile: YouTube / Facebook profile picture (800x800)
write("profile-800.svg", svg(800, 800,
    f'<rect width="800" height="800" fill="url(#bg)"/>'
    f'<rect width="800" height="800" fill="url(#pat)"/>'
    f'<circle cx="400" cy="400" r="300" fill="url(#glow)"/>'
    f'<g transform="translate(160 150) scale(2.4)">{mark()}</g>',
    GLOW + pattern("pat", 100, .07)))
# 3. Horizontal logo (mark + wordmark + tagline), on dark
def horizontal(bg=True, text=PARCH):
    b = f'<rect width="1600" height="480" fill="{GREEN}"/>' if bg else ""
    return svg(1600, 480, b +
        f'<g transform="translate(70 40) scale(2)">{mark()}</g>'
        + wordmark(530, 250, 118, text)
        + f'<line x1="536" y1="300" x2="1405" y2="305" stroke="{GOLD}" stroke-width="2" opacity=".6"/>'
        + tag(536, 360, 38, "QURAN · AUTHENTIC HADITH"))
write("logo-horizontal-dark.svg", horizontal())
write("logo-horizontal-transparent.svg", horizontal(bg=False))
# 4. Light version for print / light backgrounds
write("logo-horizontal-light.svg", svg(1600, 480,
    f'<rect width="1600" height="480" fill="{PARCH}"/>'
    f'<g transform="translate(70 40) scale(2)">{mark(gold="#A8852F", road=GREEN, light="#A8852F")}</g>'
    + wordmark(530, 250, 118, GREEN)
    + f'<line x1="536" y1="300" x2="1405" y2="305" stroke="#A8852F" stroke-width="2" opacity=".6"/>'
    + tag(536, 360, 38, "QURAN · AUTHENTIC HADITH", color="#8A6C22")))
# 5. Stacked logo (square, for video end cards / watermark)
write("logo-stacked.svg", svg(1000, 1000,
    f'<rect width="1000" height="1000" fill="url(#bg)"/>'
    f'<circle cx="500" cy="370" r="300" fill="url(#glow)"/>'
    f'<g transform="translate(300 150) scale(2)">{mark()}</g>'
    + wordmark(500, 680, 112, anchor="middle")
    + f'<line x1="250" y1="730" x2="750" y2="730" stroke="{GOLD}" stroke-width="2" opacity=".6"/>'
    + tag(500, 785, 30, "QURAN · AUTHENTIC HADITH", anchor="middle"), GLOW))

# 6. YouTube banner 2560x1440. Safe area for all devices: 1546x423 centred
#    (x 507-2053, y 508-931). Everything important stays inside it.
W, H = 2560, 1440
write("youtube-banner-2560x1440.svg", svg(W, H,
    f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
    f'<rect width="{W}" height="{H}" fill="url(#pat)"/>'
    f'<ellipse cx="1280" cy="720" rx="1000" ry="420" fill="url(#glow)"/>'
    f'<g transform="translate(530 545) scale(1.7)">{mark()}</g>'
    + wordmark(920, 712, 122)
    + f'<line x1="925" y1="757" x2="1930" y2="757" stroke="{GOLD}" stroke-width="2.5" opacity=".6"/>'
    + tag(925, 818, 33, "LEARN ISLAM FROM THE QURAN &amp; AUTHENTIC HADITH", spacing=0.1)
    + tag(925, 875, 31, "A new verified lesson every day", color=PARCH, spacing=0.03, weight=400),
    GLOW + pattern("pat", 160, .06)))
# Safe-area guide (not for upload)
write("youtube-banner-GUIDE.svg", open(os.path.join(OUT, "youtube-banner-2560x1440.svg")).read().replace("</svg>",
    '<rect x="507" y="508" width="1546" height="423" fill="none" stroke="#ff3b30" stroke-width="4" stroke-dasharray="20 12"/>'
    '<rect x="0" y="508" width="2560" height="423" fill="none" stroke="#0af" stroke-width="3" stroke-dasharray="10 10"/>'
    '<rect x="507" y="0" width="1546" height="1440" fill="none" stroke="#0f0" stroke-width="3" stroke-dasharray="10 10"/></svg>'))

# 7. Facebook cover 1640x624 (2x of 820x312 desktop). Mobile shows roughly the
#    centre 1110px width; the profile picture covers the lower-left on desktop.
#    Content is centred and kept in the upper two-thirds.
W, H = 1640, 624
write("facebook-cover-1640x624.svg", svg(W, H,
    f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
    f'<rect width="{W}" height="{H}" fill="url(#pat)"/>'
    f'<ellipse cx="820" cy="280" rx="700" ry="300" fill="url(#glow)"/>'
    f'<g transform="translate(318 122) scale(1.2)">{mark()}</g>'
    + wordmark(585, 255, 92)
    + f'<line x1="589" y1="290" x2="1290" y2="290" stroke="{GOLD}" stroke-width="2" opacity=".6"/>'
    + tag(589, 333, 21.5, "LEARN ISLAM FROM THE QURAN &amp; AUTHENTIC HADITH", spacing=0.1)
    + tag(589, 372, 21, "A new verified lesson every day", color=PARCH, spacing=0.04, weight=400),
    GLOW + pattern("pat", 120, .06)))
write("facebook-cover-GUIDE.svg", open(os.path.join(OUT, "facebook-cover-1640x624.svg")).read().replace("</svg>",
    '<rect x="265" y="0" width="1110" height="624" fill="none" stroke="#0f0" stroke-width="3" stroke-dasharray="10 10"/>'
    '<rect x="32" y="400" width="340" height="340" rx="170" fill="#ff3b30" opacity=".35"/></svg>'))
print("ok")
