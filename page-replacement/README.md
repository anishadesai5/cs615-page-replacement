# Page Replacement Simulator (CS 615)

Compares FIFO, LRU, Optimal and Clock (Second Chance) by page faults and hit ratio.

## Requirements
Python 3.8+. No third-party packages.

## Run
```
python simulator.py                                   # Belady string, 3 and 4 frames
python simulator.py --refs "7 0 1 2 0 3" --frames 3 --trace
python simulator.py --workload locality --frames 3 4 5 6 8 --csv results.csv
```
Workloads: `belady`, `random`, `locality`, `loop` (fixed seed, so results are reproducible).

## Test
```
python -m unittest discover -s tests -t .
```

## Limitations
Simulates a single process with demand paging. Dirty pages, I/O cost and thrashing are not modeled.

## AI disclosure
The code, tests and README were drafted with Claude (Anthropic).
