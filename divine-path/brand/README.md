# Divine Path: Brand Kit

## The mark
A pointed arch (a doorway) with a path rising through it toward an eight-pointed star of light.
- **Arch:** a door into learning, drawn from Islamic architecture.
- **Path:** the step-by-step learning journey (the channel name).
- **Star:** light and guidance at the end of the path.

The mark has no figures, no depiction of the unseen and no Arabic or Quranic text, so nothing in it needs proof-reading or can be misquoted. The background pattern is plain eight-point star geometry.

## Files (`png/` to upload, `svg/` to edit; fonts are embedded in the SVGs)
| File | Use | Size |
|---|---|---|
| `profile-800.png` | YouTube and Facebook profile picture (both crop to a circle; the mark sits inside the circle) | 800×800 |
| `youtube-banner-2560x1440.png` | YouTube channel banner. All content is inside the 1546×423 safe area, so it shows on TV, desktop and mobile | 2560×1440, 2.8 MB (limit 6 MB) |
| `facebook-cover-1640x624.png` | Facebook Page cover. Content is centred to survive mobile cropping and stays clear of the profile picture at bottom-left | 1640×624 |
| `logo-horizontal-dark.png` / `-light.png` / `-transparent.png` | Website, video lower-thirds, documents | 1600×480 |
| `logo-stacked.png` | End screens, square posts | 1000×1000 |
| `logo-mark.png` | Video watermark / small icon (transparent) | 200×200, or scale the SVG |
| `*-GUIDE.png` | Safe-area overlays for checking only. **Do not upload.** | |

For the YouTube **video watermark** (Studio → Customisation → Branding), export `svg/logo-mark.svg` at 150×150 or larger.

## Colours
| Name | Hex | Use |
|---|---|---|
| Night green | `#0E2A22` | Backgrounds |
| Deep green | `#163B30` | Background gradient centre |
| Gold | `#C9A24A` | Arch, lines, taglines |
| Light gold | `#E4C978` | The star |
| Parchment | `#F3EBDD` | Wordmark, path, body text on dark |
| Dark gold (on light bg) | `#A8852F` / `#8A6C22` | Gold elements on parchment |

These match the Quran / Hadith / Note card styles in the episode production plans.

## Fonts (both SIL Open Font License, free for commercial use; licences in `fonts/`)
- **Cinzel SemiBold:** the "DIVINE PATH" wordmark only.
- **Inter Regular / Medium:** taglines, captions and on-screen text.

## Rebuild
```
cd brand/src
python3 build.py     # writes svg/
node render.js       # writes png/ (Playwright + Chromium)
node check.js        # confirms banner/cover content is inside the safe areas
```
