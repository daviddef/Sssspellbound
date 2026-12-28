# Sssspellbound

A spelling adventure for grade 2 children, in Australian spelling. One Play button always picks the next step.

It starts with quick checks of 50 grade 1 words. A check with 4 of 5 right skips that lesson; anything lower teaches it first. Then come 230 grade 2 words in 23 levels, including four levels of heart words (common words with a part that breaks the rules).

Open `index.html` in a browser. There is no build step.

| File | What it holds |
| --- | --- |
| `words.js` | The game's name, worlds, word list, rule stories and starting prizes. Change content here. |
| `art.js` | Snake, hats, monsters and scenery, as SVG |
| `core.js` | Saving, voice, sounds, word records and navigation |
| `snake3d.js` | Sssid in 3D and his reactions to right and wrong answers |
| `three.min.js` | Three.js r128 (MIT), which draws him |
| `games.js` | Potion, snake, crossword and monster duel |
| `arcade.js` | Bonus side games |
| `screens.js` | Home, map, levels, stories, spell book, prizes and grown-ups' page |

## How words progress

Spelling a word from memory in a duel turns it blue. It comes back for review after 1 day, then 3, and turns golden after three correct days. Golden words unlock the real prizes that a grown-up sets.

To use recorded voices, add clips to `CLIPS` in `words.js`. Words without a clip use Claude's voice, or the best voice on the device.

Level ids in `words.js` must not change, because saved progress uses them.

Progress is saved in the browser. When the page runs as a Claude artifact, it is also saved to the signed-in account.
