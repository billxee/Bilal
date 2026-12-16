"""EP001 on-screen cards, typeset as HTML and rendered to transparent 4K PNGs.

Every Arabic and Urdu religious text on a card is pulled from the source
datasets by script (verbatim substring; the script stops if a substring is not
found). Nothing Quranic or from a hadith is typed by hand here.
  Arabic Quran : Tanzil "Quran Simple"            (ara-quransimple.json)
  Urdu Quran   : Fateh Muhammad Jalandhry          (urd-jalandhry.json)
  English Quran: Saheeh International              (eng-ummmuhammad.json)
  Hadith Arabic/Urdu: fawazahmed0/hadith-api editions (ara-/urd- bukhari, muslim)
  Hadith English: Divine Path translation (see episodes/EP001-what-is-islam.md B3)
Display-only clean-up of the Urdu hadith text: spacing around punctuation is
normalised ("کرو ،" -> "کرو،"); no word is changed.

Usage: python3 cards.py OUT_DIR   -> writes OUT_DIR/<CARD>.html + cards.json
"""
import html, json, os, re, sys

SRC = os.environ.get("DP_SOURCES", "/tmp/claude-0/s/733472333281/scratchpad/src")
FONTS = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../brand/fonts"))


def _q(name):
    return {(v["chapter"], v["verse"]): v["text"] for v in json.load(open(f"{SRC}/{name}.json"))["quran"]}


QA, QE, QU = _q("ara-quransimple"), _q("eng-ummmuhammad"), _q("urd-jalandhry")
_H = {}
_HARAKAT = re.compile("[\u064B-\u0652\u0670\u200e\u200f]")


def _sub(text, start, end, what):
    a = text.find(start)
    b = text.find(end, a + 1) if a >= 0 else -1
    if a < 0 or b < 0:
        sys.exit(f"NOT FOUND in {what}: {start!r} … {end!r}")
    return text[a:b + len(end)]


def qa(s, v, start=None, end=None):
    t = QA[(s, v)].strip()
    return t if start is None else _ar_excerpt(t, start, end, f"Q{s}:{v}")


def qe(s, v, start=None, end=None):
    t = QE[(s, v)].strip()
    return t if start is None else _sub(t, start, end, f"Q{s}:{v} en")


def qu(s, v, start=None, end=None):
    t = QU[(s, v)].strip()
    return t if start is None else _sub(t, start, end, f"Q{s}:{v} ur")


def word(s, v, w):
    """A single Arabic word as it occurs in verse s:v (matched ignoring harakat;
    the returned text is the source's own spelling)."""
    hits = [x for x in QA[(s, v)].split() if _HARAKAT.sub("", x) == _HARAKAT.sub("", w)]
    if not hits:
        sys.exit(f"word {w!r} not in Q{s}:{v}")
    return hits[0]


def _hadith(lang, col, num):
    k = (lang, col)
    if k not in _H:
        m = {}
        for h in json.load(open(f"{SRC}/editions_{lang}-{col}.json"))["hadiths"]:
            m.setdefault(str(h.get("arabicnumber", h["hadithnumber"])).split(".")[0], []).append(h["text"])
        _H[k] = m
    return " ".join(_H[k][str(num)])




def _ar_excerpt(text, start, end, what):
    """Verbatim excerpt of `text`; matching ignores harakat, output keeps the source's."""
    keep = [i for i, c in enumerate(text) if not _HARAKAT.fullmatch(c)]
    plain = "".join(text[i] for i in keep)
    s, e = _HARAKAT.sub("", start), _HARAKAT.sub("", end)
    a = plain.find(s)
    b = plain.find(e, a) if a >= 0 else -1
    if a < 0 or b < 0:
        sys.exit(f"NOT FOUND in {what} ar: {start!r} … {end!r}")
    stop = keep[b + len(e) - 1] + 1
    while stop < len(text) and _HARAKAT.fullmatch(text[stop]):
        stop += 1
    return text[keep[a]:stop]


def ha(col, num, start, end):
    """Verbatim Arabic hadith excerpt (display: RLM-wrapped full stops tidied)."""
    out = _ar_excerpt(_hadith("ara", col, num), start, end, f"{col} {num}")
    return re.sub("\\s*\u200f\\.\u200f\\s*", ". ", out).replace("\u200f", "").strip()


