# Bombay Time: the city that kept its own clock

82 s, 1920x1080, 30 fps, English narration (edge-tts `en-GB-RyanNeural`) with word-synced captions.
Through-line object: the clock. Every dial shows real relative times: standard-time clocks run 39 minutes ahead of Bombay-time ones.

## Script

| Scene | Length | Narration |
|---|---|---|
| 1 | 10 s | For half a century, two clocks stared at each other across one Bombay square. And they never agreed. They were thirty-nine minutes apart. |
| 2 | 10 s | The British wanted one time for all of India, set by a line through the middle. But the sun reaches Bombay thirty-nine minutes later. |
| 3 | 10 s | They had tried this before. In eighteen eighty-one, the governor put Bombay's offices on Madras time, half an hour ahead of its own sun. |
| 4 | 8 s | Then came the fight over the university clock tower. The government would pay for its lights, but only if it showed Madras time. |
| 5 | 10 s | The university voted for Bombay time. So the government pulled its lamp money. But by eighteen eighty-three, the governor had backed down. |
| 6 | 10 s | In nineteen oh six, they tried again, across India. At one Bombay mill, two thousand workers gathered, and the timekeeper's office was wrecked. |
| 7 | 10 s | The city's own clocks held out for decades. Only in nineteen fifty-five were their hands finally pushed forward, thirty-nine minutes. |
| 8 | 14 s | But Bombay time never quite died. The city's Parsi fire temples still keep it for their rituals. After all, nobody ever convinced the sun. |

## Facts and sources

Checked through web-search extracts of these pages; the pages themselves could not be opened from the build machine.

| Claim | Source |
|---|---|
| Two clocks across one square, about 39 minutes apart, for half a century | [Atlas Obscura](https://www.atlasobscura.com/articles/bombay-time), [Wikipedia: Bombay Time](https://en.wikipedia.org/wiki/Bombay_Time) |
| Indian Standard Time adopted 1 January 1906, set by the 82.5 E meridian | [Wikipedia: Indian Standard Time](https://en.wikipedia.org/wiki/Indian_Standard_Time) |
| 39 minutes: (82.5 - 72.83 degrees) x 4 minutes = 38.7 | own arithmetic; sources give 38 min 50 s to 39.5 min |
| December 1881: Governor Fergusson puts government offices on Madras time; reversed in 1883 | [Aeon](https://aeon.co/ideas/how-time-stopped-circling-and-percolating-and-started-running-on-tracks), [Scroll](https://scroll.in/article/936995/from-bombay-to-france-the-idea-of-time-has-undergone-many-transformations) |
| Madras time was half an hour ahead: (80.28 - 72.83) x 4 = 29.8 minutes | own arithmetic; one web extract says "about 40 minutes", which does not fit the longitudes |
| University clock tower: lighting money tied to Madras time, Senate votes for Bombay time, government withdraws its share | [Zeyaur Rahman](https://zeyaurrahmanshah.substack.com/p/when-the-sun-yielded-time-to-railways), [Imperial Standard Time, EJIL](https://academic.oup.com/ejil/article/29/4/1197/5320185) and [Aeon](https://aeon.co/ideas/how-time-stopped-circling-and-percolating-and-started-running-on-tracks) (accounts differ on whether the vote was a referendum or a Senate vote; one says the clock kept Madras time until 1883) |
| January 1906: more than 2,000 workers at the Jacob Sassoon Mill, timekeeper's office vandalised | [Hatice Yildiz, Oxford](https://ora.ox.ac.uk/objects/uuid:6e20dbeb-5574-438e-9675-52ff16bdd024/files/m93a005bff95717594ead10b37c5c1dcc), [Journal of Social History](https://academic.oup.com/jsh/article/54/1/206/5476245) |
| City clocks moved forward in 1955 | [Shekhar Krishnan](https://shekhar.cc/2017/01/bombay-time/), [Live History India](https://www.livehistoryindia.com/story/eras/indian-standard-time) (Atlas Obscura says "early 1950s") |
| Parsi fire temples still use Bombay Time for rituals | [Robb Report India](https://www.robbreportindia.com/travel/india/time-after-time), [Wikipedia: Bombay Time](https://en.wikipedia.org/wiki/Bombay_Time) |

Illustrative, not documentary evidence: all buildings are invented designs, the governor is a faceless mannequin (no likeness), the ballot box stands for a Senate vote, and the collapsing office exaggerates what sources call vandalism. The map shows coastlines only, no borders.

## Credits

Map: Natural Earth 1:10m land (public domain). Fonts: Alfa Slab One, Special Elite (open licences, via Fontsource). Tools: Blender, HyperFrames, GSAP, edge-tts, NumPy/SciPy, ffmpeg. Music and effects are synthesized in `studio/sfx.py`.

## Rebuild

```bash
cd studio && npm ci
pip install bpy numpy scipy pillow edge-tts fonttools brotli
# convert the two woff2 fonts in scenes/assets to ~/.fonts/{alfa-slab-one,special-elite}.ttf
for p in dial_a dial_b watch tower station hall loco gov lamp coins ballot mill work_a work_b work_c office temple; do python3 props.py $p 64; done
python3 make_assets.py && python3 voice_words.py && python3 captions.py && python3 sfx.py
./render_all.sh 1 2 3 4 5 6 7 8 && ./finalize.sh
```

`palm.png`, `bank.png`, the puffs, grain and dust textures come from `../rocket-chickens`; they are committed.
