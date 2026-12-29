"""Scene lengths in seconds (whole 2 s bars at 120 BPM) and their start times."""
DUR = [10, 10, 10, 8, 10, 10, 10, 14]
START = [sum(DUR[:i]) for i in range(len(DUR))]
TOTAL = sum(DUR)