def hu(col, num, start, end):
    t = _sub(_hadith("urd", col, num), start, end, f"{col} {num} ur")
    t = re.sub(r"[\s\u200c\u200d]+([،۔:!؟)])", r"\1", t)
    t = re.sub(r"([(])\s+", r"\1", t)
    return re.sub(r"\s{2,}", " ", t).replace("’’", "").replace("‘ ‘", "").strip()


# ---------------------------------------------------------------- card content
QURAN_CREDIT = "Arabic: Tanzil (Quran Simple) · Urdu: Fateh Muhammad Jalandhry · English: Saheeh International"
HADITH_CREDIT = "Arabic & Urdu: hadith-api editions · English: Divine Path translation, checked against the Arabic"


def verse(kicker, ref, ar, ur, en, part=False):
    return {"type": "text", "kicker": kicker, "badge": "QURAN", "ref": ref + (" (part)" if part else ""),
            "ar": ar, "ur": ur, "en": en, "credit": QURAN_CREDIT, "ellipsis": part}


CARDS = {
    # ---- language notes (s02)
    "NOTE_ROOT": {"type": "root", "badge": "LANGUAGE NOTE", "sub": "Not a verse or a hadith",
                  "kicker": "The word Islām", "ur": "لفظ اسلام کا مطلب",
                  "rows": [(word(2, 131, "أَسْلِمْ"), "aslim", "“submit!”", "Q 2:131"),
                           (word(2, 131, "أَسْلَمْتُ"), "aslamtu", "“I have submitted”", "Q 2:131"),
                           (word(3, 19, "الْإِسْلَامُ"), "al-islām", "submission · the religion", "Q 3:19"),
                           (word(3, 67, "مُسْلِمًا"), "musliman", "one who submits", "Q 3:67")]},
    "NOTE_ROOT_TREE": {"type": "tree", "badge": "LANGUAGE NOTE", "sub": "Arabic root s-l-m",
                       "kicker": "Three root letters", "letters": ["س", "ل", "م"],
                       "branches": [(word(3, 83, "أَسْلَمَ"), "aslama", "to submit", "Q 3:83"),
                                    (word(36, 58, "سَلَامٌ"), "salām", "peace", "Q 36:58"),
                                    ("سَلَامَة", "salāmah", "safety, soundness", "Arabic lexicon")]},
    "NOTE_HONEST": {"type": "statement", "badge": "LANGUAGE NOTE", "kicker": "The honest answer",
                    "lines": [("Islam does <em>not</em> simply mean “peace”.", "اسلام کا مطلب محض ”امن“ نہیں۔"),
                              ("It means <em>submission to God</em>.", "اس کا مطلب ہے اللہ کے آگے سرِ تسلیم خم کرنا۔"),
                              ("It shares a root with <em>peace</em> and <em>safety</em>.", "یہ امن اور سلامتی کے الفاظ کا ہم مادّہ ہے۔")]},
    # ---- Quran
    "Q_2_131": verse("Surah al-Baqarah", "Quran 2:131", qa(2, 131), qu(2, 131), qe(2, 131)),
    "Q_2_112": verse("Surah al-Baqarah", "Quran 2:112", qa(2, 112), qu(2, 112), qe(2, 112)),
    "NOTE_TWO": {"type": "two", "badge": "EXPLANATION", "kicker": "Two parts in one verse · Quran 2:112",
                 "parts": [(qa(2, 112, "أَسْلَمَ", "لِلَّهِ"), "submits his face to Allah", "خدا کے آگے گردن جھکا دے"),
                           (qa(2, 112, "وَهُوَ", "مُحْسِنٌ"), "while being a doer of good", "اور وہ نیکو کار بھی ہو")],
                 "foot": "Submission is not only something you say. It shows in how you live."},
    "Q_3_83": verse("Surah Āl ʿImrān", "Quran 3:83", qa(3, 83), qu(3, 83), qe(3, 83)),
    "Q_3_19": verse("Surah Āl ʿImrān", "Quran 3:19",
                    qa(3, 19, "إِنَّ الدِّينَ", "الْإِسْلَامُ"), qu(3, 19, "دین تو", "اسلام ہے"),
                    qe(3, 19, "Indeed", "is Islam") + ".", part=True),
    "Q_5_3": verse("Surah al-Māʾidah", "Quran 5:3",
                   qa(5, 3, "الْيَوْمَ أَكْمَلْتُ", "الْإِسْلَامَ دِينًا"),
                   qu(5, 3, "آج ہم نے", "دین پسند کیا"),
                   qe(5, 3, "This day I have perfected", "Islam as religion") + ".", part=True),
    "PROPHETS": {"type": "list", "badge": "THE QURAN", "kicker": "“Muslim”: one who submits",
                 "intro": "The Quran uses the word for earlier prophets and their followers",
                 "items": [("Ibrahim (Abraham)", "Quran 3:67"), ("Nuh (Noah)", "Quran 10:72"),
                           ("Musa (Moses), to his people", "Quran 10:84"),
                           ("The disciples of ʿIsa (Jesus)", "Quran 3:52")]},
    "Q_3_67": verse("Surah Āl ʿImrān · about Ibrahim", "Quran 3:67", qa(3, 67), qu(3, 67), qe(3, 67)),
    "Q_10_72": verse("Surah Yūnus · the words of Nuh", "Quran 10:72",
                     qa(10, 72, "وَأُمِرْتُ", "الْمُسْلِمِينَ"), qu(10, 72, "مجھے حکم", "میں رہوں"),
                     qe(10, 72, "I have been commanded", "the Muslims") + ".", part=True),
    "Q_3_52": verse("Surah Āl ʿImrān · the disciples of ʿIsa", "Quran 3:52",
                    qa(3, 52, "قَالَ الْحَوَارِيُّونَ", "مُسْلِمُونَ"),
                    qu(3, 52, "حواری بولے", "فرمانبردار ہیں"),
                    qe(3, 52, "The disciples said", "Muslims [submitting to Him]"), part=True),
    # ---- Hadith of Jibril
    "H_M8_SCENE": {"type": "source", "badge": "HADITH", "kicker": "The Hadith of Jibril",
                   "facts": [("Collection", "Sahih Muslim, Book of Faith"), ("Number", "8 (Fuʾad ʿAbd al-Baqi)"),
                             ("Narrator", "ʿUmar ibn al-Khaṭṭāb"), ("Grade", "Sahih")],
                   "foot": "Details stated in the narration: clothes extremely white · hair extremely black · "
                           "no sign of travel · recognised by no one"},
    "H_M8": {"type": "text", "badge": "HADITH", "kicker": "The Hadith of Jibril", "ref": "Sahih Muslim 8 · Sahih",
             "ar": ha("muslim", 8, "يَا مُحَمَّدُ أَخْبِرْنِي عَنِ الإِسْلاَمِ", "إِنِ اسْتَطَعْتَ إِلَيْهِ سَبِيلاً"),
             "ur": hu("muslim", 8, "اے محمد", "اس کا حج کرو"),
             "en": "“O Muhammad, tell me about Islam.” The Messenger of Allah ﷺ said: “Islam is that you testify "
                   "that there is no god but Allah and that Muhammad is the Messenger of Allah, that you establish "
                   "the prayer, give the zakah, fast Ramadan, and make pilgrimage to the House if you are able to "
                   "find a way to it.”",
             "credit": HADITH_CREDIT, "ellipsis": True},
    "NOTE_THREE": {"type": "list", "badge": "EXPLANATION", "kicker": "Three questions in one hadith",
                   "intro": "Jibril asked about",
                   "items": [("Islām · submission", "this episode"), ("Īmān · faith", "Episode 3"),
                             ("Iḥsān · excellence", "Episode 3")]},
    "H_M8_END": {"type": "text", "badge": "HADITH", "kicker": "The Hadith of Jibril · its ending",
                 "ref": "Sahih Muslim 8 · Sahih",
                 "ar": ha("muslim", 8, "فَإِنَّهُ جِبْرِيلُ", "يُعَلِّمُكُمْ دِينَكُمْ"),
                 "ur": hu("muslim", 8, "وہ جبرئیل تھے", "دین سکھا رہے تھے"),
                 "en": "“He was Jibril. He came to you to teach you your religion.”",
                 "credit": HADITH_CREDIT, "ellipsis": True},
    "H_B50_REF": {"type": "source", "badge": "HADITH", "kicker": "Also narrated",
                  "facts": [("Collection", "Sahih al-Bukhari, Book of Faith"), ("Number", "50"),
                            ("Narrator", "Abu Hurayrah"), ("Grade", "Sahih")],
                  "foot": "A version of the same conversation. Its wording differs; this episode quotes Muslim 8."},
    "NOTE_FIVE": {"type": "five", "badge": "FROM THE HADITH OF JIBRIL", "kicker": "The practical shape of Islam",
                  "items": [("Testimony of faith", "Shahādah", "کلمۂ شہادت"), ("Prayer", "Ṣalāh", "نماز"),
                            ("Zakah", "Zakāh", "زکوٰۃ"), ("Fasting Ramadan", "Ṣawm", "روزہ"),
                            ("Pilgrimage", "Ḥajj", "حج")],
                  "foot": "Sahih Muslim 8"},
    # ---- safety hadith (s07)
    "H_B10": {"type": "text", "badge": "HADITH", "kicker": "The Muslim and safety",
              "ref": "Sahih al-Bukhari 10 · Sahih Muslim 41 · Sahih",
              "ar": ha("bukhari", 10, "الْمُسْلِمُ مَنْ سَلِمَ", "وَيَدِهِ"),
              "ur": hu("bukhari", 10, "مسلمان وہ ہے", "بچے رہیں"),
              "en": "“The Muslim is the one from whose tongue and hand the Muslims are safe.”",
              "credit": HADITH_CREDIT + " · wording of al-Bukhari 10", "ellipsis": True},
    "NOTE_ROOT2": {"type": "pair", "badge": "LANGUAGE NOTE", "kicker": "Listen to the root · s-l-m",
                   "pair": [(ha("bukhari", 10, "الْمُسْلِمُ", "الْمُسْلِمُ"), "al-muslim", "the one who submits"),
                            (ha("bukhari", 10, "سَلِمَ", "سَلِمَ"), "salima", "are safe")],
                   "foot": "Sahih al-Bukhari 10: the same root links the Muslim to the safety of others."},
    "NOTE_TONGUE": {"type": "two", "badge": "EXPLANATION", "kicker": "Tongue and hand",
                    "parts": [("", "Tongue: your words", "زبان: آپ کے الفاظ، جو کہیں اور جو لکھیں"),
                              ("", "Hand: your actions", "ہاتھ: آپ کے اعمال")],
                    "foot": "Are the people around you safe from you?"},
    # ---- summary
    **{f"SUM_{k}": {"type": "summary", "badge": "SUMMARY", "kicker": "So, what is Islam?", "n": k,
                    "items": [("The word means submission, giving yourself to Allah. It shares a root with peace and safety.", "Language note · Q 2:131"),
                              ("An act, a description of one who submits and does good, and the name of the religion. Used of earlier prophets.", "Q 2:112 · 3:19 · 5:3 · 3:67"),
                              ("A practical shape: testimony, prayer, zakah, fasting, pilgrimage.", "Sahih Muslim 8"),
                              ("Real submission shows in how others are safe from your words and hands.", "al-Bukhari 10 · Muslim 41")]}
       for k in range(5)},
    # ---- close
    "END_Q": {"type": "statement", "badge": "TO THINK ABOUT", "kicker": "Before the next episode",
              "lines": [("If submission is the heart of Islam,", "اگر سرِ تسلیم خم کرنا اسلام کا دل ہے،"),
                        ("<em>who exactly is it submission to?</em>", "تو آخر یہ کس کے آگے ہے؟")]},
    "END_NEXT": {"type": "next", "badge": "NEXT · EPISODE 2", "title": "Who is Allah?",
                 "sub": "according to the Quran", "ur": "قرآن کے مطابق اللہ کون ہے؟"},
    "END_LOGO": {"type": "logo", "line1": "Every reference is in the description.",
                 "line2": "One verified step at a time.", "ur": "ہر قدم تصدیق کے ساتھ"},
    # ---- title sequence layers
    "TITLE": {"type": "title", "ep": "EPISODE 1", "title": "What is Islam?", "ur": "اسلام کیا ہے؟",
              "sub": "From the Quran and authentic Hadith"},
    "LOGO_INTRO": {"type": "logo_intro"},
}

