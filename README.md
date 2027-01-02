# Sssspellbound

A spelling game for children in Years 1 to 5. Plain JavaScript with no build step. Serve the folder (for example `python3 -m http.server`) and open `index.html`. Opened straight from disk, the game works but the recordings do not load.

| File | What it holds |
| --- | --- |
| `words.js` | The game's name, all spelling words, sentences, rule stories and starting prizes. Never change a level's id, because saved progress uses it. |
| `speech.js` | Speech targets for sh, ch and the two th sounds, kept apart from the spelling book. The mouth tips have not been checked by a speech pathologist. |
| `core.js` | Saving, players, word records, sound, the keyboard and moving between screens |
| `arcade.js` | The three side games (Sky Slither, Gem Rain, Wall Whacker) and the games page |
| `sync.js` | Match my devices: locks the progress and keeps it the same on two devices |
| `tools/sync/` | The online store for it (a Cloudflare Worker and D1), with `deploy.py` |
| `slither.js` | The snake game: Sssid follows the finger and swallows the letters in order |
| `toot.js` | Sssid's Fart Back: bonk the monkeys that hold the letters, from Monkey Madness |
| `line.js` | Sssid's One Line: draw one thin line freely on an open board through the letters, without crossing it, from TraceLine! |
| `dig.js` | Sssid's Big Dig: tunnel to the letters while moles chase, in the spirit of old digging arcade games |
| `games.js` | Potion, sneeze scramble (drag the letters into order), crossword and the from-memory duel |
| `screens.js` | Home, map, stories, results, the egg and babies, rewards, and the word tracker, the teacher's words, practice sheet and report for grown-ups |
| `why.js` | What went wrong in a try, in one line, the page that shows it, and Feed the monsters |
| `write.js` | Write it down: Sssid reads a silly sentence and the child writes all of it. `SILLY` holds the sentences, which only use words on the list |
| `duo.js` | Play together: two players take turns, each with words from their own level |
| `mine.js` | A grown-up's own school words, with recordings of their voice kept on the device |
| `sleuth.js` | Word detective (build words from parts) and Find the mistake, for older children |
| `prizes.js` | Real rewards a grown-up sets, the three ways to win one, and the ticket |
| `talk.js` | Say it with Sssid, memory match, and Sssid's hidden board: sound practice for sh, ch and both th sounds. Real sound recordings only, packed by `tools/sounds.py`. A missing sound or a copied speech word is said by a grown-up, never by a computer voice. |
| `snake3d.js` | Sssid, his skins, hats and reactions, his eggs and the babies |
| `alive.js` | Words that come alive: which words have a little 3D scene, and the scenes. To add a word, put it in the list beside a scene |
| `outfits.js` | The ten whole outfits: clothes, 3D pieces, how each one moves while he waits, and its own big move. Names, prices and the word families that win three of them are in `FITS.out`, `OUTACT` and `FAMILY` in `art.js` |
| `scene.js` | The living places: moving water, trees and sky, day turning to night, and the animals that cross. `LIVE` says who lives where |
| `art.js` | The monster and place pictures, small flat drawings, and the babies' names, tricks and colours |
| `toon.js`, `toon.css` | The cartoon look, on unless a child picks Real: the drawn places, their day, evening and night colours, the buttons and icons. `tools/toonify.py` makes the cartoon copies of the rendered pictures |
| `img/` | Pictures of the 115 monsters (`m`), their blinking and shouting faces five to a file (`x`), eight places (`w` wide, `p` tall), each by day, at sunset (`e`), at night (`n`) and with a mask of what moves (`k`), snake boards (`b`), rocks (`r`), animals (`a`, eight steps side by side) and the cauldron (`c0`). An `x` after a monster's number is its blink and surprise faces side by side. Made by `tools/` |
| `voice/`, `voice.js` | Recordings, and where each clip starts. Made by `tools/` |
| `tools/voice.py`, `tools/sfx.py` | Make the recordings and sound effects. Run them again after changing words or stories |
| `tools/monsters.py`, `tools/worlds.py`, `tools/critters.py`, `tools/monkeys.py`, `tools/props.py`, `tools/icons.py`, `tools/pack.py` | Model and render the pictures with Blender, then shrink them into `img/` |
| `sw.js`, `manifest.webmanifest`, `icons/` | The Home Screen icon, and playing without internet |
| `tools/offline.py` | Lists every file in `sw.js`. **Run it last, after changing any file**, or devices keep the old version |
| `fonts/` | Andika and Grandstander (Open Font License), Latin letters only |
| `three.min.js` | three.js r128, MIT licence |

