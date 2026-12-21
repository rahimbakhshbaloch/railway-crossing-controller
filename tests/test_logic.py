"""Independent reference models for the report, without a Multisim dependency."""
from itertools import product
import unittest

TABLE = ('000', '111', '100', '111', '101', '111', '110', '111')
MUX = ('01111111', '01010111', '01011101')


def gates(t, v, e):
    return (t | v | e, e | (t & v), e | (t & (1 - v)))


def mux(t, v, e):
    address = 4 * t + 2 * v + e
    return tuple(int(bank[address]) for bank in MUX)


def step(q, a1, a2, c1, c2, b):
    approach = a1 | a2
    reset = (c1 | c2) & (1 - approach)
    q = approach | (q & (1 - reset))
    return q, q | b


class CrossingTests(unittest.TestCase):
    def test_table(self):
        for address, inputs in enumerate(product((0, 1), repeat=3)):
            expected = tuple(map(int, TABLE[address]))
            with self.subTest(inputs=inputs):
                self.assertEqual(gates(*inputs), expected)
                self.assertEqual(mux(*inputs), expected)

    def test_memory_and_track(self):
        for bits in product((0, 1), repeat=6):
            q, a1, a2, c1, c2, b = bits
            expected = 1 if a1 or a2 else (0 if c1 or c2 else q)
            self.assertEqual(step(*bits), (expected, expected or b), bits)

    def test_held_warning_specification(self):
        q, _ = step(0, 1, 0, 0, 0, 0)
        q, t = step(q, 0, 0, 0, 0, 0)
        self.assertEqual(gates(t, 0, 0), (1, 0, 1))
        self.assertEqual(step(q, 0, 0, 0, 1, 0), (0, 0))


if __name__ == '__main__':
    unittest.main()
