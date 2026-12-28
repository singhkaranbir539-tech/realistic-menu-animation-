# How fast are you moving right now? — production pack

| | |
|---|---|
| Angle | You are sitting perfectly still, and moving faster than any bullet. So why can't you feel it? |
| Through-line objects | a teal armchair (you) and a speedometer that climbs until its glass cracks |
| Look | mixed paper collage: 3D props rendered in Blender, NASA photography, torn paper, marker ink |
| Format | 60 s, 9:16, 1080x1920, 30 fps, 6 scenes x 10 s, last shot returns to the first so it loops |
| Narrator | Christopher (edge-tts, en-US-ChristopherNeural) |

## Script

1. Sit perfectly still. Right now, you are moving faster than any bullet ever fired. You just can't feel it.
2. Start small. At the equator, Earth's spin carries you at sixteen hundred seventy kilometers an hour. Faster than sound.
3. Meanwhile, Earth races around the Sun at one hundred seven thousand kilometers an hour. That's New York to London in three minutes.
4. And the Sun isn't parked either. It drags us around the Milky Way at roughly eight hundred thousand kilometers an hour.
5. So why don't you feel it? Because your body only notices changes in speed. And this ride is almost perfectly smooth.
6. Measured against the oldest light in the universe, you've traveled twenty thousand kilometers since this video began. Still sitting still?

## Facts

| Claim | Basis |
|---|---|
| 1,670 km/h at the equator | 40,075 km circumference / 23.93 h. [Space.com](https://space.com/33527-how-fast-is-earth-moving.html), [Universe Today](https://www.universetoday.com/articles/how-fast-does-the-earth-rotate) |
| 107,000 km/h around the Sun | [Space.com, citing Cornell](https://space.com/33527-how-fast-is-earth-moving.html) |
| New York to London in 3 min | 5,571 km great circle / 107,000 km/h = 3.1 min |
| ~800,000 km/h, 230-million-year lap | NASA pages give [720,000](https://science.nasa.gov/sun/facts) to [828,000 km/h](https://solarsystem.nasa.gov/?p=389055), so the script says "roughly" |
| ~20,000 km since the video began | Sun vs CMB 369.82 km/s ([Planck 2018](https://arxiv.org/pdf/1807.06205)) x 55.6 s = 20,560 km |

Calculated or general knowledge, not looked up: speed of sound 1,235 km/h (sea level, 20 °C), jet crossing about 7 h.

## Image credits

Earth: NASA Blue Marble. Sun: NASA/SDO (GSFC_20171208_Archive_e002035, recoloured from blue). Milky Way: NASA/JPL-Caltech artist's concept (PIA10748). Oldest light: ESA/Planck Collaboration (PIA16873). Coastlines: Natural Earth. Starfield: Hubble/ESA deep field.

## Rebuild

`cd studio && npm ci && pip install bpy edge-tts scipy pillow numpy`, then
`props.py <name>` (Blender) → `make_assets.py` → `voice_words.py` → `captions.py` → `sfx.py` → `render_all.sh 1 2 3 4 5 6` → `finalize.sh`.
