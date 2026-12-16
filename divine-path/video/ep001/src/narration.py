"""EP001 narration, timed in sections (one TTS generation per section).

Each cue = one on-screen subtitle (Urdu line above, English line below).
  en   : English subtitle = the approved script wording.
  ur   : Urdu subtitle. Narration lines are a Divine Path translation
         (needs native-speaker review). Where the narration quotes the Quran or
         a hadith, the Urdu comes VERBATIM from a published source via
         Q_UR()/H_UR(), which fail if the text is not in the source file.
  card : optional card id to show from this cue onward (see cards.py).
VOICEOVER IS URDU: the TTS text of a section is the cues' `ur` joined (with
honorifics spelled out, see SPOKEN), unless a cue has `tts_ur`. English is
the burned-in subtitle. (`tts` keys are leftovers from an English draft, unused.)
"""
import json, os, sys

SRC = os.environ.get("DP_SOURCES", "/tmp/claude-0/s/733472333281/scratchpad/src")
_jal = {(v["chapter"], v["verse"]): v["text"]
        for v in json.load(open(f"{SRC}/urd-jalandhry.json"))["quran"]}
_hur = {}


def Q_UR(s, v, start=None, end=None):
    """Jalandhry Urdu of verse s:v (or a verbatim excerpt of it)."""
    t = _jal[(s, v)]
    if start is None:
        return t
    a = t.find(start); b = t.find(end, a)
    if a < 0 or b < 0:
        sys.exit(f"Urdu excerpt not found in {s}:{v}")
    return t[a:b + len(end)]


def H_UR(col, num, start, end):
    """Verbatim excerpt of the Urdu translation of a hadith (dataset)."""
    if col not in _hur:
        _hur[col] = json.load(open(f"{SRC}/editions_urd-{col}.json"))["hadiths"]
    t = " ".join(h["text"] for h in _hur[col]
                 if str(h.get("arabicnumber", h["hadithnumber"])).split(".")[0] == str(num))
    a = t.find(start); b = t.find(end, a)
    if a < 0 or b < 0:
        sys.exit(f"Urdu hadith excerpt not found in {col} {num}")
    return t[a:b + len(end)]


P = "the Prophet, peace be upon him,"   # spoken form of "the Prophet ﷺ"

