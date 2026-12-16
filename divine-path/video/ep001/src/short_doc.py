"""Write ../SHORT-SCRIPT.md: the condensed script, line by line, with sources and on-screen cards."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import narration as N
from cards import CARDS
d = json.load(open(f"{HERE}/short.json"))
L = ["# EP001 short cut: script (Urdu narration, English captions)\n",
     "Voice: ElevenLabs “Bilal Urdu” (voice_id `Q71DSVQi691s5Msf2N0C`), model eleven_v4, one take per scene.",
     "Lines marked **NEW** were written for this cut (bridging/summary wording, no religious text); every other",
     "line is reused from the approved long script (`narration.py`). Quoted Quran/Hadith Urdu comes verbatim",
     "from the Jalandhry translation / hadith-api editions; Arabic on cards from Tanzil / hadith-api.\n"]
for sc in d["scenes"]:
    L.append(f"## {sc['id']}  (background: {sc['bg']})\n")
    L.append("| # | English caption | Urdu narration (as spoken) | On screen |\n|---|---|---|---|")
    for i, c in enumerate(sc["cues"]):
        scr = [x for x in (c.get("kw"), c.get("card"), c.get("chip")) if x]
        refs = []
        for x in scr:
            cd = CARDS.get(x, {})
            refs.append(x + (f" ({cd['ref']})" if cd.get("ref") else ""))
        en = c["en"].replace("|", "/"); ur = N.tts_line(c).replace("|", "/")
        L.append(f"| {i+1} | {'**NEW** ' if c.get('new') else ''}{en} | {ur} | {', '.join(refs)} |")
    L.append("")
open(f"{os.path.dirname(HERE)}/SHORT-SCRIPT.md", "w").write("\n".join(L))
print("ok")
