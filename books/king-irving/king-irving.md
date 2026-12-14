# King Irving

Picture book by Andrew Abel (First Edition November 2026). 14 spreads, one line each, and every word
ends in "ing". King Irving dresses up as a Viking; the Duckling films him juggling, then juggling
dripping pudding. The pudding ends up on the Duckling, the king washes him, everyone laughs at the
film, and the Duckling wins the Golden Pudding award.

Subtitle for the narration script: **"Everything Ending -ing"** (decided 2026-12-13). Every word in it
ends in -ing, as the book's do. Read it straight after the title: "King Irving. Everything ending -ing."

Book source (characters, art decisions): `~/github/poemtobook/kingirving/book.md`.

## Source images

The lettered slides are `poemtobook/kingirving/build/slides/` (3400x1700, Andika text burned in):
`00-front-cover`, `NN-spread-NN` (01–14) and `15-the-end`. `build_frames.py` letterboxes them to
1920x1080 `images/page-NN-<slug>.jpg`: white bands, sky blue for the cover.

## No narration (decided 2026-12-13)

Nobody speaks, and no narration has been recorded, so every clip is the default 10 s with audio off.
If narration is recorded later, split it per page into audio/pages.json and retime.
The narration script, with a delivery note for each page, is in `narration.md`.

## Page map

| ID | Text | Start frame (images-start/) | Motion |
|----|------|-----------------------------|--------|
| 00 | cover | — | king waves, Duckling films |
| 01 | King Irving. | — | courtiers bow, fanfare, king waves on throne |
| 02 | Viking King Irving. | royal clothes; Viking kit in chest (Kontext x2) | costume swap |
| 03 | …juggling. | — | apples juggled (always 3) |
| 04 | Duckling. | empty grass patch (Kontext) | Duckling waddles in from right |
| 05 | Laughing Duckling filming. | — | giggling, filming |
| 06 | …filming Viking King Irving. | — | juggling for the camera |
| 07 | Dripping pudding. | blank page (fill) | Cook walks in from left, drip trail |
| 08 | …juggling dripping pudding. | — | messy juggling (always 4) |
| 09 | Laughing Duckling filming … pudding. | — | courtyard chaos |
| 10 | Dripping Duckling. | clean Duckling (Kontext) | pudding lands on his head |
| 11 | King Irving washing dripping Duckling. | — | scrubbing, bubbles |
| 12 | Laughing King Irving watching Duckling's filming. | — | film plays, audience laughs |
| 13 | King Irving awarding Duckling sparkling pudding. | — | fanfare, confetti, trophy |
| 14 | Amazing ending! | — | celebration, confetti |
| 15 | The End | — | trophy gleams |

The start frames are built by `build_start_frames.py`, which is adapted from Zac in a Santa Hat. Pages without a start frame
start on the spread and return to it.

## Characters

King Irving: big red beard, jolly. Royal clothes (gold crown, red ermine robe, blue tunic) except on
"Viking" spreads (horned helmet, shaggy fur cloak, green tunic). Duckling: big fluffy yellow, always
with a red camcorder. Courtiers: Royal Cook, Lord Chamberlain, Page, Trumpeter. Duck family: Mother
(blue bonnet), Father (green head, red bow tie), three little siblings.