SECTIONS = [
  {"id": "s01_open", "bg": "dawn_desert", "cues": [
    {"en": "Ask ten people what the word “Islam” means,",
     "ur": "دس لوگوں سے پوچھیں کہ لفظ ”اسلام“ کا کیا مطلب ہے،"},
    {"en": "and many of them will give you the same one-word answer: “peace.”",
     "ur": "تو ان میں سے بہت سے ایک ہی لفظ میں جواب دیں گے: ”امن“۔"},
    {"en": "It’s a lovely answer. But it isn’t quite what the word means.",
     "ur": "یہ ایک خوبصورت جواب ہے، مگر اس لفظ کا ٹھیک ٹھیک مطلب یہ نہیں۔"},
    {"en": "So today, on the very first day of this journey,",
     "ur": "اس لیے آج، اس سفر کے بالکل پہلے دن،"},
    {"en": "we’ll do what we’ll do in every episode of Divine Path:",
     "ur": "ہم وہی کریں گے جو ڈیوائن پاتھ کی ہر قسط میں کریں گے:"},
    {"en": "go to the sources, the Quran and authentic Hadith, and let them tell us.",
     "ur": "اصل ماخذ، یعنی قرآن اور صحیح احادیث کی طرف رجوع کریں گے، اور انہی سے جانیں گے۔"},
  ]},
  {"id": "s02_word", "bg": "root_tree", "cues": [
    {"en": "Let’s start with the language itself.",
     "ur": "آئیے، خود زبان سے آغاز کرتے ہیں۔", "card": "NOTE_ROOT"},
    {"en": "This part is a note about Arabic, not a verse or a hadith, and we’ll label it that way on screen.",
     "ur": "یہ حصہ عربی زبان کے بارے میں ایک نوٹ ہے، کوئی آیت یا حدیث نہیں، اور اسکرین پر بھی اسے یہی لکھا جائے گا۔"},
    {"en": "The word Islām comes from the Arabic verb aslama.",
     "ur": "لفظ ”اسلام“ عربی فعل ”اَسْلَمَ“ سے نکلا ہے۔",
     "tts": "The word Islam comes from the Arabic verb aslama."},
    {"en": "It means to submit, to surrender, to give yourself over completely.",
     "ur": "اس کا مطلب ہے: سرِ تسلیم خم کرنا، اپنے آپ کو پوری طرح سونپ دینا۔"},
    {"en": "So Islām is the act of submitting. And a Muslim is, quite literally, “one who submits.”",
     "ur": "پس اسلام کا مطلب ہے سر جھکا دینا، اور مسلمان کا لفظی مطلب ہے: ”سر جھکانے والا“۔",
     "tts": "So Islam is the act of submitting. And a Muslim is, quite literally, one who submits."},
    {"en": "Now, here’s where the word “peace” comes in.",
     "ur": "اب دیکھیے کہ لفظ ”امن“ کہاں سے آتا ہے۔"},
    {"en": "Aslama is built from three root letters: sīn, lām, mīm.",
     "ur": "”اَسْلَمَ“ تین بنیادی حروف سے بنا ہے: س، ل، م۔",
     "tts_ur": "اَسْلَمَ تین بنیادی حروف سے بنا ہے: سین، لام، میم۔",
     "tts": "Aslama is built from three root letters: seen, laam, meem."},
    {"en": "The same three letters give us salām, peace, and salāmah, safety.",
     "ur": "یہی تین حروف ”سلام“ یعنی امن، اور ”سلامۃ“ یعنی حفاظت و سلامتی کے الفاظ بھی بناتے ہیں۔",
     "tts": "The same three letters give us salaam, peace, and salaamah, safety."},
    {"en": "So the honest answer is this: Islam does not mean peace. It means submission to God.",
     "ur": "تو دیانت دارانہ جواب یہ ہے: اسلام کا مطلب ”امن“ نہیں، بلکہ اللہ کے آگے سرِ تسلیم خم کرنا ہے۔"},
    {"en": "But the word belongs to the same family as peace and safety.",
     "ur": "لیکن یہ لفظ امن اور سلامتی والے الفاظ ہی کے خاندان سے ہے۔"},
    {"en": "Keep that connection in mind, because a hadith later in this episode makes it beautifully.",
     "ur": "اس تعلق کو ذہن میں رکھیے، کیونکہ اس قسط میں آگے ایک حدیث اسے بڑی خوبصورتی سے واضح کرتی ہے۔"},
  ]},
  {"id": "s03_act", "bg": "dawn_desert2", "cues": [
    {"en": "The Quran shows us the verb in action.",
     "ur": "قرآن ہمیں یہ فعل عملی صورت میں دکھاتا ہے۔"},
    {"en": "In Surah al-Baqarah, chapter two, verse one hundred and thirty-one,",
     "ur": "سورۃ البقرہ، سورت نمبر دو، آیت نمبر ایک سو اکتیس میں،", "card": "Q_2_131"},
    {"en": "Allah speaks about the Prophet Ibrahim, Abraham:",
     "ur": "اللہ تعالیٰ حضرت ابراہیمؑ کے بارے میں فرماتا ہے:"},
    {"en": "“When his Lord said to him, ‘Submit,’ he said, ‘I have submitted to the Lord of the worlds.’”",
     "ur": Q_UR(2, 131)},
    {"en": "In Arabic, the command is aslim, “submit”, and Ibrahim’s reply is aslamtu, “I have submitted.”",
     "ur": "عربی میں حکم ہے ”اَسْلِمْ“ یعنی ”سر جھکا دو“، اور ابراہیمؑ کا جواب ہے ”اَسْلَمْتُ“ یعنی ”میں نے سر جھکا دیا“۔",
     "tts": "In Arabic, the command is aslim, submit, and Ibrahim’s reply is aslamtu, I have submitted."},
    {"en": "It is the very same verb that gives us the word Islam.",
     "ur": "یہ وہی فعل ہے جس سے لفظ ”اسلام“ بنتا ہے۔"},
  ]},
  {"id": "s04_desc", "bg": "path_light", "cues": [
    {"en": "A few verses earlier, in chapter two, verse one hundred and twelve,",
     "ur": "اس سے چند آیات پہلے، سورت نمبر دو کی آیت ایک سو بارہ میں،", "card": "Q_2_112"},
    {"en": "the Quran describes the kind of person who will have their reward with their Lord:",
     "ur": "قرآن اُس شخص کا ذکر کرتا ہے جس کا اجر اس کے رب کے پاس ہے:"},
    {"en": "“Whoever submits his face to Allah while being a doer of good will have his reward with his Lord.",
     "ur": Q_UR(2, 112, "ہاں جو شخص", "کے پاس ہے")},
    {"en": "And no fear will there be concerning them, nor will they grieve.”",
     "ur": Q_UR(2, 112, "اور ایسے لوگوں", "غمناک ہوں گے")},
    {"en": "Notice that there are two parts here. Submitting yourself to Allah, and doing good.",
     "ur": "غور کیجیے کہ یہاں دو باتیں ہیں: اپنے آپ کو اللہ کے سپرد کرنا، اور نیکی کرنا۔", "card": "NOTE_TWO"},
    {"en": "Submission, in the Quran’s description, is not only something you say. It shows in how you live.",
     "ur": "قرآن کے بیان میں سرِ تسلیم خم کرنا صرف زبانی بات نہیں، یہ آپ کے طرزِ زندگی میں نظر آتا ہے۔"},
    {"en": "And the Quran widens the picture even further. In chapter three, verse eighty-three, it says",
     "ur": "اور قرآن اس تصویر کو اور وسیع کر دیتا ہے۔ سورت نمبر تین، آیت تراسی میں فرمایا گیا", "card": "Q_3_83"},
    {"en": "that to Allah “have submitted all those within the heavens and earth, willingly or by compulsion.”",
     "ur": "کہ ”" + Q_UR(3, 83, "سب اہلِ آسمان", "فرماں بردار ہیں") + "“"},
    {"en": "The same word again: aslama.",
     "ur": "پھر وہی لفظ: ”اَسْلَمَ“۔", "tts": "The same word again: aslama."},
  ]},
  {"id": "s05_name", "bg": "sky_stars", "cues": [
    {"en": "The Quran also uses al-Islām as the name of the religion itself.",
     "ur": "قرآن ”الاسلام“ کو خود دین کے نام کے طور پر بھی استعمال کرتا ہے۔",
     "tts": "The Quran also uses al-Islam as the name of the religion itself."},
    {"en": "Chapter three, verse nineteen: “Indeed, the religion in the sight of Allah is Islam.”",
     "ur": "سورت نمبر تین، آیت انیس: ”" + Q_UR(3, 19, "دین تو", "اسلام ہے") + "“", "card": "Q_3_19"},
    {"en": "And in chapter five, verse three:",
     "ur": "اور سورت نمبر پانچ، آیت تین میں:", "card": "Q_5_3"},
    {"en": "“This day I have perfected for you your religion and completed My favor upon you",
     "ur": Q_UR(5, 3, "آج ہم نے تمہارے لئے", "پوری کر دیں")},
    {"en": "and have approved for you Islam as religion.”",
     "ur": Q_UR(5, 3, "اور تمہارے لئے اسلام", "دین پسند کیا")},
    {"en": "Here’s something many people don’t expect.",
     "ur": "اب ایک ایسی بات جس کی بہت سے لوگوں کو توقع نہیں ہوتی۔", "card": "PROPHETS"},
    {"en": "The Quran uses the word muslim, one who submits, to describe earlier prophets and their followers.",
     "ur": "قرآن لفظ ”مسلم“ یعنی سر جھکانے والا، پہلے انبیاء اور ان کے پیروکاروں کے لیے بھی استعمال کرتا ہے۔"},
    {"en": "Of Ibrahim, it says he was “neither a Jew nor a Christian,",
     "ur": "ابراہیمؑ کے بارے میں فرمایا: ”" + Q_UR(3, 67, "ابراہیم نہ", "نہ عیسائی"), "card": "Q_3_67"},
    {"en": "but he was one inclining toward truth, a Muslim”, chapter three, verse sixty-seven.",
     "ur": Q_UR(3, 67, "بلکہ", "فرماں بردار تھے") + "“ — سورت تین، آیت سڑسٹھ۔",
     "tts_ur": "بلکہ سب سے بے تعلق ہو کر ایک خدا کے ہو رہے تھے اور اسی کے فرماں بردار تھے۔ سورت تین، آیت سڑسٹھ۔"},
    {"en": "The Prophet Nuh, Noah, says, “I have been commanded to be of the Muslims”, chapter ten, verse seventy-two.",
     "ur": "حضرت نوحؑ فرماتے ہیں: ”" + Q_UR(10, 72, "مجھے حکم", "میں رہوں") + "“ — سورت دس، آیت بہتر۔", "card": "Q_10_72"},
    {"en": "And the disciples of ‘Isa, Jesus, say, “We have believed in Allah and testify that we are Muslims”,",
     "ur": "اور حضرت عیسیٰؑ کے حواری کہتے ہیں: ”" + Q_UR(3, 52, "ہم خدا پر", "فرمانبردار ہیں") + "“", "card": "Q_3_52"},
    {"en": "chapter three, verse fifty-two.",
     "ur": "سورت تین، آیت باون۔"},
    {"en": "In the Quran’s own words, submission to God is the thread that runs through the messages of the prophets.",
     "ur": "قرآن کے اپنے الفاظ میں، اللہ کے آگے سرِ تسلیم خم کرنا ہی وہ دھاگا ہے جو انبیاء کے پیغامات میں مشترک ہے۔",
     "card": "PROPHETS"},
  ]},
  {"id": "s06_jibril", "bg": "courtyard_light", "cues": [
    {"en": "So what does Islam consist of in practice?",
     "ur": "تو عملی طور پر اسلام کن چیزوں پر مشتمل ہے؟"},
    {"en": "For that, we turn to one of the most important hadiths of all.",
     "ur": "اس کے لیے ہم سب سے اہم احادیث میں سے ایک کی طرف رجوع کرتے ہیں۔"},
    {"en": "It’s recorded in Sahih Muslim, hadith number eight, narrated by ‘Umar ibn al-Khaṭṭāb.",
     "ur": "یہ صحیح مسلم میں حدیث نمبر آٹھ ہے، جسے حضرت عمر بن خطابؓ نے روایت کیا۔", "card": "H_M8_SCENE",
     "tts": "It’s recorded in Sahih Muslim, hadith number eight, narrated by Umar ibn al-Khattab."},
    {"en": "‘Umar describes a day when the companions were sitting with the Prophet ﷺ.",
     "ur": "حضرت عمرؓ ایک دن کا ذکر کرتے ہیں جب صحابہ نبی ﷺ کے پاس بیٹھے تھے۔",
     "tts": "Umar describes a day when the companions were sitting with " + P},
    {"en": "A man appeared, his clothes extremely white, his hair extremely black.",
     "ur": "ایک شخص نمودار ہوا، اس کے کپڑے انتہائی سفید اور بال انتہائی سیاہ تھے۔"},
    {"en": "No sign of travel was on him, and none of them recognised him.",
     "ur": "اس پر سفر کا کوئی اثر نہ تھا، اور ان میں سے کوئی اسے پہچانتا نہ تھا۔"},
    {"en": "He sat right in front of the Prophet ﷺ and asked:",
     "ur": "وہ نبی ﷺ کے بالکل سامنے بیٹھ گیا اور پوچھا:",
     "tts": "He sat right in front of the Prophet, peace be upon him, and asked:"},
    {"en": "“O Muhammad, tell me about Islam.”",
     "ur": "”" + H_UR("muslim", 8, "اے محمد", "بتائیے") + "“", "card": "H_M8",
     "tts_ur": "اے محمد صلی اللہ علیہ وسلم! مجھے اسلام کے بارے میں بتائیے۔"},
    {"en": "And the Prophet ﷺ answered:",
     "ur": "اور نبی ﷺ نے جواب دیا:",
     "tts": "And the Prophet, peace be upon him, answered:"},
    {"en": "“Islam is that you testify that there is no god but Allah and that Muhammad is the Messenger of Allah;",
     "ur": H_UR("muslim", 8, "’’اسلام یہ ہے", "اس کے رسول ہیں").lstrip("’")},
    {"en": "that you establish the prayer; give the zakah; fast Ramadan;",
     "ur": H_UR("muslim", 8, "نماز کا اہتمام کرو", "رمضان کے روزے رکھو")},
    {"en": "and make pilgrimage to the House if you are able to find a way to it.”",
     "ur": H_UR("muslim", 8, "اور اگر اللہ کے گھر", "اس کا حج کرو"),
     "tts_ur": "اور اگر اللہ کے گھر تک راستہ طے کرنے کی استطاعت ہو تو اس کا حج کرو۔"},
    {"en": "The man went on to ask about Iman, faith, and Ihsan, excellence,",
     "ur": "اس شخص نے پھر ایمان اور احسان کے بارے میں پوچھا،", "card": "NOTE_FIVE"},
    {"en": "and we’ll study those answers properly in Episode Three.",
     "ur": "اور ان جوابات کا ہم قسط نمبر تین میں تفصیل سے مطالعہ کریں گے۔"},
    {"en": "At the end, the Prophet ﷺ told ‘Umar who the questioner had been:",
     "ur": "آخر میں نبی ﷺ نے حضرت عمرؓ کو بتایا کہ سوال کرنے والا کون تھا:",
     "tts": "At the end, the Prophet, peace be upon him, told Umar who the questioner had been:", "card": "H_M8_END"},
    {"en": "“He was Jibril. He came to you to teach you your religion.”",
     "ur": "”" + H_UR("muslim", 8, "وہ جبرئیل تھے", "دین سکھا رہے تھے") + "“",
     "tts": "He was Jibreel. He came to you to teach you your religion."},
    {"en": "A version of this conversation is also narrated by Abu Hurayrah in Sahih al-Bukhari, hadith fifty.",
     "ur": "اس گفتگو کی ایک روایت حضرت ابوہریرہؓ سے صحیح بخاری، حدیث نمبر پچاس میں بھی مروی ہے۔"},
    {"en": "So Islam has a clear, practical shape:",
     "ur": "پس اسلام کی ایک واضح عملی شکل ہے:", "card": "NOTE_FIVE"},
    {"en": "the testimony of faith, prayer, zakah, fasting, and pilgrimage.",
     "ur": "کلمۂ شہادت، نماز، زکوٰۃ، روزہ اور حج۔"},
    {"en": "These five will be our map for the coming weeks.",
     "ur": "یہی پانچ باتیں آنے والے ہفتوں میں ہماری رہنما ہوں گی۔"},
  ]},
  {"id": "s07_safety", "bg": "hands_city", "cues": [
    {"en": "Remember the link between Islam and salām, between submission and safety?",
     "ur": "اسلام اور سلام، یعنی سرِ تسلیم خم کرنے اور سلامتی کے درمیان تعلق یاد ہے؟",
     "tts": "Remember the link between Islam and salaam, between submission and safety?"},
    {"en": "Here’s a hadith in which the Prophet ﷺ makes that link himself.",
     "ur": "یہ ایک حدیث ہے جس میں نبی ﷺ خود یہ تعلق واضح فرماتے ہیں۔",
     "tts": "Here’s a hadith in which the Prophet, peace be upon him, makes that link himself."},
    {"en": "In Sahih al-Bukhari, hadith ten, and in Sahih Muslim, hadith forty-one, he said:",
     "ur": "صحیح بخاری، حدیث نمبر دس، اور صحیح مسلم، حدیث نمبر اکتالیس میں آپ ﷺ نے فرمایا:", "card": "H_B10"},
    {"en": "“The Muslim is the one from whose tongue and hand the Muslims are safe.”",
     "ur": "”" + H_UR("bukhari", 10, "مسلمان وہ ہے", "بچے رہیں") + "“"},
    {"en": "In Arabic: al-muslimu man salima l-muslimūna min lisānihi wa yadih.",
     "ur": "عربی میں: اَلْمُسْلِمُ مَنْ سَلِمَ الْمُسْلِمُونَ مِنْ لِسَانِهِ وَيَدِهِ",
     "tts": "In Arabic: الْمُسْلِمُ مَنْ سَلِمَ الْمُسْلِمُونَ مِنْ لِسَانِهِ وَيَدِهِ.", "card": "NOTE_ROOT2"},
    {"en": "Listen to the root: muslim, salima. The one who submits is the one others are safe from.",
     "ur": "مادّے پر غور کیجیے: مُسلِم، سَلِمَ۔ سر جھکانے والا وہ ہے جس سے دوسرے محفوظ رہیں۔",
     "tts": "Listen to the root: muslim, salima. The one who submits is the one others are safe from."},
    {"en": "Your tongue is your words: what you say to people, and what you type about them.",
     "ur": "زبان سے مراد آپ کے الفاظ ہیں: جو آپ لوگوں سے کہتے ہیں، اور جو ان کے بارے میں لکھتے ہیں۔",
     "card": "NOTE_TONGUE"},
    {"en": "Your hand is your actions.",
     "ur": "اور ہاتھ سے مراد آپ کے اعمال ہیں۔"},
    {"en": "Submission to Allah is not only something between you and Him.",
     "ur": "اللہ کے آگے سرِ تسلیم خم کرنا صرف آپ اور اس کے درمیان کا معاملہ نہیں۔"},
    {"en": "It shows in whether the people around you are safe from you.",
     "ur": "یہ اس بات میں ظاہر ہوتا ہے کہ آپ کے اردگرد کے لوگ آپ سے محفوظ ہیں یا نہیں۔"},
  ]},
  {"id": "s08_summary", "bg": "summary", "cues": [
    {"en": "So, what is Islam?",
     "ur": "تو اسلام کیا ہے؟", "card": "SUM_0"},
    {"en": "One: the word means submission, giving yourself to Allah.",
     "ur": "ایک: اس لفظ کا مطلب ہے سرِ تسلیم خم کرنا، اپنے آپ کو اللہ کے سپرد کر دینا۔", "card": "SUM_1"},
    {"en": "It shares a root with peace and safety, but it doesn’t simply mean “peace.”",
     "ur": "اس کا مادّہ امن اور سلامتی کے الفاظ سے مشترک ہے، مگر اس کا مطلب محض ”امن“ نہیں۔"},
    {"en": "Two: the Quran uses it as an act, as a description of a person who submits and does good,",
     "ur": "دو: قرآن اسے ایک عمل کے طور پر، سر جھکانے اور نیکی کرنے والے شخص کی صفت کے طور پر،", "card": "SUM_2"},
    {"en": "and as the name of the religion. And it uses the word muslim for prophets before Muhammad ﷺ.",
     "ur": "اور دین کے نام کے طور پر استعمال کرتا ہے۔ اور لفظ ”مسلم“ حضرت محمد ﷺ سے پہلے کے انبیاء کے لیے بھی آیا ہے۔",
     "tts": "and as the name of the religion. And it uses the word muslim for prophets before Muhammad, peace be upon him."},
    {"en": "Three: in the Hadith of Jibril, Islam has a practical shape:",
     "ur": "تین: حدیثِ جبریل میں اسلام کی ایک عملی شکل ہے:", "card": "SUM_3",
     "tts": "Three: in the Hadith of Jibreel, Islam has a practical shape:"},
    {"en": "the testimony, prayer, zakah, fasting and pilgrimage.",
     "ur": "شہادت، نماز، زکوٰۃ، روزہ اور حج۔"},
    {"en": "And four: real submission becomes visible in how others are safe from your words and your hands.",
     "ur": "اور چار: حقیقی تسلیم و اطاعت اس بات میں نظر آتی ہے کہ دوسرے آپ کی زبان اور ہاتھ سے محفوظ رہیں۔", "card": "SUM_4"},
  ]},
  {"id": "s09_close", "bg": "end", "cues": [
    {"en": "Here’s something to think about before the next episode:",
     "ur": "اگلی قسط سے پہلے ایک بات پر غور کیجیے:", "card": "END_Q"},
    {"en": "if submission is the heart of Islam, who exactly is it submission to?",
     "ur": "اگر سرِ تسلیم خم کرنا اسلام کا دل ہے، تو آخر یہ کس کے آگے ہے؟"},
    {"en": "That’s our next question: who is Allah, according to the Quran?",
     "ur": "یہی ہمارا اگلا سوال ہے: قرآن کے مطابق اللہ کون ہے؟", "card": "END_NEXT"},
    {"en": "We’ll look at the four short verses that answer it most directly.",
     "ur": "ہم ان چار مختصر آیات کو دیکھیں گے جو اس کا سب سے براہِ راست جواب دیتی ہیں۔"},
    {"en": "Every reference from today is in the description, so you can check each one yourself.",
     "ur": "آج کے تمام حوالے ویڈیو کی تفصیل میں موجود ہیں، تاکہ آپ ہر ایک کو خود جانچ سکیں۔", "card": "END_LOGO"},
    {"en": "That’s how we’ll learn on Divine Path: one verified step at a time.",
     "ur": "ڈیوائن پاتھ پر ہم اسی طرح سیکھیں گے: ہر قدم تصدیق کے ساتھ۔"},
  ]},
]


