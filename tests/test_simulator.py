import random
import unittest

from simulator import ALGORITHMS, fifo, lru, optimal, parse_refs, workloads

TEXTBOOK = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]


class SimulatorTests(unittest.TestCase):
    def test_textbook_string(self):
        self.assertEqual(fifo(TEXTBOOK, 3)[0], 15)
        self.assertEqual(lru(TEXTBOOK, 3)[0], 12)
        self.assertEqual(optimal(TEXTBOOK, 3)[0], 9)

    def test_belady_anomaly(self):
        refs = workloads()["belady"]
        self.assertEqual(fifo(refs, 3)[0], 9)
        self.assertEqual(fifo(refs, 4)[0], 10)

    def test_optimal_is_lower_bound(self):
        rng = random.Random(1)
        for _ in range(200):
            refs = [rng.randrange(8) for _ in range(60)]
            frames = rng.randint(1, 6)
            best = optimal(refs, frames)[0]
            for algorithm in ALGORITHMS.values():
                self.assertLessEqual(best, algorithm(refs, frames)[0])

    def test_enough_frames_means_only_first_time_faults(self):
        for algorithm in ALGORITHMS.values():
            self.assertEqual(algorithm(TEXTBOOK, 10)[0], len(set(TEXTBOOK)))

    def test_invalid_input(self):
        for bad in ("", "1 a 2", "1 -2"):
            with self.assertRaises(ValueError):
                parse_refs(bad)


if __name__ == "__main__":
    unittest.main()
