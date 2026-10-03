# I Like Earth

*It's the best place to live!* Rhyming tour of the solar system by Andrew Abel (First Edition
Oct 2023), dedicated "From Grandpa to Madison, Melia, Luke & Rocky". Each spread visits a planet
and decides it's no place to live, and the book ends back on Earth.

## Source images

The pages were supplied as single-page IngramSpark exports
`I Like Earth (IngramSpark Hardback) Licensed v10-images-N.jpg` (N = 0–29, 2588x2625, roughly square).
`build_spreads.py` joins facing pages into 5176x2625 (~2:1) spreads, because most of the photos run
across the gutter. It pads the two single pages (the cover and the solar-system chart) with their own
flat black to 16:9. Nothing needs outpainting (`requires_outpaint: false`). The original exports are
kept.

## Page map

| ID | Source N | Subject | Notes |
|----|----------|---------|-------|
| 00 | 0      | Cover              | Earth (Americas) on black, title + byline; padded to 16:9 |
| —  | 1, 2   | *(skipped)*        | copyright, dedication |
| 01 | 3 + 4  | I-Like-Earth       | left page blank black; Earth on right |
| 02 | 5 + 6  | Mercury            | one Sun across the spread; Mercury transiting, labels "The Sun" / "Mercury" |
| 03 | 7 + 8  | Venus              | one Venus across the gutter on starfield; visible join at centre |
| 04 | 9 + 10 | Moon               | one full Moon across the gutter; visible join at centre |
| 05 | 11 + 12| Mars               | continuous red desert panorama, sun glare at top centre |
| 06 | 13 + 14| Jupiter            | Jupiter's banded clouds; Ganymede + label on right |
| 07 | 15 + 16| Saturn             | one Saturn + rings across the gutter; slight join at centre |
| 08 | 17 + 18| Uranus             | left page text on black; pale cyan Uranus on right |
| 09 | 19 + 20| Neptune            | one deep-blue Neptune across the gutter |
| 10 | 21 + 22| Pluto              | left page text on black; Pluto (heart) on right |
| 11 | 23 + 24| Oceans-and-Water   | two separate photos: Nā Pali-style coast / water into cupped hand |
| 12 | 25 + 26| Somewhere-in-Space | spiral galaxy and starfield, continuous |
| 13 | 27 + 28| Made-for-Us-All    | left page text on black; Earth on right (same photo as cover) |
| 14 | 29     | Solar-System       | planets-in-a-row chart with rotated labels; padded to 16:9 |

## Style

Real space photography and stock photos (NASA, Pixabay, DepositPhotos), not illustration. Verse is set in a
rounded sans in amber or black, and the facts in a small serif. Prompts ask for photorealistic,
physically plausible motion (cloud bands, solar granulation, twinkling stars, water). Planets turn only a
few degrees so the first frame stays recognisable. Following the house style, the camera is locked off.

## Text

All text is burned into the photos. As in `big-bad-wolfs-birthday` and `a-useless-book`, the prompts tell
Kling to keep every letter frozen. If the clips warp the text, switch to the `zac-is-back`
clean-plate + srt approach. The black text-only pages (01, 08, 10, 13 left halves) would be trivial to
clean-plate.