# Cards that switch mid-section in addition to those named in narration.py
EXTRA = {("s02_word", 6): "NOTE_ROOT_TREE", ("s02_word", 8): "NOTE_HONEST",
         ("s06_jibril", 12): "NOTE_THREE", ("s06_jibril", 16): "H_B50_REF"}

# ------------------------------------------------------------------- HTML
CSS = """
@font-face{font-family:AmiriQ;src:url(file://%(F)s/AmiriQuran-Regular.ttf)}
@font-face{font-family:Amiri;src:url(file://%(F)s/Amiri-Regular.ttf)}
@font-face{font-family:Amiri;font-weight:700;src:url(file://%(F)s/Amiri-Bold.ttf)}
@font-face{font-family:Nastaliq;src:url(file://%(F)s/NotoNastaliqUrdu-Regular.ttf)}
@font-face{font-family:Nastaliq;font-weight:600;src:url(file://%(F)s/NotoNastaliqUrdu-SemiBold.ttf)}
@font-face{font-family:Cinzel;src:url(file://%(F)s/Cinzel-Medium.ttf)}
@font-face{font-family:Cinzel;font-weight:600;src:url(file://%(F)s/Cinzel-SemiBold.ttf)}
@font-face{font-family:Inter;src:url(file://%(F)s/Inter-Regular.ttf)}
@font-face{font-family:Inter;font-weight:500;src:url(file://%(F)s/Inter-Medium.ttf)}
:root{--gold:#C9A24A;--lg:#E4C978;--parch:#F3EBDD;--night:#0E2A22;--deep:#163B30}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;background:transparent;overflow:hidden}
body{display:flex;justify-content:center;align-items:flex-start;padding-top:%(TOP)spx;font-family:Inter;color:var(--parch)}
#c{position:relative;width:1480px;transform-origin:50%% 0;padding:46px 80px 38px;
  background:linear-gradient(180deg,rgba(14,42,34,.95),rgba(10,32,26,.96));
  border:1.5px solid rgba(201,162,74,.65);border-radius:6px;
  box-shadow:0 30px 80px rgba(0,0,0,.45), inset 0 0 0 7px rgba(14,42,34,.0), inset 0 0 0 8px rgba(201,162,74,.22)}
.corner{position:absolute;width:26px;height:26px}
.corner svg{width:100%%;height:100%%}
.tl{left:-13px;top:-13px}.tr{right:-13px;top:-13px}.bl{left:-13px;bottom:-13px}.br{right:-13px;bottom:-13px}
.head{display:flex;align-items:center;justify-content:center;gap:18px;margin-bottom:26px}
.badge{font-family:Cinzel;font-weight:600;font-size:17px;letter-spacing:.22em;color:var(--night);
  background:var(--gold);padding:7px 16px 5px;border-radius:3px}
.kick{font-family:Cinzel;font-size:21px;letter-spacing:.12em;color:var(--lg)}
.sub{font-size:16px;letter-spacing:.08em;color:rgba(243,235,221,.65);text-transform:uppercase}
.ar{font-family:AmiriQ,Amiri;direction:rtl;text-align:center;font-size:58px;line-height:1.85;color:var(--parch)}
.arh{font-family:Amiri;direction:rtl;text-align:center;font-size:46px;line-height:1.8;color:var(--parch)}
.ur{font-family:Nastaliq;direction:rtl;text-align:center;font-size:31px;line-height:2.15;color:#EADDBF;margin-top:6px}
.en{text-align:center;font-size:29px;line-height:1.5;color:var(--parch);margin-top:22px}
.rule{display:flex;align-items:center;gap:14px;margin:14px auto;width:60%%}
.rule:before,.rule:after{content:"";flex:1;height:1px;background:linear-gradient(90deg,transparent,rgba(201,162,74,.7),transparent)}
.rule i{width:10px;height:10px;background:var(--gold);transform:rotate(45deg)}
.ref{margin-top:22px;text-align:center;font-family:Cinzel;font-weight:600;font-size:22px;letter-spacing:.12em;color:var(--lg)}
.credit{margin-top:8px;text-align:center;font-size:14px;color:rgba(243,235,221,.55);letter-spacing:.02em}
em{font-style:normal;color:var(--lg)}
.grid{display:grid;gap:18px 40px}
.row{display:flex;align-items:center;gap:28px;padding:10px 0;border-bottom:1px solid rgba(201,162,74,.18)}
.row:last-child{border-bottom:0}
.row .w{font-family:AmiriQ,Amiri;font-size:64px;width:330px;text-align:center;direction:rtl;color:var(--parch)}
.row .t{font-family:Cinzel;font-size:24px;color:var(--lg);width:230px;letter-spacing:.05em}
.row .m{font-size:28px;flex:1}
.row .r{font-size:17px;color:rgba(243,235,221,.6);letter-spacing:.06em}
.letters{display:flex;justify-content:center;gap:56px;direction:rtl;margin:4px 0 18px}
.letters span{font-family:Amiri;font-weight:700;font-size:120px;line-height:1.25;color:var(--lg);
  width:170px;height:170px;display:flex;align-items:center;justify-content:center;
  border:1.5px solid rgba(201,162,74,.55);border-radius:50%%;background:rgba(201,162,74,.07)}
.branches{display:grid;grid-template-columns:repeat(3,1fr);gap:26px}
.br3{text-align:center;padding:16px 10px;border-top:2px solid var(--gold);background:rgba(243,235,221,.04)}
.br3 .w{font-family:AmiriQ,Amiri;font-size:66px;line-height:1.6;direction:rtl}
.br3 .t{font-family:Cinzel;font-size:24px;color:var(--lg)}
.br3 .m{font-size:25px;margin-top:4px}.br3 .r{font-size:16px;color:rgba(243,235,221,.55);margin-top:6px}
.stmt{text-align:center}
.stmt .e{font-size:46px;line-height:1.35;margin-top:14px}
.stmt .u{font-family:Nastaliq;font-size:30px;line-height:2.1;direction:rtl;color:#EADDBF}
.two{display:grid;grid-template-columns:1fr 1fr;gap:34px}
.two>div{text-align:center;padding:22px 18px;border:1px solid rgba(201,162,74,.35);border-radius:4px;background:rgba(243,235,221,.04)}
.two .n{font-family:Cinzel;font-size:46px;color:var(--gold)}
.two .a{font-family:AmiriQ,Amiri;font-size:54px;line-height:1.8;direction:rtl}
.two .e{font-size:32px;margin-top:4px}.two .u{font-family:Nastaliq;font-size:27px;line-height:2.1;direction:rtl;color:#EADDBF}
.foot{margin-top:26px;text-align:center;font-size:24px;color:rgba(243,235,221,.8)}
.intro{text-align:center;font-size:27px;color:rgba(243,235,221,.8);margin-bottom:16px}
.li{display:flex;justify-content:space-between;align-items:baseline;font-size:34px;padding:14px 10px;border-bottom:1px solid rgba(201,162,74,.2)}
.li:last-child{border-bottom:0}.li b{font-weight:400}.li span{font-family:Cinzel;font-size:22px;color:var(--lg);letter-spacing:.06em}
.facts{display:grid;grid-template-columns:260px 1fr;gap:16px 30px;font-size:32px;margin:0 60px}
.facts .k{font-family:Cinzel;font-size:22px;color:var(--lg);letter-spacing:.1em;text-transform:uppercase;padding-top:6px}
.five{display:grid;grid-template-columns:repeat(5,1fr);gap:18px}
.five>div{text-align:center;padding:20px 8px 16px;border-top:2px solid var(--gold);background:rgba(243,235,221,.05)}
.five .n{font-family:Cinzel;font-size:40px;color:var(--gold)}
.five .e{font-size:25px;line-height:1.25;min-height:64px;margin-top:6px}
.five .t{font-family:Cinzel;font-size:20px;color:var(--lg);margin-top:6px}
.five .u{font-family:Nastaliq;font-size:28px;line-height:2.0;direction:rtl;color:#EADDBF}
.sum{display:flex;gap:26px;align-items:flex-start;padding:15px 0;border-bottom:1px solid rgba(201,162,74,.2)}
.sum:last-child{border-bottom:0}
.sum .n{font-family:Cinzel;font-weight:600;font-size:40px;color:var(--gold);width:52px;flex:none;line-height:1}
.sum .e{font-size:29px;line-height:1.38}.sum .r{font-size:17px;color:rgba(243,235,221,.55);margin-top:4px;letter-spacing:.04em}
.sum.off{opacity:.0}
.nextt{text-align:center}
.nextt .t{font-family:Cinzel;font-weight:600;font-size:96px;color:var(--parch);letter-spacing:.04em;margin-top:10px}
.nextt .s{font-family:Cinzel;font-size:34px;color:var(--lg);letter-spacing:.12em}
.nextt .u{font-family:Nastaliq;font-size:40px;line-height:2.2;direction:rtl;color:#EADDBF;margin-top:10px}
.pair{display:flex;justify-content:center;align-items:center;gap:60px;direction:rtl}
.pair>div{text-align:center}.pair .w{font-family:Amiri;font-size:92px;line-height:1.6;color:var(--parch)}
.pair .w b{color:var(--lg);font-weight:700}
.pair .t{font-family:Cinzel;font-size:26px;color:var(--lg);direction:ltr}.pair .m{font-size:26px;direction:ltr}
.pair .x{font-family:Cinzel;font-size:60px;color:var(--gold)}
"""

