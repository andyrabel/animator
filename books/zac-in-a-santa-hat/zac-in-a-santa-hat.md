# Zac in a Santa Hat

Rhyming Christmas picture book by Andrew Abel, the sequel to `zac-is-back` (source files are prefixed
"Zac2"). Zac and his caroling crew sing "Away in a Manger" at the narrator's door. The narrator
wonders who the child in the hay is. Zac comes back cold, and over cocoa and Christmas cake he
teaches the narrator the song and the gospel behind it. Everyone sings by the fire, then the reader is
invited to sing along.

## Source images

16 spreads, 2860x1440 (~2:1) PNGs in `images/`, named `Zac2 - Page N&M vX - <title>.png`. The verse is
burned in. `animate.py` only globs `images/page-*.jpg`, so the spreads still need converting/renaming
to the `page-NN-<slug>.jpg` stems below before animating (letterbox to 1920x1080 as in `zac-is-back`,
or pass the 2:1 frame through).

## Page map

| ID | Print pp | Source title | Prompt stem | Scene |
|----|----------|--------------|-------------|-------|
| 01 | 1–2   | Sitting Around | page-01-sitting-around | narrator in armchair; Santa-hat tip peeks past window curtain; music notes |
| 02 | 3–4   | I Opened the Door | page-02-opened-the-door | door open; one blue hand + striped cuff waves in |
| 03 | 5–6   | It was Zac | page-03-it-was-zac | Zac's full face reveal, singing from a carol sheet |
| 04 | 7–8   | My Crew | page-04-my-crew | Zac waves; Zeb in doorway; Zil + Zip at window |
| 05 | 9–10  | They sang of a manger | page-05-sang-of-a-manger | crew singing; thought cloud of manger, crib, bed; "???" over narrator |
| 06 | 11–12 | I had learned all the Words | page-06-learned-all-the-words | crew singing indoors; notes drift to narrator |
| 07 | 13–14 | Away in a Manger #1 | page-07-away-in-a-manger-1 | starry Bethlehem night, star, baby in manger; small Zac singing; song verse |
| 08 | 15–16 | caroling down the next street | page-08-caroling-down-the-street | Zac walks away (back view); crew on snowy pencil street |
| 09 | 17–18 | Who's this Child | page-09-whos-this-child | narrator's thought bubble: golden stable, baby, animals |
| 10 | 19–20 | He's Back at my Door | page-10-back-at-my-door | snowy Zac singing at door; crew + snowman at window |
| 11 | 21–22 | His Hands were so Cold | page-11-hands-so-cold | Zac shivering; two steaming cocoa cups |
| 12 | 23–24 | Christmas Cake | page-12-christmas-cake | kitchen; iced Christmas cake with holly; Zac waves |
| 13 | 25–26 | Then He Taught Me | page-13-zac-taught-me | gingham tea table, cake slice, cocoa; manger thought cloud |
| 14 | 27–28 | The song spoke of Jesus | page-14-song-spoke-of-jesus | golden stable scene; thought cloud of three crosses at sunrise |
| 15 | 29–30 | The Fire's Warm Light | page-15-fires-warm-light | all four sing by a garlanded fireplace |
| 16 | 31–32 | Away in a Manger #2 | page-16-away-in-a-manger-2 | all four sing around the manger under the star; song verse |

## Characters

- **Zac**: fuzzy blue 3D puppet (Grover-like), round brown wood-rim glasses, pink ball nose, big open
  mouth, blue/white striped jumper, red Santa hat with cream fur trim and pom-pom, holds a folded
  kraft-paper carol sheet. Same puppet as `zac-is-back`.
- **Zeb** (green): small, shaggy lime-green fur ball of a puppet, orange nose, green/white striped
  jumper, teal boots. Usually peeks over things.
- **Zil** (yellow): curly yellow-mop puppet, pink bows, pink round glasses, pink polka-dot dress.
- **Zip** (pink): pink puppet, high pink pigtails with orange ties, orange nose, red/white striped top,
  red-and-green scarf on p04.
- The crew's names come from "There's Zeb and there's Zil and there's Zip" in doorway → window order.
  The prompts describe them by colour, so the assignment doesn't matter to the model.
- **Narrator** ("I"): never shows a face. Only the back of a dusty-pink spotted armchair, a charcoal
  flat cap, and round black glasses seen from behind. Same as in `zac-is-back`.
- **Baby Jesus**: swaddled in cream with a cream hood, eyes closed, asleep in a wooden manger of straw.

## Zac staged reveal

As in `zac-is-back`, pages 01–02 hold back Zac's face. On p01 only the Santa-hat tip, pom-pom and a
wisp of blue fur peek past the curtain. On p02 only one hand and a striped cuff show. The full
front-on reveal comes on p03.

## Style

Mixed media; do NOT unify the styles. The rooms and street are soft grey pencil sketch on warm white
paper, with flat pale-blue snowy skies. The characters are soft-rendered fuzzy 3D puppets. The props
are glossy 3D: cake, cocoa cups and carol sheets. The verse is pink hand-lettering. The nativity
inserts use their own looks: a painterly starry night (p07, p16), a sepia/golden storybook stable
(p09, p14), and a photo of three crosses (p14). The camera stays locked off, all motion is gentle,
and the clips are 10s long.

## Text

The verse is burned in. As in `slice-and-ice` / `i-like-earth`, the prompts tell Kling to keep every
letter frozen. If the clips warp the lettering (most at risk: p07 and p16, where the long song verse
sits over the sky, and p16, where the verse overlaps Zip's head), switch to the `zac-is-back`
clean-plate + srt approach.

Lettering differs from `book.txt` in two places: p08 has "boots **on** their feet!", and p12 has
"and topped it with icing, **then** sat down for tea."

## Audio sync

The read-aloud/sung track is `audio/Zac in a Santa Hat v5-VEED.mp3` (3:13). It is cut at the
silences between pages into `audio/page-NN-<slug>.mp3`. Cut times, audio lengths and clip lengths are
in `audio/pages.json`, and `animate.py` reads each page's `clip_seconds` from there (audio length
rounded up, clamped to Kling's 3–15 s). p01 also carries the spoken title. p16 carries the
invitation, the sung verse, "Amen" and the tail.

The prompts carry no sound direction, and `metadata.json` sets `"generate_audio": false`. Each prompt
has a **Timing** paragraph that ties its motion beats to when each line is heard.

Two pages run past the 15 s cap: p07 (28.4 s of audio) and p16 (49.2 s). They are prompted as slow
15 s clips and still need extending to fit the audio.

## Start/end frames (default)

Clips end on the spread rather than start on it. `build_start_frames.py` makes a "before" frame per
page in `images-start/` using FLUX Kontext, composited back only over the region that changes so the
lettering stays identical. `animate.py` then sends that as the start frame and the spread as the end
frame. Add each page to `PAGES` in that script with its removal prompt and mask shapes, and check the
frame before animating. p03 (Zac enters through the empty doorway) was the first.