SPOKEN = [  # how marks are read aloud in the Urdu voiceover
    ("ﷺ", " صلی اللہ علیہ وسلم"), ("ؑ", " علیہ السلام"), ("ؓ", " رضی اللہ عنہ"),
    ("‌رضی ‌اللہ ‌عنہ ‌", " رضی اللہ عنہ"), ("”", ""), ("“", ""), ("’’", ""), ("‘‘", ""),
    ("—", "،"), ("(", "، "), (")", "، "),
]


def tts_line(c):
    t = c.get("tts_ur", c["ur"])
    for a, b in SPOKEN:
        t = t.replace(a, b)
    t = " ".join(t.split())
    import re
    if t and t[-1] not in "۔؟!:،.":
        en = c["en"].rstrip()
        t += "۔" if en[-1:] in ".?!”\"" and not en.endswith(",”") else "،"
    t = re.sub(r"(،\s*)+،", "،", t)          # "، ،" -> "،"
    t = re.sub(r"\s+([،۔:؟])", r"\1", t)
    return t


def tts_text(sec):
    return " ".join(tts_line(c) for c in sec["cues"])


if __name__ == "__main__":
    out = [{"id": s["id"], "tts": tts_text(s), "chars": len(tts_text(s))} for s in SECTIONS]
    json.dump({"sections": SECTIONS, "tts": out}, open("narration.json", "w"), ensure_ascii=False, indent=1)
    for o in out:
        print(o["id"], o["chars"]); print("   ", o["tts"][:160], "…")
    print("total chars", sum(o["chars"] for o in out))
