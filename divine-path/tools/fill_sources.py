#!/usr/bin/env python3
"""Fill Quran / Hadith placeholders in a Markdown draft with text taken
verbatim from the source datasets, so that no Arabic is typed by hand.

Placeholders:
  {{QA:2:131}}          Arabic (Tanzil "Quran Simple") of one verse
  {{QE:2:131}}          Saheeh International translation of one verse
  {{QX:5:3:<start>|<end>}}  Verbatim Arabic excerpt of one verse
  {{HX:muslim:8:<start>|<end>}}
                        Verbatim Arabic excerpt of a hadith, from the
                        first occurrence of <start> through <end>.
                        Hadith number = standard number (Bukhari: Fath
                        al-Bari; Muslim: Fu'ad 'Abd al-Baqi). The script
                        fails if the excerpt is not found, so a typo can
                        never reach the document.

Source files (download once, see README.md):
  fawazahmed0/quran-api   editions/ara-quransimple.json, eng-ummmuhammad.json
  fawazahmed0/hadith-api  editions/ara-bukhari.json, ara-muslim.json

Usage: fill_sources.py SRC_DIR draft.md > final.md
"""
import json, re, sys

src, draft = sys.argv[1], sys.argv[2]

def quran(name):
    d = json.load(open(f"{src}/{name}.json"))["quran"]
    return {(v["chapter"], v["verse"]): v["text"] for v in d}

QA = quran("ara-quransimple")
QE = quran("eng-ummmuhammad")
HAD = {}

def hadith(col, num):
    if col not in HAD:
        d = json.load(open(f"{src}/editions_ara-{col}.json"))["hadiths"]
        m = {}
        for h in d:
            base = str(h.get("arabicnumber", h["hadithnumber"])).split(".")[0]
            m.setdefault(base, []).append(h["text"])
        HAD[col] = m
    return " ".join(HAD[col][str(num)])

def strip(s):  # ignore harakat when matching, keep them in output
    return re.sub("[ً-ْٰ‏‎]", "", s)

def excerpt(col, num, start, end):
    text = hadith(col, num)
    # map stripped positions back to original positions
    keep = [i for i, c in enumerate(text) if strip(c)]
    plain = "".join(text[i] for i in keep)
    a = plain.find(strip(start))
    if a < 0:
        sys.exit(f"NOT FOUND in {col} {num}: {start}")
    b = plain.find(strip(end), a)
    if b < 0:
        sys.exit(f"NOT FOUND in {col} {num}: {end}")
    b += len(strip(end)) - 1
    stop = keep[b] + 1
    while stop < len(text) and not strip(text[stop]):  # keep trailing harakat
        stop += 1
    return text[keep[a]: stop].strip()

def verse_excerpt(c, v, start, end):
    text = QA[(c, v)]
    a = text.find(start)
    b = text.find(end, a)
    if a < 0 or b < 0:
        sys.exit(f"NOT FOUND in Q {c}:{v}: {start} ... {end}")
    return text[a: b + len(end)]

def sub(m):
    kind, rest = m.group(1), m.group(2)
    if kind == "QX":
        c, v, span = rest.split(":", 2)
        s, e = span.split("|")
        return verse_excerpt(int(c), int(v), s, e)
    if kind in ("QA", "QE"):
        c, v = map(int, rest.split(":"))
        t = (QA if kind == "QA" else QE)[(c, v)]
        return t
    col, num, span = rest.split(":", 2)
    s, e = span.split("|")
    return excerpt(col, num, s, e)

out = re.sub(r"\{\{(QA|QE|QX|HX):([^}]+)\}\}", sub, open(draft).read())
left = re.findall(r"\{\{[^}]+\}\}", out)
if left:
    sys.exit(f"Unfilled placeholders: {left}")
sys.stdout.write(out)
