#!/usr/bin/env python3
"""Reference sheet for EP001: every Quran / Hadith text shown on screen, with
the exact text the cards display (same objects as cards.py) and when it appears.
Writes ../out/EP001-reference-sheet.md and .html (print the HTML to PDF)."""
import html, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cards import CARDS, QURAN_CREDIT, HADITH_CREDIT, FONTS  # noqa: E402

EP = os.path.dirname(HERE)
TL = json.load(open(f"{EP}/render/timeline.json"))


def mmss(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


shown = {}
for sg in TL["segments"]:
    for cid, a, b, *_ in sg["layers"]:
        shown.setdefault(cid, []).append((sg["start"] + a, sg["start"] + b))

TEXT_CARDS = [k for k, c in CARDS.items() if c["type"] == "text"]
EXTRA_AR = {  # Arabic word forms shown on language-note cards, with where they were taken from
    "NOTE_ROOT": [(w, f"{tr}: {m} ({r})") for w, tr, m, r in CARDS["NOTE_ROOT"]["rows"]],
    "NOTE_ROOT_TREE": [(w, f"{tr}: {m} ({r})") for w, tr, m, r in CARDS["NOTE_ROOT_TREE"]["branches"]],
    "NOTE_TWO": [(a, f"{en} (Quran 2:112, excerpt)") for a, en, _ in CARDS["NOTE_TWO"]["parts"]],
    "NOTE_ROOT2": [(w, f"{tr}: {m} (Sahih al-Bukhari 10, excerpt)") for w, tr, m in CARDS["NOTE_ROOT2"]["pair"]],
}

md = ["# EP001 · What is Islam? — Arabic / Urdu / English reference sheet", "",
      "Every Quran and Hadith text that appears on screen, exactly as the cards show it. "
      "All Arabic and Urdu below was inserted by script from the source files (verbatim substrings; "
      "the build stops if a substring is not found). Nothing here was typed by hand, except where marked.", "",
      f"- Quran cards: {QURAN_CREDIT}.",
      f"- Hadith cards: {HADITH_CREDIT}.",
      "- Hadith numbering: al-Bukhari = Fath al-Bari numbering; Muslim = Fu'ad 'Abd al-Baqi numbering.",
      "- Grade: all hadith quoted are from Sahih al-Bukhari / Sahih Muslim (Sahih).",
      "- “(part)” = an excerpt of the verse; the on-screen reference carries the same “(part)” label.", ""]
rows = []
for k in TEXT_CARDS:
    c = CARDS[k]
    when = ", ".join(f"{mmss(a)}–{mmss(b)}" for a, b in shown.get(k, []))
    md += [f"## {c['ref']}", f"*Card `{k}` · on screen {when or '—'}*", "",
           "**Arabic**", "", f"> {c['ar']}", "", "**Urdu**", "", f"> {c['ur']}", "",
           "**English**", "", f"> {c['en']}", ""]
    rows.append(f"<section><h2>{html.escape(c['ref'])}</h2><p class=meta>Card {k} · on screen {when or '—'}</p>"
                f"<p class=ar>{html.escape(c['ar'])}</p><p class=ur>{html.escape(c['ur'])}</p>"
                f"<p class=en>{html.escape(c['en'])}</p></section>")
md += ["## Arabic word forms on the language-note cards", ""]
rows.append("<section><h2>Arabic word forms on the language-note cards</h2>")
for k, items in EXTRA_AR.items():
    for w, note in items:
        typed = " — **typed (not in the Quran/Hadith sources); proof-read**" if "lexicon" in note else ""
        md.append(f"- `{k}` · **{w}** — {note}{typed}")
        rows.append(f"<p><span class=w>{html.escape(w)}</span> {html.escape(note)}"
                    f"{' — <b>typed, proof-read</b>' if typed else ''} <span class=meta>({k})</span></p>")
rows.append("</section>")
md += ["", "## Sign-off", "",
       "- [ ] Arabic proof-reader: every Arabic line above checked against a printed mushaf / hadith edition",
       "- [ ] Urdu reader: card Urdu (published translations) and the narration Urdu (Divine Path translation)",
       "- [ ] Second reader: references, numbering and grades", ""]

os.makedirs(f"{EP}/out", exist_ok=True)
open(f"{EP}/out/EP001-reference-sheet.md", "w").write("\n".join(md))
css = f"""@font-face{{font-family:AmiriQ;src:url(file://{FONTS}/AmiriQuran-Regular.ttf)}}
@font-face{{font-family:Amiri;src:url(file://{FONTS}/Amiri-Regular.ttf)}}
@font-face{{font-family:Nastaliq;src:url(file://{FONTS}/NotoNastaliqUrdu-Regular.ttf)}}
@font-face{{font-family:Inter;src:url(file://{FONTS}/Inter-Regular.ttf)}}
body{{font-family:Inter;max-width:900px;margin:30px auto;color:#1b1b1b;font-size:14px}}
h1{{font-size:22px}}h2{{font-size:17px;color:#163B30;border-bottom:1px solid #C9A24A;padding-bottom:4px}}
section{{page-break-inside:avoid;margin-bottom:18px}}
.ar{{font-family:AmiriQ,Amiri;font-size:26px;direction:rtl;line-height:1.9}}
.ur{{font-family:Nastaliq;font-size:18px;direction:rtl;line-height:2.2}}
.w{{font-family:AmiriQ,Amiri;font-size:24px}}.meta{{color:#777;font-size:12px}}"""
intro = "".join(f"<p>{html.escape(l[2:] if l.startswith('- ') else l)}</p>" for l in md[2:9] if l)
open(f"{EP}/out/EP001-reference-sheet.html", "w").write(
    f"<!DOCTYPE html><html><head><meta charset=utf-8><style>{css}</style></head><body>"
    f"<h1>EP001 · What is Islam? — reference sheet</h1>{intro}{''.join(rows)}</body></html>")
print("ok")
