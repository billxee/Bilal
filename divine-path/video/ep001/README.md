# EP001 · What is Islam? (video build)

Urdu voiceover · burned-in English captions · trilingual (Arabic / Urdu / English) Quran and Hadith cards · 3840×2160, 30 fps, H.264 + AAC.

## Deliverables (`out/`)

| File | What it is |
|---|---|
| `EP001-what-is-islam.mp4` | The rendered episode (not in git: too large; regenerate with `build.py all`) |
| `EP001.en.srt` | English captions, same text and timing as the burned-in captions |
| `EP001.ur.srt` | Urdu transcript of the voiceover, timed (for an Urdu CC track) |
| `EP001-reference-sheet.{pdf,html,md}` | Every Arabic / Urdu / English Quran and Hadith text shown on screen, with source and on-screen times |
| `EP001-thumbnail-2560x1440.png`, `-1280x720.jpg` | Thumbnail (upload the JPG; it is under YouTube's 2 MB limit) |

## How it is built (`src/`)

1. `narration.py` → `narration.json`: the script as cues (English caption + Urdu narration). Quoted Quran/Hadith Urdu is pulled verbatim from Jalandhry / the hadith dataset.
2. Voice: ElevenLabs, voice “Amjid – Urdu Documentary Narrator”, model `eleven_v4`, one generation per section → `audio/<section>.mp3`.
3. Timing: ElevenLabs word timestamps (s01, s03, s08, s09) or ElevenLabs Scribe alignment of the same audio (s02, s04–s07; the word counts matched the script exactly: 160/153/197/294/152) → `timing.json`. Each caption starts on the first word of its cue.
4. `cards.py` + `render_html.js` → cards typeset in Chromium (Amiri Quran, Noto Nastaliq Urdu, Inter, Cinzel) as transparent 4K PNGs. All Arabic/Urdu religious text is a verbatim substring of the source files; the script stops if one is missing.
5. `backgrounds.py` → original procedural backgrounds (desert dawn, path, night sky, arches, city lights, geometric pattern). No photos, no people, no depiction of Allah or of any prophet.
6. `build.py all` → per-section segments (slow pan, card fades, captions by libass) → concat → audio mix (voice + one CC0 whoosh at the logo reveal) normalised to −14 LUFS / −1.5 dBTP → mux.
7. `ref_sheet.py` → reference sheet. `thumbnail.html` → thumbnail (render with `render_html.js … 1280 720 2`).

Rebuild: set `DP_SOURCES` to the folder holding the dataset JSONs (see `../../tools/get_sources.sh`), then
```
cd src && python3 narration.py && python3 cards.py ../render/cards && node render_html.js ../render/cards ../render/cards_png \
  && python3 backgrounds.py ../render/bg && node render_html.js ../render/bg ../render/bg_png 2112 1188 2 \
  && python3 build.py all && python3 ref_sheet.py
```

## Sources and credits
- Quran Arabic: Tanzil “Quran Simple” · Urdu: Fateh Muhammad Jalandhry · English: Saheeh International (via `fawazahmed0/quran-api`).
- Hadith Arabic and Urdu: `fawazahmed0/hadith-api` editions of Sahih al-Bukhari and Sahih Muslim. English hadith wording: Divine Path translation (see `episodes/EP001-what-is-islam.md`, B3).
- Fonts: SIL OFL (licences in `brand/fonts/`). Sound: “Little Whoosh 3” by ch_ase, CC0 (see `sounds/CREDITS.md`).
- Voice: ElevenLabs text-to-speech (AI voice). Say so in the video description if your channel policy or YouTube's AI-disclosure setting requires it.

See `QC.md` for the quality-control checklist and the open items that need a human before publishing.
