# Zac with a Basket

Easter picture book by Andrew Abel, the third Zac book after `zac-is-back` and `zac-in-a-santa-hat`.
An Easter-egg hunt: Zac leaves the narrator a basket, a note and a clue; Zeb, Zil and Zip fill their
baskets while the narrator finds nothing, until he climbs a tree for a golden egg that is empty. Zac pops
up: the best egg of all, like Jesus's empty tomb. Tea and Simnel cake in the garden; a slice is saved for
the reader, and one last egg is hidden on the final spread.

Book source (art decisions, layout, characters): `~/github/poemtobook/zacwithabasket/book.md`.

## Source images

11 spreads. The lettered slides are `poemtobook/zacwithabasket/build/slides/NN-spread-NN.png`
(3400x1700, 2:1, KG Miss Kindergarten verse in pink #c2477f burned in), built from the clean
1536x1024 art in `poemtobook/zacwithabasket/images/spread-NN.png` + `layout.json`.
`build_frames.py` letterboxes the slides to 1920x1080 `images/page-NN-<slug>.jpg` (white bands,
as chosen for Santa Hat). Rerun it if the book's layout changes.

## Page map

| ID | Stanza | Prompt stem | Scene (end frame = the spread) |
|----|--------|-------------|-------------------------------|
| 01 | 1  | page-01-birds-and-bees      | hand-drawn room; door open, basket + note + clue on step, tuft of Zac's blue fur at the door edge; spring clip art in the window; narrator's cap over the pink armchair |
| 02 | 2  | page-02-note-and-clue       | narrator's hands hold the note (eggs) and clue (gate) cards; right: his hand lifts the basket at the open door, garden gate beyond |
| 03 | 3  | page-03-by-the-gate         | Zeb hops by the open gate; Zil and Zip skip in waving notes; narrator's hand with empty basket |
| 04 | 4  | page-04-one-two-three       | Zeb 1 egg (flower bed), Zil 2 (shed), Zip 3 (tree roots); narrator's hand holds up his empty basket |
| 05 | 5  | page-05-goodies-galore      | the three sit with opened plastic eggs spilling sweets; right: narrator's hand parts the reeds by the pond and wall |
| 06 | 6  | page-06-up-a-tree           | friends with full baskets, tipped-over flowerpot; narrator behind the tree trunk, cap/glasses peeking, hand on the golden egg |
| 07 | 7  | page-07-empty-egg           | narrator's hands open the empty golden egg; Zac pops up behind the wall with his basket |
| 08 | 8  | page-08-jesus-tomb          | Zac explains, golden egg in narrator's hand; thought bubble of the empty tomb at sunrise |
| 09 | 9  | page-09-simnel-cake         | the four walk back to the cottage (narrator's hand with basket); garden table with the whole Simnel cake and tea set |
| 10 | 10 | page-10-zac-baked-it        | Zac in apron cuts the cake; tea round the table; small tomb thought bubble |
| 11 | 11 | page-11-slice-saved-for-you | all four round the table, half cake left, empty chair with a slice for the reader, tea poured by the narrator's hand; ONE hidden egg under the front-left chair |

## Characters (from book.md)

- **Zac**: sky-blue shaggy fur sticking up on top, big round tan/rose-gold glasses, ping-pong-ball eyes,
  round pink nose, wide open smile, blue four-fingered hands, blue-and-cream striped top, brown boots.
  Apron on 10–11. Basket with a pale-blue bow.
- **Zil**: golden-yellow fur, halo of golden-orange curls, pink bows, pink round glasses, pink polka-dot dress.
- **Zip**: bubblegum-pink fur, two pigtails with orange-red bobbles, pink-and-white striped top.
- **Zeb**: green fuzzy fur, round fluffy head, peach nose, teal-and-pale-green striped top, teal boots. Zip's little brother.
- **Narrator**: never his face, never full body. Only hands in navy cardigan sleeves, the charcoal flat cap
  and bald head over the armchair, or cap/glasses peeking round the tree trunk (p06).

## Zac staged reveal

As in the earlier books, Zac is held back: p01 shows only a tuft of blue fur at the door edge; he is
absent from 02–06 (only his notes); the full reveal is p07, when he pops up from behind the wall.
Prompts for 01–06 must never let Zac appear.

## Style

Mixed media, do NOT unify: crude black brush-pen line drawings on white (ragged, doubled, uneven lines,
no shading) for the house, garden, furniture; full-colour soft 3D plush puppets; colour clip-art props
(baskets, plastic two-part eggs, sweets, cards, cake, tea set, the pink spotted armchair, birds, bees,
butterfly, daffodils). The tomb thought bubbles (p08, p10) are a warm golden storybook painting.
Camera locked off; gentle motion; 10 s clips by default.

## Text

The verse is burned in, the frozen-text approach used for Santa Hat: every prompt tells Kling to keep the
lettering crisp and still. Where a start frame copies the previous spread, the old verse fades out and
the new verse fades in. Pages at risk of warping: p06 (words beside the tree trunk where the narrator
climbs), p08 (words under the bubble), p11 (tilted "Just look!" trail).

## Start frames (default: end on the spread, see memory feedback_start_end_frames)

Proposed "before" states, to be built in `images-start/` (Kontext crop edits or deterministic fills,
composited only where pixels change so the lettering stays identical). Show the user before spending on Kling.

| ID | Before state | How |
|----|--------------|-----|
| 01 | no blue tuft at the door edge; birds and bees elsewhere | erase tuft (fill white); Kling brings the tuft in at the end |
| 02 | right: basket still on the doorstep, no hand | Kontext crop on the right page |
| 03 | gate path empty: no Zeb, Zil or Zip | Kontext crop removals (line art behind them) |
| 04 | eggs still hidden in the bed / by the shed / at the roots, hands empty | Kontext crop |
| 05 | eggs closed in their hands, no sweets spilled; right: no hand in the reeds | Kontext crop |
| 06 | no narrator in the tree (no cap, glasses or hand); golden egg alone in the fork | Kontext crop; he climbs into view |
| 07 | egg closed in his hands; wall empty (no Zac, no basket) | Kontext crop; Zac pops up |
| 08 | no thought bubble or trailing dots | deterministic white fill; the bubble grows from Zac's head |
| 09 | no puppets on the left path | Kontext crop; they walk in |
| 10 | no small thought bubble; cake still whole | white fill for the bubble; cake via Kontext (optional) |
| 11 | teapot and hand not there; reader's cup empty | Kontext crop; the hand pours |

## Audio sync

No narration yet. When the read-aloud mp3 arrives, put it in `audio/`, split it per page at the stanza
breaks into `audio/page-NN-<slug>.mp3`, and write `audio/pages.json` (as in `zac-in-a-santa-hat`).
Every spread here carries a full 4-line stanza, so most pages will run ~12–18 s; any page over Kling's
15 s cap gets split a/b (left page / right page lines), e.g. `page-09a`, `page-09b`.
