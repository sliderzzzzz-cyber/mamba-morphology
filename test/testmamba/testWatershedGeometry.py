"""Watershed controls. Run with --diagnose for non-normative RC3 observations."""
from heapq import heappop, heappush
import sys
import unittest

import mamba as m


def points(w, h):
    for y in range(h):
        for x in range(w):
            yield x, y


def pixels(image):
    return {p: image.getPixel(p) for p in points(*image.getSize())}


def markers(depth, grid, second, operation, second_id=2):
    relief = m.imageMb(64, 2, depth)
    for y in range(2):
        relief.setPixel(255, (1, y))
    seeds = m.imageMb(relief, 32)
    seeds.setPixel(1, (0, 0))
    seeds.setPixel(second_id, (second, 0))
    operation(relief, seeds, grid=grid)
    return pixels(seeds)


def regions(packed):
    # A line pixel may still carry a nonzero ID in its low bytes.
    return {p: v & 0xffffff for p, v in packed.items() if v >> 24 != 255}


def ridge(pair, mirror):
    relief = m.imageMb(64, 2, 8)
    for x, y in points(64, 2):
        if x in (30, 31):
            relief.setPixel(pair[x - 30], (63 - x if mirror else x, y))
    result = m.imageMb(relief)
    m.valuedWatershed(relief, result, grid=m.SQUARE)
    return {(63 - x if mirror else x, y): v
            for (x, y), v in pixels(result).items() if v}


class TestWatershedGeometry(unittest.TestCase):
    def testSeparatedSeeds(self):
        for grid in (m.SQUARE, m.HEXAGONAL):
            for depth in (8, 32):
                with self.subTest(grid=grid, depth=depth):
                    packed = markers(depth, grid, 2, m.watershedSegment)
                    labels = regions(packed)
                    self.assertEqual(labels.get((0, 0)), 1)
                    self.assertEqual(labels.get((2, 0)), 2)
                    self.assertEqual(set(labels.values()), {1, 2})
                    self.assertEqual(set(packed) - set(labels), {(1, 0), (1, 1)})

    def testTouchingPixelsOfOneMarker(self):
        for grid in (m.SQUARE, m.HEXAGONAL):
            with self.subTest(grid=grid):
                for depth in (8, 32):
                    packed = markers(depth, grid, 1, m.watershedSegment, 1)
                    self.assertEqual(regions(packed), dict.fromkeys(packed, 1))
                binary = m.imageMb(64, 2, 1)
                binary.setPixel(1, (0, 0))
                binary.setPixel(1, (1, 0))
                self.assertEqual(m.label(binary, m.imageMb(binary, 32), grid=grid), 1)
                relief = m.imageMb(binary, 8)
                relief.fill(7)
                result = m.imageMb(relief)
                m.markerControlledWatershed(relief, binary, result, grid=grid)
                self.assertEqual(m.computeVolume(result), 0)

    def testReflectionWithoutTie(self):
        for mirror in (False, True):
            self.assertEqual(ridge((1, 2), mirror), {(31, 0): 2, (31, 1): 2})

    def testPlateauAndValuedIdempotence(self):
        # Both columns have equal flood priority. Do not prescribe a winner.
        for mirror in (False, True):
            line = ridge((1, 1), mirror)
            self.assertEqual({y for x, y in line}, {0, 1})
            self.assertTrue(all(x in (30, 31) and v == 1
                                for (x, y), v in line.items()))
            first = m.imageMb(64, 2, 8)
            for p, value in line.items():
                first.setPixel(value, p)
            second = m.imageMb(first)
            m.valuedWatershed(first, second, grid=m.SQUARE)
            self.assertEqual(pixels(first), pixels(second))


    def testTransposeOnEllipses(self):
        grad, minima, seeds, a = micrograph(False)
        grad_t, minima_t, seeds_t, b = micrograph(True)
        self.assertEqual(grad, grad_t)
        self.assertEqual(minima, minima_t)
        # A raster scan can renumber the same four seeds after transposition.
        pairs = {(seeds[p], seeds_t[p]) for p in grad if minima[p]}
        self.assertEqual(len(pairs), 4)
        for raw, initial in ((a, seeds), (b, seeds_t)):
            ids = set(initial.values()) - {0}
            self.assertEqual(len(ids), 4)
            self.assertEqual(set(regions(raw).values()), ids)
        changed = set(regions(a)) ^ set(regions(b))
        self.assertFalse(changed - minimax_ties(grad, seeds))


