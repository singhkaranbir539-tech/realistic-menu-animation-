# The chickens that rode a rocket (1935)

80 s, 1920x1080, 30 fps, English narration (edge-tts `en-GB-RyanNeural`) with word-synced captions.
Through-line object: the mail rocket. Look: aged newsprint, burnt orange, river teal; every prop is modelled in Blender and turned into a paper cut-out.

## Script

| Scene | Length | Narration |
|---|---|---|
| 1 | 10 s | In June nineteen thirty-five, a rocket lifted off from a riverbank in India. Its passengers were a rooster, and a hen. |
| 2 | 8 s | The man behind it was Stephen Smith of Calcutta. He had been a policeman, a customs officer, and a dentist. |
| 3 | 10 s | But his real obsession was the mail. Where there was no bridge, letters crossed rivers by boat. Smith wanted them to cross by rocket. |
| 4 | 10 s | His first attempt flew from a ship toward a lighthouse. It exploded in midair. Somehow, almost every letter survived. |
| 5 | 10 s | So he kept going. In the Himalayan kingdom of Sikkim, his rockets carried tea, sugar, and cigarettes across a river. |
| 6 | 10 s | Then came Adam and Eve. Loaded in with one hundred eighty-nine letters, the two birds were fired across the Damodar River. |
| 7 | 8 s | And both of them survived. The birds reportedly lived out their days in a private zoo in Calcutta, safely on the ground. |
| 8 | 14 s | Smith launched around two hundred seventy rockets. Rocket mail never caught on. But rockets do carry passengers now. The chickens just went first. |

## Facts and sources

Checked through web-search extracts of these pages; the pages themselves could not be opened from the build machine.

| Claim | Source |
|---|---|
| 29 June 1935, rooster and hen, 189 rocketgrams, across the Damodar | [Wikipedia: Stephen Smith](https://en.wikipedia.org/wiki/Stephen_Smith_(aerospace_engineer)), [Indian Airmails](https://www.indianairmails.com/indian-rocket-mail.html) |
| Named Adam and Eve | [Smithsonian Air & Space](https://www.smithsonianmag.com/air-space-magazine/department-of-what-were-they-thinking-25283814/), [Maddy's Ramblings](https://maddy06.blogspot.com/2013/06/the-humble-telegram-and-lofty-rocket.html) |
| Both survived; private zoo in Calcutta (narration says "reportedly") | [Engadget via Yahoo](https://sg.news.yahoo.com/2019-02-02-the-history-of-rocket-mail-backlog.html), [SA Expeditions](https://www.saexpeditions.com/blog/post/from-1782-to-the-moon-a-brief-history-of-indias-space-program) |
| Policeman, customs officer, dentist | [Engadget](https://www.engadget.com/2019-02-02-the-history-of-rocket-mail-backlog.html) |
| 30 Sept 1934, ship to Saugor lighthouse, exploded, 140 of 143 letters recovered | [Engadget](https://www.engadget.com/2019-02-02-the-history-of-rocket-mail-backlog.html), [Kolkata and Surroundings](https://ekolkata.blogspot.com/2018/07/a-rocket-mail-to-sagar-light-house.html) |
| Sikkim, April 1935: tea, sugar, cigarettes | [Sikkim University thesis](https://dspace.cus.ac.in/jspui/bitstream/1/7866/1/Aastha%20Rai.pdf), [AstrotalkUK](https://astrotalkuk.org/indias-forgotten-rocketeer-2/) |
| About 270 launches, 1934-1944 (other sources say 250 to 300) | [Wikipedia: Stephen Smith](https://en.wikipedia.org/wiki/Stephen_Smith_(aerospace_engineer)) |

Illustrative, not documentary evidence: the bust is a faceless mannequin (no likeness of Smith), the ship, lighthouse, rocket livery, launch ramp and aviary are invented designs, and the birds rode inside the rocket, not on top of it. "First" in the last line means before people; other animals flew on rockets earlier.

## Credits

Map: Natural Earth 1:10m land (public domain). Fonts: Alfa Slab One, Special Elite (open licences, via Fontsource). Tools: Blender, HyperFrames, GSAP, edge-tts, NumPy/SciPy, ffmpeg. Music and effects are synthesized in `studio/sfx.py`.

## Rebuild

```bash
cd studio && npm ci
pip install bpy numpy scipy pillow edge-tts fonttools brotli
# convert the two woff2 fonts in scenes/assets to ~/.fonts/{alfa-slab-one,special-elite}.ttf
for p in rooster hen rocket open ship light bust police customs dentist boat modern tea sugar cigs coop palm ramp; do python3 props.py $p 64; done
python3 make_assets.py && python3 voice_words.py && python3 captions.py && python3 sfx.py
./render_all.sh 1 2 3 4 5 6 7 8 && ./finalize.sh
```

`make_assets.py` does not make `rocket_s.png` (a 190 px copy of `rocket.png`), the grain, dust and tape textures; they are committed. Check frames quickly with `python3 stage.py 4 && node snap.js 4 2.0 4.4`.
