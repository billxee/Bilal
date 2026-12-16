# Divine Path — Production Workspace

Quran and authentic Hadith-based Islamic education. Non-sectarian, evidence-first.

## What is in this folder

| File | What it is |
|---|---|
| `01-curriculum.md` | The full A–Z curriculum: 14 series → modules → numbered episodes |
| `02-content-calendar-90-days.md` | Day-by-day plan for the first 90 days |
| `03-research-plan-episodes-01-10.md` | Primary-source research required for Episodes 1–10, with what has and has not been checked |
| `04-curriculum-tracker.csv` | Running tracker: episode number, status, verification status |
| `episodes/EP001-what-is-islam.md` | Episode 1, complete (sections A–G) |
| `templates/episode-template.md` | Blank template using the mandatory A–G structure |
| `tools/` | The scripts used to pull Quran and Hadith text from source files (so no Arabic is hand-typed) |

## How verification was done (be precise about this)

Every Quran and Hadith citation marked **"Checked"** in these files was compared against the following machine-readable copies of the texts, downloaded on 16 Dec 2026:

- **Quran, Arabic:** Tanzil "Quran Simple" text and the King Fahd Complex Uthmani Hafs text, via the open dataset `fawazahmed0/quran-api` on GitHub.
- **Quran, English:** Saheeh International (listed in that dataset as "Umm Muhammad") and M.A.S. Abdel Haleem, from the same dataset.
- **Hadith (Arabic + English):** Sahih al-Bukhari and Sahih Muslim, via the open dataset `fawazahmed0/hadith-api` on GitHub. Hadith numbers given here use the standard numbering: Bukhari as in Fath al-Bari (the numbering sunnah.com shows), Muslim as in Fu'ad 'Abd al-Baqi (e.g. "Muslim 8").

**What this does NOT cover, and must be done by a human before publishing:**

1. A check against a printed Mushaf or an official source (King Fahd Complex / Quran.com) for every piece of Arabic shown **on screen**. The Uthmani file in the dataset contains spacing artefacts; the scripts here use the clean "Quran Simple" text for documents, but on-screen Arabic should be typeset from an official Mushaf font source and proof-read.
2. A review by a qualified person who reads Arabic, before the first episode is published. These files were prepared with care, but a second reader is part of a responsible workflow.
3. **Licensing of English translations.** Saheeh International and the English Hadith translations are copyrighted. For a monetised channel, confirm permission, or use your own clearly labelled "translation of the meaning" checked against the Arabic.

Anything not marked "Checked" is a **candidate** reference to be verified during that episode's research. It is not yet a citation.

## Editorial rules in one line each

- Quran and authentic Hadith only as evidence for religious claims.
- Label every statement: Quran / Hadith / linguistic note / explanation / example.
- No sectarian promotion or attack. No depictions of Allah or of prophets.
- If it cannot be verified, it is left out or marked as unverified.
- Accuracy over views. Always.