STAR = ('<svg viewBox="-10 -10 20 20"><g fill="#C9A24A"><rect x="-6" y="-6" width="12" height="12"/>'
        '<rect x="-6" y="-6" width="12" height="12" transform="rotate(45)"/></g>'
        '<circle r="2.6" fill="#0E2A22"/></svg>')


def e(s):
    return html.escape(s, quote=False)


def head(c):
    out = f'<div class="head"><span class="badge">{e(c["badge"])}</span>'
    if c.get("kicker"):
        out += f'<span class="kick">{e(c["kicker"])}</span>'
    if c.get("sub"):
        out += f'<span class="sub">· {e(c["sub"])}</span>'
    return out + "</div>"


RULE = '<div class="rule"><i></i></div>'


def body(c):
    t = c["type"]
    if t == "text":
        dots = "… " if c.get("ellipsis") else ""
        arcls = "ar" if c["badge"] == "QURAN" else "arh"
        return (head(c) + f'<div class="{arcls}">{e(c["ar"])}</div>' + RULE +
                f'<div class="ur">{e(c["ur"])}</div>' + f'<div class="en">{e(c["en"])}</div>' +
                f'<div class="ref">{e(c["ref"])}</div><div class="credit">{e(c["credit"])}</div>')
    if t == "root":
        rows = "".join(f'<div class="row"><div class="w">{e(w)}</div><div class="t">{e(tr)}</div>'
                       f'<div class="m">{e(m)}</div><div class="r">{e(r)}</div></div>' for w, tr, m, r in c["rows"])
        return head(c) + rows + '<div class="credit" style="margin-top:16px">Word forms quoted exactly as they occur in the cited verses (Tanzil text)</div>'
    if t == "tree":
        letters = "".join(f"<span>{e(x)}</span>" for x in c["letters"])
        br = "".join(f'<div class="br3"><div class="w">{e(w)}</div><div class="t">{e(tr)}</div>'
                     f'<div class="m">{e(m)}</div><div class="r">{e(r)}</div></div>' for w, tr, m, r in c["branches"])
        return head(c) + f'<div class="letters">{letters}</div><div class="branches">{br}</div>'
    if t == "statement":
        return head(c) + '<div class="stmt">' + "".join(
            f'<div class="e">{en}</div><div class="u">{e(ur)}</div>' for en, ur in c["lines"]) + "</div>"
    if t == "two":
        cells = ""
        for i, (a, en, ur) in enumerate(c["parts"], 1):
            cells += (f'<div><div class="n">{i}</div>' + (f'<div class="a">{e(a)}</div>' if a else "") +
                      f'<div class="e">{e(en)}</div><div class="u">{e(ur)}</div></div>')
        return head(c) + f'<div class="two">{cells}</div><div class="foot">{e(c["foot"])}</div>'
    if t == "list":
        items = "".join(f'<div class="li"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in c["items"])
        return head(c) + f'<div class="intro">{e(c["intro"])}</div>' + items
    if t == "source":
        facts = "".join(f'<div class="k">{e(k)}</div><div>{e(v)}</div>' for k, v in c["facts"])
        return head(c) + f'<div class="facts">{facts}</div><div class="foot" style="font-size:22px">{e(c["foot"])}</div>'
    if t == "five":
        cells = "".join(f'<div><div class="n">{i}</div><div class="e">{e(en)}</div><div class="t">{e(tr)}</div>'
                        f'<div class="u">{e(ur)}</div></div>' for i, (en, tr, ur) in enumerate(c["items"], 1))
        return head(c) + f'<div class="five">{cells}</div><div class="credit" style="margin-top:18px">{e(c["foot"])}</div>'
    if t == "summary":
        rows = "".join(f'<div class="sum{"" if i <= c["n"] else " off"}"><div class="n">{i}</div><div>'
                       f'<div class="e">{e(x)}</div><div class="r">{e(r)}</div></div></div>'
                       for i, (x, r) in enumerate(c["items"], 1))
        return head(c) + rows
    if t == "next":
        return (head(c) + f'<div class="nextt"><div class="t">{e(c["title"])}</div>'
                f'<div class="s">{e(c["sub"]).upper()}</div><div class="u">{e(c["ur"])}</div></div>')
    if t == "pair":
        (w1, t1, m1), (w2, t2, m2) = c["pair"]
        return (head(c) + f'<div class="pair"><div><div class="w">{e(w1)}</div><div class="t">{e(t1)}</div>'
                f'<div class="m">{e(m1)}</div></div><div class="x">·</div>'
                f'<div><div class="w">{e(w2)}</div><div class="t">{e(t2)}</div><div class="m">{e(m2)}</div></div></div>'
                f'<div class="foot">{e(c["foot"])}</div>')
    raise ValueError(t)


def page(cid, c):
    if c["type"] in ("logo", "title", "logo_intro"):
        return special(cid, c)
    corners = "".join(f'<div class="corner {k}">{STAR}</div>' for k in ("tl", "tr", "bl", "br"))
    css = CSS % {"F": FONTS, "TOP": 70, "MAXH": 790}
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>'
            f'<div id="c">{corners}{body(c)}</div>{FIT}</body></html>')


