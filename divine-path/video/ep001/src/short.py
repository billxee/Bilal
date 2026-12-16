"""EP001 short cut (3-4 min, 16:9): condensed from the approved script in narration.py.

Most lines are reused verbatim from narration.SECTIONS (ref = (section, cue index)).
New bridging lines (marked NEW) are Divine Path wording; their Urdu needs native review.
Quoted Quran / Hadith Urdu always comes verbatim from the source files via Q_UR / H_UR.
Each scene = one TTS generation with the voice "Bilal Urdu".
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import narration as N  # noqa: E402

_S = {s["id"]: s["cues"] for s in N.SECTIONS}


def R(sec, i, **kw):
    c = dict(_S[sec][i]); c.pop("card", None); c.update(kw); return c


def NEW(en, ur, **kw):
    return dict(en=en, ur=ur, new=True, **kw)


# visual keys: bg = background image, card = card overlay (cards.py ids), kw = big kinetic word card
SCENES = [
 {"id": "k01_hook", "bg": "dawn_desert", "cues": [
   NEW("Does “Islam” really mean “peace”?", "کیا اسلام کا مطلب واقعی امن ہے؟", kw="KW_PEACE", kwhold=99),
   NEW("Many people would answer in one word: “peace.”", "بہت سے لوگ ایک ہی لفظ میں جواب دیں گے: امن۔"),
   R("s01_open", 2),
   NEW("So let’s ask the sources themselves: the Quran and authentic Hadith.",
       "تو آئیے، خود اصل ماخذ، یعنی قرآن اور صحیح احادیث سے پوچھتے ہیں۔", kw="KW_SOURCES", kwhold=99)]},
 {"id": "k02_word", "bg": "root_tree", "cues": [
   R("s02_word", 2, card="NOTE_ROOT"), R("s02_word", 3),
   R("s02_word", 6, card="NOTE_ROOT_TREE"), R("s02_word", 7),
   R("s02_word", 8, card="NOTE_HONEST")]},
 {"id": "k03_quran", "bg": "dawn_desert2", "cues": [
   R("s03_act", 1, card="Q_2_131"), R("s03_act", 2), R("s03_act", 3),
   R("s04_desc", 0, card="Q_2_112"), R("s04_desc", 2),
   R("s04_desc", 4, card="NOTE_TWO")]},
 {"id": "k04_name", "bg": "sky_stars", "cues": [
   R("s05_name", 1, card="Q_3_19"),
   R("s05_name", 2, card="Q_5_3"), R("s05_name", 3), R("s05_name", 4),
   R("s05_name", 9, card="Q_10_72")]},
 {"id": "k05_jibril", "bg": "courtyard_light", "cues": [
   R("s06_jibril", 0, kw="KW_PRACTICE"), 
   NEW("In Sahih Muslim, hadith eight, ‘Umar describes a stranger who sat before the Prophet ﷺ and asked:",
       "صحیح مسلم، حدیث نمبر آٹھ میں حضرت عمرؓ ایک اجنبی کا ذکر کرتے ہیں، جو نبی ﷺ کے سامنے آ کر بیٹھا اور پوچھا:", card="H_M8_SCENE"),
   R("s06_jibril", 7, card="H_M8"), R("s06_jibril", 8), R("s06_jibril", 9),
   R("s06_jibril", 10, card="NOTE_FIVE"), R("s06_jibril", 11),
   NEW("Afterwards, the Prophet ﷺ told ‘Umar who the questioner was:", "بعد میں نبی ﷺ نے حضرت عمرؓ کو بتایا کہ سوال کرنے والا کون تھا:", card="H_M8_END"),
   R("s06_jibril", 15, chip="H_B50_REF")]},
 {"id": "k06_safety", "bg": "hands_city", "cues": [
   R("s07_safety", 2, card="H_B10", kw="KW_SALAM"), R("s07_safety", 3),
   R("s07_safety", 5, card="NOTE_ROOT2"), R("s07_safety", 8), R("s07_safety", 9)]},
 {"id": "k07_close", "bg": "end", "cues": [
   NEW("So: Islam is submission to Allah, from the same family as peace and safety,",
       "تو اسلام اللہ کے آگے سرِ تسلیم خم کرنا ہے، ایک ایسا لفظ جو امن اور سلامتی کے خاندان سے ہے،", card="SUM_4"),
   NEW("lived out in five practical acts, and seen in how safe others are from you.",
       "جو پانچ عملی ارکان میں ڈھلتا ہے، اور اس بات میں نظر آتا ہے کہ دوسرے آپ سے کتنے محفوظ ہیں۔"),
   R("s09_close", 1, card="END_Q"), R("s09_close", 2, card="END_NEXT"),
   R("s09_close", 5, card="END_LOGO")]},
]


def tts_text(sc):
    return N.tts_text(sc)


if __name__ == "__main__":
    out = []
    tw = 0
    for sc in SCENES:
        t = tts_text(sc); w = len(t.split()); tw += w
        out.append({"id": sc["id"], "tts": t, "words": w, "chars": len(t)})
        print(sc["id"], w, "words", len(t), "chars")
    print("TOTAL words", tw, "≈", round(tw / 2.45), "s at the voice-test pace")
    json.dump({"scenes": SCENES, "tts": out}, open(f"{HERE}/short.json", "w"), ensure_ascii=False, indent=1)
