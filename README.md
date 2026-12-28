# Sssspellbound

A grade 2 spelling game. Plain JavaScript with no build step. Serve the folder (for example `python3 -m http.server`) and open `index.html`. Opened straight from disk, the game works but the recordings do not load.

| File | What it holds |
| --- | --- |
| `words.js` | The game's name, all words, sentences, rule stories and starting prizes. Never change a level's id, because saved progress uses it. |
| `core.js` | Saving, word records, sound, the keyboard and moving between screens |
| `games.js` | Potion, snake, crossword and the from-memory duel |
| `arcade.js` | Bonus games |
| `screens.js` | Home, map, stories, results, rewards and the report for grown-ups |
| `snake3d.js` | Sssid, his skins, hats and reactions |
| `art.js` | Flat drawings |
| `voice/`, `voice.js` | Recordings, and where each clip starts. Made by `tools/` |
| `tools/voice.py`, `tools/sfx.py` | Make the recordings and sound effects. Run them again after changing words or stories |
| `three.min.js` | three.js r128, MIT licence |

The recorded voice is made with Kokoro 82M (Apache 2.0), British voice `bf_emma`. To use a person's voice instead, replace the files in `voice/` and the times in `voice.js`.

A word turns golden after it is spelt right from memory on three different days. A third miss leaves the word for another day.

Play starts with quick checks of 50 grade 1 words. A check with 4 of 5 right skips that lesson, and anything lower teaches it first. Then come 230 grade 2 words in 23 levels, including four levels of heart words (common words with a part that breaks the rules).

Progress is saved in the browser. When the page runs as a Claude artifact, it is also saved to the signed-in account.
