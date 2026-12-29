# Night Isn't a Time. It's a Place.

59.5 s, 1080x1920, 30 fps, English narration (edge-tts `en-US-ChristopherNeural`, pauses tightened) with word-synced captions.
Through-line object: the sleeper's bed ("you"). The last frame cuts into the first, and the last word ("Because...") runs into the first line.

## Script

| Scene | Length | Narration |
|---|---|---|
| 1 | 5.5 s | Night isn't a time. It's a place. And every evening, you get dragged straight into it. |
| 2 | 5.5 s | Because night is just a shadow. Earth's shadow. And it's way bigger than you think. |
| 3 | 9.5 s | It stretches one point four million kilometers into space. More than three times farther than the Moon. And when the whole Moon flies into it, it turns red. |
| 4 | 8 s | So, can you outrun the night? At the equator, its edge races at sixteen hundred seventy kilometers an hour. Faster than sound. |
| 5 | 8 s | But Concorde was faster. Some flights left London after sunset, and passengers watched the sun come back up. In the west. |
| 6 | 5.5 s | Astronauts have it worse. The space station crashes through night about sixteen times a day. |
| 7 | 11 s | Now the best part. You can watch the shadow coming. Right after sunset, turn your back to the sun. See that dark blue band? That's Earth's shadow, climbing into the sky. |
| 8 | 6.5 s | Look tonight, and tell me if you catch it. It was never getting late. You were just moving. Because... |

## Facts and sources

Checked through web-search extracts of these pages; the pages themselves could not be opened from the build machine.

| Claim | Source |
|---|---|
| Earth's dark shadow (umbra) reaches about 1.4 million km | [EarthSky](https://earthsky.org/space/when-can-you-see-earths-shadow/), [Live Science](https://www.livescience.com/space/can-you-see-earths-shadow) |
| More than three times the Moon's distance: 1.4 million / 384,400 km = 3.6 | own arithmetic; [Ohio State lecture](https://www.astronomy.ohio-state.edu/gaudi.1/AST161/Unit2/lecture9.html) |
| A fully eclipsed Moon turns red | same lecture |
| Equator turns at about 1,670 km/h; sound at sea level is about 1,235 km/h | [Space.com](https://space.com/33527-how-fast-is-earth-moving.html) |
| Concorde left London after dark and the sun rose in the west; cruise about Mach 2 | [AOL / Yahoo](https://www.aol.com/news/twenty-years-concorde-final-flight-123106345.html), [Supercar Blondie](https://supercarblondie.com/concorde-flew-so-fast-passengers-could-see-sun-rising-on-an-evening-flight) |
| Space station: about 16 orbits, so about 16 nights, a day | [NASA](https://www.nasa.gov/image-article/year-space-crew-will-see-10944-sunrises-sunsets/) |
| The dark blue band low in the east after sunset is Earth's shadow, with the pink Belt of Venus above it | [Sky & Telescope](https://skyandtelescope.org/astronomy-blogs/the-belt-of-venus/), [EarthSky](https://earthsky.org/earth/when-can-you-see-earths-shadow) |

Illustrative, not to scale: in scene 3 distances along the shadow are to scale but widths are not; the sun, the station's orbit height and the bed are not. The shadow band needs a clear sky and a low eastern horizon, and fades within about 15 minutes.

## Credits

Images: NASA (Blue Marble, Sun, Moon PIA14011). Font: Bowlby One, Inter (open licences). Tools: Blender, HyperFrames, GSAP, edge-tts, NumPy/SciPy, ffmpeg. Music and effects are synthesized in `studio/sfx.py`.

## Rebuild

```bash
cd studio && npm ci
pip install bpy numpy scipy pillow edge-tts
for p in bed clock concorde iss; do python3 props.py $p 40; done
python3 make_assets.py && python3 voice_words.py && python3 trim.py && python3 captions.py && python3 sfx.py
./render_all.sh 1 2 3 4 5 6 7 8 && ./finalize.sh
```
