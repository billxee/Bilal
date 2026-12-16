# EP001 short cut: QC (16:9, Bilal Urdu voice, English captions)

Files (MP4s are not in git; they are rebuilt by `src/short_build.py all`):
- `out/EP001-short-what-is-islam-4k.mp4`: 3840×2160, 30 fps, H.264 High, AAC 48 kHz stereo, 3:59.1, 338 MiB
- `out/EP001-short-what-is-islam-1080p.mp4`: 1920×1080 copy, 45 MiB
- `out/EP001-short.en.srt`: English subtitles, 39 cues (full sentences, for YouTube upload)
- `SHORT-SCRIPT.md`: line-by-line script with on-screen cards and sources

## Checked
| Check | Result |
|---|---|
| Duration | 239.1 s video, 239.1 s audio (in sync to < 10 ms) |
| Voice | every scene generated with “Bilal Urdu” (`Q71DSVQi691s5Msf2N0C`), eleven_v4, 1 take each; no other voice used |
| Tempo | narration played at 1.04× (pitch kept) so the cut lands under 4:00 |
| Loudness | −13.9 LUFS integrated, true peak −3.0 dBTP |
| Decode | full decode of the 4K file: no errors |
| Captions | English only, kinetic (word-by-word reveal, key words coloured: gold = Islam/Allah/submission, teal = peace/safety, blue = Quran/Hadith refs, coral = pillars/names); 85 on-screen chunks, max 48 chars, max 14.7 chars/s, shortest 0.76 s |
| Caption timing | cue starts taken from ElevenLabs word timestamps (scene 5 from a Scribe transcript of the same audio, word count matched) |
| Frames | 17 frames sampled across the timeline: cards, chapter tags and captions do not collide |
| Religious text | no new Quran/Hadith text: all cards are the verified cards from the long version (Tanzil Arabic, Jalandhry Urdu, Saheeh International English; hadith-api editions for Hadith) |

## Not checked / limits
- Urdu pronunciation of the AI voice still needs a native listen, especially Arabic words (اَسْلَمَ, مُسلِم, سَلِمَ).
- Six bridging lines are new wording for this cut (marked NEW in SHORT-SCRIPT.md); their Urdu has not had native review.
- Visuals are motion graphics on illustrated backgrounds; no stock footage was available here.
- Sound design is limited to soft whooshes at scene changes; no music bed (none was licensed or requested).
- The card for Quran 2:112 shows the full verse; the narration reads only its first part.
