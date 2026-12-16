# EP001 short, version 2: QC (16:9 1080p, Bilal Urdu voice, English captions)

Deliverable (MP4 not in git; rebuilt by `src/motion_render.sh`):
- `out/EP001-short-v2-1080p.mp4`: 1920×1080, 30 fps, H.264 (CRF 21), AAC 256 kb/s 48 kHz stereo, 3:59.3, 115 MiB
- `out/EP001-short-v2.en.srt`: English subtitles for upload (one cue per narration line, 39 cues)

## What changed from version 1
| Area | Version 1 | Version 2 |
|---|---|---|
| Voice | Bilal Urdu, default settings, played at 1.04× | Same voice (“Bilal Urdu”, `Q71DSVQi691s5Msf2N0C`), re-generated with eleven_v4, stability 0.8, similarity 0.9, delivery tags `[calm] [deep voice]`; normal speed (no tempo change) |
| Pitch | median F0 ≈ 160 Hz | median F0 122–140 Hz per scene (measured), narrower range; hook scene lowered a further ~1 semitone (formant-preserving) to match the rest |
| Voice processing | loudness only | high-pass 70 Hz, warmth EQ (+2 dB @120 Hz, −2 dB @350 Hz, +1.5 dB @3.5 kHz), de-esser, 3:1 compressor, two-pass loudness |
| Pronunciation (TTS text only) | — | زکاۃ→زکوٰۃ, کےلائق→کے لائق, سلامۃ→سلامہ, سر اطاعت→سرِ اطاعت, رب العالمین→ربُّ العالمین (on-screen quoted text is unchanged and verbatim) |
| Sync | cards switched per line | every on-screen element is timed to the voice's word timestamps: root letters س ل م light up on the spoken “sīn, lām, mīm”; each of the five pillars appears when it is named; highlighted Arabic words (أَسْلِمْ, أَسْلَمْتُ, جِبْرِيلُ, لِسَانِهِ, وَيَدِهِ, …) glow when spoken; Urdu translations reveal right-to-left while they are read |
| Visuals | static illustrated backgrounds, static cards | live animated environments (parallax dunes, rotating star field, light rays through arches, city with depth, rotating geometric pattern), floating dust and bokeh, film grain, vignette, drifting light leak; cards built and animated element by element (border draw-on, staggered type, line-art icons drawing in); light-sweep scene transitions; animated title sting and end card; chapter tag |
| Captions | 4K kinetic, smaller | 52 px, coloured keywords (gold = Islam/Allah/submission, teal = peace/safety, blue = Quran/Hadith/references, coral = pillars/names), active-word highlight, dark band for readability |
| Sound design | whooshes | soft whooshes at scene changes, low swell under the title; no music |

## Checked
| Check | Result |
|---|---|
| Duration | 239.26 s audio, 239.2 s video (7,176 frames) |
| Voice | all 7 scenes generated with “Bilal Urdu” only, one take each; no other voice used |
| Loudness | −14.0 LUFS integrated, true peak −3.3 dBTP |
| Decode | full decode of the delivered file: no errors |
| Frames | about 50 frames inspected (page stills of every shot, plus frames from the rendered file at every scene transition): no overlap between cards, captions, chapter tag and lower third; one wrapped lower-third line was found and fixed before the final render |
| Encoding | delivered CRF 21 file compared with the CRF 17 capture at 100%: no visible difference |
| Religious text | no new Quran or Hadith text. The split Hadith of Jibril panels (question / answer / ending) are verbatim excerpts cut by script from the same hadith-api text (`cards.ha` / `cards.hu`), and the script stops if an excerpt is not found |

## Not checked / limits
- Urdu pronunciation is improved by spelling and delivery settings, but it has **not** been verified by a native listener. The Scribe transcript only mirrors the input text, so it is not a pronunciation check.
- Six bridging lines (marked NEW in SHORT-SCRIPT.md) still need native Urdu review.
- Caption word highlighting inside a line is spread evenly over the line’s time (the English does not align word for word with the Urdu audio); line start times come from the voice timestamps.
- Visuals are original motion graphics drawn in code; no stock footage or photography.
- The card for Quran 2:112 shows the full verse; the narration reads only its first part.