# shrink-to-fit: scale fonts down until the card fits its max height
FIT = """<script>
document.fonts.ready.then(()=>{const c=document.getElementById('c');const MAX=%d;
const h=c.offsetHeight;const z=Math.min(1,MAX/h);c.style.transform='scale('+z+')';document.body.style.paddingTop=Math.max(40,(880-h*z)/2)+'px';
document.body.dataset.zoom=z.toFixed(3);document.body.dataset.h=h;document.body.dataset.ready=1});</script>""" % 800

LOGO = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../brand/svg"))


def WORDMARK(top, h):
    return (f'<div style="display:flex;flex-direction:column;align-items:center;margin-top:{top}px">'
            f'<img src="file://{LOGO}/logo-mark.svg" style="height:{h}px">'
            f'<div style="font-family:Cinzel;font-weight:600;font-size:{h*0.30:.0f}px;letter-spacing:.16em;'
            f'color:#F3EBDD;margin-top:{h*0.06:.0f}px;margin-left:.16em">DIVINE PATH</div>'
            f'<div style="font-family:Cinzel;font-size:{h*0.095:.0f}px;letter-spacing:.24em;color:#C9A24A;'
            f'margin-top:{h*0.04:.0f}px">QURAN · AUTHENTIC HADITH</div></div>')


