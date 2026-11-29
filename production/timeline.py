"""Shot-level timeline for 'INTERSTELLAR: Beyond Space and Time'.

Narration text is the brief's script after a fact-check pass. Edits are marked
in NARRATION_EDITS so the changes stay transparent.
"""

FPS = 30
DURATION = 240.0
SCENE_LEN = 12.0
XFADE = 0.8  # transition length (s)

# category tag shown in the corner of each scene
OBS, THEORY, MOVIE, SPEC = "OBSERVED SCIENCE", "THEORETICAL PHYSICS", "MOVIE RECONSTRUCTION", "SPECULATIVE / FICTION"

SCENES = [
    dict(n=1, title="Can We See the Fourth Dimension?", tag=None,
         overlay="BEYOND SPACE AND TIME",
         vo="Can we actually see the fourth dimension? What if time could bend, stretch, or become something we could explore? Interstellar imagined exactly that."),
    dict(n=2, title="Einstein Changed Reality", tag=OBS,
         overlay="1915  |  GENERAL RELATIVITY",
         vo="In 1915, Albert Einstein transformed physics. Gravity was no longer simply a force. Mass and energy curve spacetime, changing how objects move and how clocks measure time."),
    dict(n=3, title="Understanding the Fourth Dimension", tag=OBS,
         overlay="3 SPATIAL DIMENSIONS + TIME",
         vo="We experience three dimensions of space: length, width and height. Relativity combines them with time, into four-dimensional spacetime. Every event has a location, and a moment."),
    dict(n=4, title="Earth Is Dying", tag=MOVIE,
         overlay="INTERSTELLAR  |  2014",
         vo="In Interstellar, Earth's crops are failing. Cooper leaves his daughter Murph behind, and joins a mission to find humanity a new home beyond our solar system."),
    dict(n=5, title="The Wormhole Near Saturn", tag=THEORY,
         overlay="1935  |  EINSTEIN-ROSEN BRIDGE",
         vo="The crew finds a wormhole near Saturn. In 1935, Einstein and Nathan Rosen described a mathematical bridge. But traversable wormholes remain hypothetical. None has ever been observed."),
    dict(n=6, title="A Shortcut Through Spacetime", tag=THEORY,
         overlay="HYPOTHETICAL SPACE TRAVEL",
         vo="A traversable wormhole could, in theory, connect distant regions of spacetime. The film turns this possibility into a shortcut across the universe, far beyond any known technology."),
    dict(n=7, title="Gargantua", tag=MOVIE,
         overlay="GARGANTUA  |  SUPERMASSIVE BLACK HOLE",
         vo="Then comes Gargantua, a fictional supermassive black hole, modeled with guidance from physicist Kip Thorne. Its extraordinary appearance comes from gravity bending light."),
    dict(n=8, title="Anatomy of a Black Hole", tag=OBS,
         overlay="EVENT HORIZON  |  ACCRETION DISK  |  LENSING",
         vo="The event horizon is a boundary beyond which light cannot escape. Hot matter around it glows brilliantly, while gravitational lensing creates the black hole's dark shadow."),
    dict(n=9, title="Miller's Planet", tag=MOVIE,
         overlay="1 HOUR = 7 YEARS",
         vo="On Miller's planet, close to Gargantua, every hour equals seven years far away. Cooper's crew learns that their greatest enemy is not the ocean. It is time."),
    dict(n=10, title="Time Is Relative", tag=OBS,
         overlay="GRAVITATIONAL TIME DILATION",
         vo="Gravitational time dilation is real. Clocks on different paths through spacetime record different elapsed times. But the film's sixty-thousand-fold ratio needs a very rapidly spinning black hole."),
    dict(n=11, title="Real Experimental Evidence", tag=OBS,
         overlay="1971  |  ATOMIC CLOCK EXPERIMENT",
         vo="In 1971, scientists flew atomic clocks around the Earth, and measured the difference. Today, GPS satellites must correct for relativity. Time dilation is not science fiction."),
    dict(n=12, title="When Black Holes Collide", tag=OBS,
         overlay="2015  |  GW150914",
         vo="In 2015, LIGO detected gravitational waves from two merging black holes. Ripples in spacetime itself, confirming another extraordinary prediction of Einstein's theory."),
    dict(n=13, title="The First Real Black Hole Image", tag=OBS,
         overlay="2019  |  M87*        2022  |  SAGITTARIUS A*",
         vo="In 2019, the Event Horizon Telescope revealed the first image of a black hole's shadow. In 2022, it imaged the black hole at our galaxy's center. Gargantua had real cosmic cousins."),
    dict(n=14, title="Cooper's Sacrifice", tag=MOVIE,
         overlay="THE POINT OF NO RETURN",
         vo="To give Brand a chance to finish the mission, Cooper sacrifices himself, descending toward Gargantua, into a region from which no signal can return."),
    dict(n=15, title="Inside the Event Horizon", tag=THEORY,
         overlay="NO DIRECT OBSERVATIONS FROM INSIDE",
         vo="A massive enough black hole might let an astronaut cross the horizon without being torn apart. But escape is impossible, and what lies deeper inside remains unknown."),
    dict(n=16, title="The Tesseract", tag=SPEC,
         overlay="THE TESSERACT  |  FICTIONAL STRUCTURE",
         vo="Instead of destruction, Cooper finds a tesseract. The film imagines a higher-dimensional structure, where moments in Murph's bedroom become places he can reach."),
    dict(n=17, title="Fourth Dimension Versus Fifth Dimension", tag=THEORY,
         overlay="4D SPACETIME  ≠  FOUR SPATIAL DIMENSIONS",
         vo="Time is the fourth coordinate of ordinary spacetime. A mathematical tesseract has four spatial dimensions. The movie goes further, imagining beings who move through a fifth."),
    dict(n=18, title="The Watch and the Message", tag=SPEC,
         overlay="SPECULATIVE SCIENCE FICTION",
         vo="Cooper uses gravity to send quantum data through Murph's watch. It is the emotional heart of the film. But sending messages into the past remains unproven."),
    dict(n=19, title="Humanity Beyond Earth", tag=MOVIE,
         overlay="SCIENCE INSPIRES POSSIBILITY",
         vo="Murph's breakthrough saves humanity. Rotating space habitats have a real scientific basis. But the gravity breakthrough, and Cooper's return, belong to the film's imagined future."),
    dict(n=20, title="The Universe Is Stranger Than Fiction", tag=OBS,
         overlay="THE UNKNOWN IS STILL WAITING",
         vo="Black holes are real. Time dilation is real. Higher dimensions remain an open question. And the universe may be stranger than anything we can imagine."),
]

for s in SCENES:
    s["start"] = (s["n"] - 1) * SCENE_LEN
    s["end"] = s["start"] + SCENE_LEN

NARRATION_EDITS = {
    3: "Shortened for pacing; meaning unchanged.",
    8: "'to distant observers' dropped for pacing; horizon vs shadow distinction is shown on screen.",
    10: "States the ratio (~61,000x) explicitly instead of only 'extreme ratio'.",
    12: "Condensed for pacing.",
    14: "'ordinary signals' -> 'no signal': nothing escapes from inside a horizon classically.",
    15: "'under classical relativity' moved to on-screen label to fit the 12 s slot.",
    17: "Condensed for pacing.",
    18: "'inside a black hole into the past' condensed to 'into the past'.",
    20: "Dropped the film reference in the final line for a cleaner ending.",
}
