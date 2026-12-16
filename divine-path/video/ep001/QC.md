# EP001 · Quality control

Render checked on 2026-12-16. **[x]** = checked on the actual output; **[ ]** = still needs a person.

## Technical (measured on `out/EP001-what-is-islam.mp4`)
- [x] Video: H.264 High, 3840×2160, 30 fps, yuv420p, ~9.6 Mb/s. Duration 8:16.73.
- [x] Audio: AAC-LC, 48 kHz stereo, 256 kb/s. Audio and video lengths match to within 0.03 s.
- [x] Loudness: −15.0 LUFS integrated, LRA 2.4 LU (EBU R128 scan). The −1.5 dBTP true-peak ceiling stopped linear normalisation 1 LU short of −14. YouTube does not turn quieter uploads up, so this plays about 1 dB below other −14 LUFS videos: acceptable, or raise it with a limiter if you want.
- [x] Whole file decodes without errors (ffmpeg full decode).
- [x] `faststart` set, so playback can start before the upload is fully downloaded.
- [x] 1080p copy: `EP001-what-is-islam-1080p.mp4` (same audio).

## Sync and captions
- [x] 89 caption cues. Each starts on the first spoken word of its line, taken from ElevenLabs word timestamps or Scribe alignment. Every aligned section's word count matched the script exactly.
- [x] Reading speed: at most 20.3 characters/second (one cue), most well below. Shortest cue 1.85 s.
- [x] Burned-in captions use the same text and timing as `EP001.en.srt`. The `ﷺ` glyph is set in Amiri, because Inter has no glyph for it.
- [x] Captions sit below every card. Card bottoms stay above y ≈ 1740 px; captions use the bottom band.
- [x] 20 frames sampled across the whole video: no overlap, clipping or missing glyphs.

## Religious content and accuracy
- [x] All Arabic and Urdu Quran/Hadith text on cards comes from the source files by script (verbatim substrings, harakat preserved). See `out/EP001-reference-sheet.pdf` for the exact text and on-screen times of each card.
- [x] Every Quran card carries its surah:verse and marks excerpts as "(part)". Every hadith card carries its collection, number and grade (Sahih).
- [x] Language notes and explanations carry a LANGUAGE NOTE or EXPLANATION label, never a QURAN or HADITH one.
- [x] Visuals are original procedural art: desert, path, night sky, empty arches, city lights, geometric pattern. No people, no faces, no depiction of Allah, of any prophet or of Jibril. The hadith scene is told only in words.
- [ ] **Arabic proof-read** of every card against a printed mushaf / hadith edition. Use the sign-off list in the reference sheet. سَلَامَة on the root card is the one typed Arabic word: it comes from the lexicon, not from a verse or hadith.
- [ ] **Urdu native-speaker review of the narration.** The spoken Urdu, apart from quoted verses and hadith, is a Divine Path translation of the English script, voiced by AI. Check pronunciation as well, especially Arabic terms, honorifics and names.
- [ ] Note for reviewers: captions use Saheeh International wording, while the voice quotes Jalandhry's Urdu. Both translate the same verses, but they are not word-for-word the same.
- [ ] Translation licensing: confirm the terms for using Saheeh International and Jalandhry on a monetised channel.
- [ ] Second-reader sign-off on references, numbering and grades.

## Known limitations
- The voice is ElevenLabs text-to-speech. Tick YouTube's "altered or synthetic content" setting if it applies, and consider a line in the description.
- No background music, by design. The only sound effect is one CC0 whoosh at the logo reveal.
- On the summary card, points are revealed one at a time, so the first few seconds show a mostly empty panel.
- The 4K master (610 MB) is not in git; rebuild with `src/build.py all` (≈21 min on 4 cores).