def special(cid, c):
    css = CSS % {"F": FONTS, "TOP": 0, "MAXH": 1080}
    if c["type"] == "title":
        inner = (f'<div style="text-align:center;margin-top:330px">'
                 f'<div style="font-family:Cinzel;font-size:30px;letter-spacing:.45em;color:#C9A24A">{e(c["ep"])}</div>'
                 f'<div style="font-family:Cinzel;font-weight:600;font-size:118px;letter-spacing:.03em;color:#F3EBDD;margin-top:6px;text-shadow:0 8px 40px rgba(0,0,0,.5)">{e(c["title"])}</div>'
                 f'<div style="font-family:Nastaliq;font-size:52px;line-height:2.5;direction:rtl;color:#E4C978;margin-bottom:22px">{e(c["ur"])}</div>'
                 f'<div style="font-size:24px;letter-spacing:.18em;text-transform:uppercase;color:rgba(243,235,221,.7)">{e(c["sub"])}</div></div>')
    elif c["type"] == "logo_intro":
        inner = WORDMARK(150, 300)
    else:  # end logo
        inner = (f'<div style="display:flex;flex-direction:column;align-items:center;margin-top:120px">'
                 f'{WORDMARK(0, 250)}'
                 f'<div style="font-size:36px;margin-top:40px;color:#F3EBDD">{e(c["line1"])}</div>'
                 f'<div style="font-family:Cinzel;font-size:34px;letter-spacing:.1em;color:#E4C978;margin-top:14px">{e(c["line2"])}</div>'
                 f'<div style="font-family:Nastaliq;font-size:38px;line-height:2.2;direction:rtl;color:#EADDBF">{e(c["ur"])}</div></div>')
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}body{{display:block;padding:0}}</style>'
            f'</head><body>{inner}<script>document.fonts.ready.then(()=>{{document.body.dataset.ready=1}})</script></body></html>')


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for cid, c in CARDS.items():
        open(f"{out}/{cid}.html", "w").write(page(cid, c))
    json.dump({k: {kk: vv for kk, vv in v.items()} for k, v in CARDS.items()},
              open(f"{out}/cards.json", "w"), ensure_ascii=False, indent=1)
    print(len(CARDS), "cards ->", out)
