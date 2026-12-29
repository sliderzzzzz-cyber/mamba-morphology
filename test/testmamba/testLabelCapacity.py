"""
Test cases for the capacity of the 2D labelling tables (KI-010).

The labels are compared with a flood fill that does not use any Mamba
operator. Exceeding a table could corrupt the memory of the interpreter,
each group of cases therefore runs in its own process with a time limit.

Python functions:
    label, computeComponentsNumber, measureLabelling, areaLabelling

C functions:
    MB_Label
"""

from collections import Counter, deque
import random
import subprocess
import sys
import threading
import unittest

import mamba as m


GRIDS = {"SQUARE": m.SQUARE, "HEXAGONAL": m.HEXAGONAL}
VALUES = {1: (1,), 8: (1, 127, 128, 255), 32: (1, 0x7fffffff, 0x80000000, 0xffffffff)}
RANGES = ((0, 256), (1, 256), (10, 20), (250, 256), (255, 256))


def neighbors(grid, x, y):
    if grid is m.SQUARE:
        return [(x+i, y+j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
    left = x - 1 + y % 2    # odd lines are shifted to the right
    return [(x-1, y), (x+1, y), (left, y-1), (left+1, y-1), (left, y+1), (left+1, y+1)]


def flood(pixels, grid):
    """Numbers the components in the order of their first pixel, line by line."""
    found = {}
    count = 0
    for start, value in pixels.items():
        if not value or start in found:
            continue
        count += 1
        found[start] = count
        queue = deque([start])
        while queue:
            for p in neighbors(grid, *queue.popleft()):
                if p not in found and pixels.get(p) == value:
                    found[p] = count
                    queue.append(p)
    return found, count


def numbered(rank, low, high):
    """Label given to a component when the low byte must be in [low, high)."""
    block, offset = divmod(rank - (low > 0), high - low)
    return 256*block + low + offset


def isolated(grid, x, y):
    """Densest set of pixels without two neighbors."""
    if grid is m.SQUARE:
        return x % 2 == 0 and y % 2 == 0
    return x % 3 == y % 2


def cell(grid, x, y):
    """Partition in which every pixel is a component."""
    return x % 2 + 2*(y % 2) if grid is m.SQUARE else (x + 2*(y % 2)) % 3


def chain(x, y, w):
    """Lines in which provisional labels are merged one after the other."""
    return (x % 2 == 0, True, x == w-1, True, x == 0)[y % 5]


def cases(grid, depth, w, h):
    n = w*h
    values = VALUES[depth]
    points = [(x, y) for y in range(h) for x in range(w)]
    single = [p for p in points if isolated(grid, *p)]
    rng = random.Random(10)

    def mask(chosen):
        return {p: values[-1] if p in chosen else 0 for p in points}

    yield "empty", 0, mask(())
    yield "full", 1, mask(set(points))
    yield "corners", 4 if h > 2 else 2, mask({(0, 0), (w-1, 0), (0, h-1), (w-1, h-1)})
    yield "N/4 - 1", n//4 - 1, mask(set(single[:n//4 - 1]))
    yield "N/4", n//4, mask(set(single[:n//4]))
    if grid is m.HEXAGONAL:
        yield "N/4 + 1", n//4 + 1, mask(set(single[:n//4 + 1]))
        yield "densest", h//2 * ((2*w + 2)//3), mask(set(single))
        yield "shifted", None, mask({(x, y) for x, y in points if isolated(grid, x+1, y)})
    yield "chain", None, mask({(x, y) for x, y in points if chain(x, y, w)})
    for density in (0.02, 0.2, 0.5, 0.8):
        yield "random %s" % density, None, {
            p: rng.choice(values) if rng.random() < density else 0 for p in points}
    if depth > 1:
        cells = {p: values[cell(grid, *p)] for p in points}
        yield "N", n, dict(cells)
        cells[w-1, h-1] = cells[w-2, h-1]
        yield "N - 1", n - 1, cells


def make(pixels, w, h, depth):
    image = m.imageMb(w, h, depth)
    if image.getSize() != (w, h):
        raise ValueError("Use the size of the image after alignment")
    for p, value in pixels.items():
        if value:
            image.setPixel(value, p)
    return image


def check(condition, *details):
    if not condition:
        raise AssertionError(details)


def run_labels(depth):
    for name, grid in GRIDS.items():
        for w, h in ((64, 2), (64, 4), (64, 64), (128, 6)):
            for case, count, pixels in cases(grid, depth, w, h):
                source = make(pixels, w, h, depth)
                output = m.imageMb(source, 32)
                found, expected = flood(pixels, grid)
                check(count in (None, expected), "test mask", name, w, h, case, expected)
                for low, high in RANGES:
                    where = name, w, h, case, low, high
                    result = m.label(source, output, low, high, grid=grid)
                    labels = {p: output.getPixel(p) for p in pixels}
                    check(result == expected, "count", *where, result, expected)
                    check(all((p in found) == (v != 0) for p, v in labels.items()),
                          "background", *where)
                    pairs = {(found[p], labels[p]) for p in found}
                    check(len(pairs) == expected == len({v for _, v in pairs}),
                          "component and label pairs", *where)
                    check(all(low <= v % 256 < high for _, v in pairs), "low byte", *where)
                    areas = Counter(labels[p] for p in found)
                    sizes = Counter(found.values())
                    check(all(areas[v] == sizes[k] for k, v in pairs), "areas", *where)
                    # The labels follow the order of the components.
                    check(all(v == numbered(k, low, high) for k, v in pairs), "order", *where)


def run_measures():
    for name, grid in GRIDS.items():
        m.setDefaultGrid(grid)     # areaLabelling has no grid argument
        for depth in (1, 8):
            for case, _, pixels in cases(grid, depth, 64, 64):
                if case not in ("densest", "N/4", "chain", "N"):
                    continue
                source = make(pixels, 64, 64, depth)
                found, count = flood(pixels, grid)
                sizes = Counter(found.values())
                check(m.computeComponentsNumber(source, grid=grid) == count, "number", name, case)
                output = m.imageMb(source, 32)
                m.areaLabelling(source, output)
                check(all(output.getPixel(p) == sizes[k] for p, k in found.items()),
                      "areaLabelling", name, depth, case)


def run_chain():
    w = h = 1024
    lines = [bytes(255*chain(x, y, w) for x in range(w)) for y in range(5)]
    grey = m.imageMb(w, h, 8)
    grey.loadRaw(b"".join(lines[y % 5] for y in range(h)))
    binary = m.imageMb(grey, 1)
    m.threshold(grey, binary, 1, 255)
    results = []

    def work():
        for source in (binary, grey, wide):
            output = m.imageMb(source, 32)
            for grid in GRIDS.values():
                count = m.label(source, output, grid=grid)
                # One component: every label is 1.
                results.append((count, m.computeVolume(output)))

    wide = m.imageMb(grey, 32)
    m.convert(grey, wide)
    threading.stack_size(1 << 20)   # default size of a secondary thread on Windows
    thread = threading.Thread(target=work)
    thread.start()
    thread.join()
    check(results == [(1, m.computeVolume(binary))]*6, results)


def run_range():
    """One value of the low byte leaves 2**24 labels."""
    w, h, limit = 4096, 4098, 1 << 24
    lines = bytes((1, 2))*(w//2) + bytes((3, 4))*(w//2)
    data = lines*(limit//len(lines))
    source = m.imageMb(w, h, 8)
    output = m.imageMb(w, h, 32)
    source.loadRaw(data + bytes(w*h - limit))
    check(m.label(source, output, 1, 2, grid=m.SQUARE) == limit, "exact limit")
    check(output.getPixel((w-1, h-3)) == 0xffffff01, "last label")
    check(m.computeVolume(output) == limit + 256*(limit*(limit-1)//2), "sum of the labels")
    source.setPixel(1, (0, h-1))
    try:
        m.label(source, output, 1, 2, grid=m.SQUARE)
    except m.MambaError:
        check(m.computeVolume(output) == 0, "partial output")
    else:
        raise AssertionError("Duplicated labels were returned")


RUNS = {
    "binary": lambda: run_labels(1),
    "grey": lambda: run_labels(8),
    "wide": lambda: run_labels(32),
    "measures": run_measures,
    "chain": run_chain,
    "range": run_range,
}


class TestLabelCapacity(unittest.TestCase):

    def isolate(self, name):
        command = [sys.executable] + ["-I"]*sys.flags.isolated + [__file__, name]
        done = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, errors="replace", timeout=300)
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertEqual(done.stdout.strip(), "done " + name)

    def testBinary(self):
        """Labels binary masks up to the densest isolated pixels"""
        self.isolate("binary")

    def testGrey(self):
        """Labels 8-bit partitions up to one component per pixel"""
        self.isolate("grey")

    def test32bit(self):
        """Labels 32-bit partitions up to one component per pixel"""
        self.isolate("wide")

    def testMeasures(self):
        """Counts and measures the components of dense images"""
        self.isolate("measures")

    def testLongEquivalenceChain(self):
        """Merges a long chain of provisional labels with a 1 MB stack"""
        self.isolate("chain")

    def testLabelRangeExhaustion(self):
        """Verifies that a low byte range too narrow raises an exception"""
        self.isolate("range")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] in RUNS:
        RUNS[sys.argv[1]]()
        print("done", sys.argv[1])
    else:
        unittest.main()