The recorded teaching voice is made with Kokoro 82M (Apache 2.0), British voice `bf_emma`. Sssid's jokes, write-it-down sentences and short reactions use British `bm_fable`, kept lower than the teaching voice. Queen Coco says her marketplace line in `bf_alice`. Settings can switch the teaching voice to British `bf_isabella`, recorded the same offline way into `voice/alt/` with times in `voice-alt.js`. Sssid, Queen Coco and letter sounds stay on the default recordings. To use a person's voice instead, replace the files in `voice/` and the times in `voice.js`.

The pictures are rendered ahead of time, so a phone only has to show them. To make them again, install `bpy==5.3.1` and Pillow with Python 3.13, then run (about an hour and a half on four cores):

```
python tools/monsters.py mon 440 24
python tools/worlds.py big 1000 20
python tools/worlds.py big 720 20 30 31 32 33 34 35
python tools/worlds.py small 640 32 10 11 12 13 14 15
python tools/worlds.py small 160 32 20 21 22 23 24 25
python tools/worlds.py small 480 32 40
python tools/critters.py crit 200 24
python tools/icons.py icons 440 32
python tools/pack.py mon big small crit
```

A word turns golden after it is spelt right from memory on three different days. A third miss leaves the word for another day. The snake game tests steering as well as spelling, so nothing that happens in it counts as a miss.

Three finished games make Sssid's egg ready, and it hatches into a baby snake to keep. One egg hatches a day. An egg never spoils, so a missed day costs nothing. The babies come in the order of `BABIES` in `art.js`; only add to the end of that list, or babies already hatched will change.

## Which words come up

`choose` in `core.js` picks the words for every game: words not seen today first, then up to 40% older words that need another go. A level is passed when 70% of its words are solid, and its progress adds up over days. A level that is not passed waits its turn while the next ones open, and `playNext` never picks the same game twice in a row when there is another choice.

The clock is off until a child taps it. Running out of time never counts as a mistake.

In the monster duel and Today’s 5, a child can choose “Say it, then spell”. They hear the word, say it out loud, a grown-up or the child taps that they said it, then they spell. There is no microphone and no speech score. Speaking practice does not change the spelling record, golden words, or the report. The screen says it is practice, not a speech check.

Year 1 play prefers a shorter path: hear the word, see the picture or sentence, spell a short word, then hear the word again. Write it down still offers the whole sentence for children who are ready. Play does not send a Year 1 child into full-sentence writing.

See every word, the teacher’s word list, and sharing the report sit behind the same times-table question as Settings. The map and the level screen show each level’s full title, with the short code and level number kept secondary.

Each child has a school year, set when they are added or under Grown-ups, Settings. Play starts with quick checks of the words from the year before (Years 3 and 4 for a Year 5 child), three levels at a time. A level is skipped when its three words are all right first go, and taught when they are not. The map and word book show the levels from there up to the year after the child's own.

There are 1164 words in 115 levels: 359 in Year 1, 290 in Year 2, 180 in Year 3, 157 in Year 4 and 178 in Year 5. Years 1, 2 and the start of Year 3 follow the family's own plan. The rest are picked to practise the spelling skills that the Australian Curriculum (version 9) sets for Years 3 to 5: prefixes and suffixes, rules for adding endings, homophones, less common letter patterns, plurals and word origins. The Sound Waves scope and sequence helped to place each pattern in a year. The first two years also cover five school lists: Little Learners Love Literacy heart words (stages 1 to 6), Mrs Learning Bee set 4, the InitiaLit tricky words, and the University of Florida (UFLI) heart word cards. `ORDER` in `words.js` sets the order.

Progress is saved in the browser. When the page runs as a Claude artifact, it is also saved to the signed-in account. Elsewhere, Settings under Grown-ups can save a copy to a file and load it again.

## Players

Each child has their own save. The first player's save keeps the original storage key, so older progress carries on and an older version of the game can still read it. With one player nothing extra shows. With two or more, the game opens on "Who is playing?".

## Playing without internet

On a website, `sw.js` keeps the game on the device. The Home Screen version also fetches every recording (about 25 MB in all). A new version downloads only the files that changed, and takes over at the home screen, never in the middle of a game. On iPhone the Home Screen version does not share progress with Safari, so Settings explains how to move it with a copy. None of this runs inside Claude. To try it on your own computer, open `index.html?offline`.
