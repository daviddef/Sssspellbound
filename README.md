# Sssspellbound

A spelling adventure for grade 2 children: 20 levels, 200 words in Australian spelling, and one snake.

Open `index.html` in a browser. There is no build step.

| File | What it holds |
| --- | --- |
| `words.js` | The game's name, worlds, word list, rule stories and starting prizes. Change content here. |
| `art.js` | Snake, hats, monsters and scenery, as SVG |
| `core.js` | Saving, voice, sounds, word records and navigation |
| `games.js` | Potion, snake, crossword and monster duel |
| `arcade.js` | Bonus side games |
| `screens.js` | Map, levels, stories, spell book, prizes and grown-ups' page |

## How words progress

Spelling a word from memory in a duel turns it blue. It comes back for review after 1 day, then 3, and turns golden after three correct days. Golden words unlock the real prizes that a grown-up sets.

Progress is saved in the browser. When the page runs as a Claude artifact, it is also saved to the signed-in account.
