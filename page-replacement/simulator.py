"""Page replacement simulator: FIFO, LRU, Optimal and Clock (Second Chance).

Standard library only. Run `python simulator.py --help` for options.
"""
import argparse
import csv
import random
import sys
from collections import OrderedDict, deque


def fifo(refs, frames):
    """Evict the page that has been in memory the longest."""
    memory, queue, faults, history = set(), deque(), 0, []
    for page in refs:
        fault = page not in memory
        if fault:
            faults += 1
            if len(memory) == frames:
                memory.remove(queue.popleft())
            memory.add(page)
            queue.append(page)
        history.append((page, tuple(queue), fault))
    return faults, history


def lru(refs, frames):
    """Evict the least recently used page."""
    memory, faults, history = OrderedDict(), 0, []
    for page in refs:
        fault = page not in memory
        if fault:
            faults += 1
            if len(memory) == frames:
                memory.popitem(last=False)
            memory[page] = None
        else:
            memory.move_to_end(page)
        history.append((page, tuple(memory), fault))
    return faults, history


def optimal(refs, frames):
    """Evict the page whose next use is farthest away (needs future knowledge)."""
    memory, faults, history = [], 0, []
    for i, page in enumerate(refs):
        fault = page not in memory
        if fault:
            faults += 1
            if len(memory) < frames:
                memory.append(page)
            else:
                future = refs[i + 1:]
                victim = max(
                    range(frames),
                    key=lambda s: future.index(memory[s]) if memory[s] in future else len(future),
                )
                memory[victim] = page
        history.append((page, tuple(memory), fault))
    return faults, history


def clock(refs, frames):
    """FIFO with a reference bit that gives recently used pages a second chance."""
    memory, bits, where, hand, faults, history = [], [], {}, 0, 0, []
    for page in refs:
        fault = page not in where
        if not fault:
            bits[where[page]] = 1
        else:
            faults += 1
            if len(memory) < frames:
                where[page] = len(memory)
                memory.append(page)
                bits.append(1)
            else:
                while bits[hand]:
                    bits[hand] = 0
                    hand = (hand + 1) % frames
                del where[memory[hand]]
                memory[hand], bits[hand], where[page] = page, 1, hand
                hand = (hand + 1) % frames
        history.append((page, tuple(memory), fault))
    return faults, history


ALGORITHMS = {"FIFO": fifo, "LRU": lru, "Optimal": optimal, "Clock": clock}


def workloads(length=1000, seed=42):
    """Reproducible reference strings with different access patterns."""
    rng = random.Random(seed)
    local = []
    for i in range(length):
        base = (i // 100) % 4 * 5  # working set shifts every 100 references
        local.append(base + rng.randrange(5) if rng.random() < 0.9 else rng.randrange(20))
    return {
        "belady": [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5],
        "random": [rng.randrange(20) for _ in range(length)],
        "locality": local,
        "loop": [i % 8 for i in range(length)],
    }


def parse_refs(text):
    try:
        refs = [int(t) for t in text.replace(",", " ").split()]
    except ValueError:
        raise ValueError("reference string must contain only integers")
    if not refs:
        raise ValueError("reference string is empty")
    if min(refs) < 0:
        raise ValueError("page numbers cannot be negative")
    return refs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--refs", help='reference string, e.g. "7 0 1 2 0 3"')
    source.add_argument("--workload", choices=list(workloads(1)), default="belady")
    parser.add_argument("--frames", type=int, nargs="+", default=[3, 4], help="frame counts")
    parser.add_argument("--trace", action="store_true", help="show memory after each reference")
    parser.add_argument("--csv", help="write results to this CSV file")
    args = parser.parse_args(argv)

    try:
        refs = parse_refs(args.refs) if args.refs is not None else workloads()[args.workload]
        if min(args.frames) < 1:
            raise ValueError("frame count must be at least 1")
    except ValueError as err:
        parser.error(str(err))

    rows = []
    for frames in args.frames:
        for name, algorithm in ALGORITHMS.items():
            faults, history = algorithm(refs, frames)
            rows.append((frames, name, faults, round(1 - faults / len(refs), 4)))
            if args.trace:
                print(f"\n{name}, {frames} frames")
                for page, memory, fault in history:
                    print(f"  {page:>3} -> {list(memory)} {'FAULT' if fault else 'hit'}")

    print(f"\n{len(refs)} references")
    print(f"{'Frames':>6}  {'Algorithm':<9} {'Faults':>6}  {'Hit ratio':>9}")
    for frames, name, faults, ratio in rows:
        print(f"{frames:>6}  {name:<9} {faults:>6}  {ratio:>9.2%}")

    if args.csv:
        try:
            with open(args.csv, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["frames", "algorithm", "faults", "hit_ratio"])
                writer.writerows(rows)
        except OSError as err:
            print(f"error: could not write CSV: {err}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
