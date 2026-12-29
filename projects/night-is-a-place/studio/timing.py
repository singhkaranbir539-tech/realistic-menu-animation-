"""Scene lengths in seconds (on the 120 BPM grid), start times and per-scene voice delay."""
DUR = [5.5, 5.5, 9.5, 8, 8, 5.5, 11, 6.5]
START = [sum(DUR[:i]) for i in range(len(DUR))]
TOTAL = sum(DUR)
DELAY = [0.0] + [0.10] * 7