# The following diagnostics measure implementation choices. They are not
# acceptance criteria for invalid seeds or for a particular plateau split.
ELLIPSES = ((13, 39, 4, 4, 220), (42, 14, 10, 7, 220), (31, 23, 6, 3, 140))


def micrograph(transpose):
    def transform(p):
        return p[::-1] if transpose else p

    image = m.imageMb(64, 64, 8)
    image.fill(20)
    for x, y in points(64, 64):
        for cx, cy, a, b, value in ELLIPSES:
            if ((x-cx)*b)**2 + ((y-cy)*a)**2 <= (a*b)**2:
                image.setPixel(value, transform((x, y)))
    gradient = m.imageMb(image)
    minima = m.imageMb(image, 1)
    packed = m.imageMb(image, 32)
    m.gradient(image, gradient, se=m.SQUARE3X3)
    m.minima(gradient, minima, grid=m.SQUARE)
    # KI-010: each provisional binary label starts a new horizontal run.
    mask = pixels(minima)
    runs = sum(v and not mask.get((x-1, y)) for (x, y), v in mask.items())
    if runs >= len(mask) // 4:
        raise ValueError("Too many provisional labels for this probe")
    m.label(minima, packed, grid=m.SQUARE)
    seeds = pixels(packed)
    m.watershedSegment(gradient, packed, grid=m.SQUARE)
    return tuple({transform(p): v for p, v in data.items()}
                 for data in (pixels(gradient), mask, seeds, pixels(packed)))


def arrival(relief, seeds, marker):
    """Minimum possible maximum height along an 8-neighbor path from one seed."""
    cost = dict.fromkeys(relief, 256)
    queue = []
    for p, value in seeds.items():
        if value == marker:
            cost[p] = 0
            heappush(queue, (0, p))
    while queue:
        level, p = heappop(queue)
        if level != cost[p]:
            continue
        x, y = p
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                q = x+i, y+j
                if q in cost:
                    candidate = max(level, relief[q])
                    if candidate < cost[q]:
                        cost[q] = candidate
                        heappush(queue, (candidate, q))
    return cost


def minimax_ties(grad, seeds):
    costs = [arrival(grad, seeds, k) for k in set(seeds.values()) - {0}]
    tied = set()
    for p in grad:
        levels = [cost[p] for cost in costs]
        if levels.count(min(levels)) > 1:
            tied.add(p)
    return tied


def diagnose():
    print("Mamba", m.VERSION)
    for grid in (m.SQUARE, m.HEXAGONAL):
        for depth in (8, 32):
            for op in (m.watershedSegment, m.basinSegment):
                result = markers(depth, grid, 1, op)
                print(grid, depth, op.__name__, "second seed", hex(result[1, 0]),
                      "surviving IDs", sorted(set(regions(result).values())))
    for pair in ((1, 1), (1, 2)):
        a, b = (ridge(pair, reverse) for reverse in (False, True))
        print(pair, "line columns after alignment",
              sorted({x for x, y in a}), sorted({x for x, y in b}))
    grad, minima, seeds, a = micrograph(False)
    grad_t, minima_t, seeds_t, b = micrograph(True)
    print("gradient/minima differences", sum(grad[p] != grad_t[p] for p in grad),
          sum(minima[p] != minima_t[p] for p in minima))
    for raw, initial in ((a, seeds), (b, seeds_t)):
        labels = regions(raw)
        print("areas by center", [list(labels.values()).count(labels[cx, cy])
                                   for cx, cy, *_ in ELLIPSES])
        print("minima", len(set(initial.values()) - {0}))
    if grad != grad_t or minima != minima_t:
        raise ValueError("Upstream maps differ before flooding")
    changed = set(regions(a)) ^ set(regions(b))
    tied = minimax_ties(grad, seeds)
    print("line differences", len(changed), "at minimax ties", len(changed & tied),
          "outside ties", len(changed - tied))
    print("changed pixels by relief level",
          {v: sum(grad[p] == v for p in changed) for v in sorted(set(grad.values()))})


if __name__ == "__main__":
    if sys.argv[1:] == ["--diagnose"]:
        diagnose()
    else:
        unittest.main()
