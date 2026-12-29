"""
Test cases for the capacity of the 3D labelling tables (KI-011).

The labels are compared with a flood fill. The neighbors come from the geometry
of each grid and not from the tables of the library. Exceeding a table could
corrupt the memory of the interpreter, each group of cases therefore runs in
its own process with a time limit.

Python function:
    label3D

C function:
    MB3D_Label
"""

from collections import Counter, deque
from itertools import product
import random
import subprocess
import sys
import unittest

import mamba3D as m3D


GRIDS = {"CUBIC": m3D.CUBIC, "FACE_CENTER_CUBIC": m3D.FACE_CENTER_CUBIC}
SIZES = ((64, 2, 1), (64, 4, 4), (64, 6, 7))
RANGES = ((0, 256), (1, 256), (10, 20), (250, 256), (255, 256))
# Neighbors in both grids differ by at most 1 along each axis: the parities of
# the coordinates separate all of them.
VALUES = {
    1: (1,)*8,
    8: (1, 2, 127, 128, 129, 200, 254, 255),
    32: (1, 255, 256, 0x7fffffff, 0x80000000, 0x80000001, 0xfffffffe, 0xffffffff),
}


def position(x, y, z):
    """Center of a sphere in the close packing, in units of 1/2, sqrt(3)/6, sqrt(2/3)."""
    shift = ((0, 0), (0, 2), (1, 1))[z % 3]
    return 2*x + y % 2 + shift[0], 3*y + shift[1], z


def touching(name, p, q):
    if name == "CUBIC":
        return p != q and all(abs(a-b) <= 1 for a, b in zip(p, q))
    dx, dy, dz = (a-b for a, b in zip(position(*p), position(*q)))
    return 3*dx*dx + dy*dy + 8*dz*dz == 12      # distance of one diameter


def neighborhood(name):
    """Neighbor offsets for each phase (z modulo 3, y modulo 2)."""
    steps = list(product(range(-2, 3), repeat=3))
    return {(z, y): [(i, j, k) for i, j, k in steps if touching(name, (0, y, z), (i, y+j, z+k))]
            for z in range(3) for y in range(2)}


def flood(voxels, offsets):
    """Numbers the components in the order of their first voxel."""
    found = {}
    count = 0
    for start, value in voxels.items():
        if not value or start in found:
            continue
        count += 1
        found[start] = count
        queue = deque([start])
        while queue:
            x, y, z = queue.popleft()
            for i, j, k in offsets[z % 3, y % 2]:
                p = x+i, y+j, z+k
                if p not in found and voxels.get(p) == value:
                    found[p] = count
                    queue.append(p)
    return found, count


def numbered(rank, low, high):
    """Label given to a component when the low byte must be in [low, high)."""
    block, offset = divmod(rank - (low > 0), high - low)
    return 256*block + low + offset


def cases(depth, w, h, length):
    """Yields a name, the expected count when it is obvious, and the voxels."""
    n = w*h*length
    values = VALUES[depth]
    points = [(x, y, z) for z in range(length) for y in range(h) for x in range(w)]
    rng = random.Random(11)

    def mask(chosen):
        return {p: values[-1] if chosen(*p) else 0 for p in points}

    yield "empty", 0, mask(lambda x, y, z: False)
    yield "full", 1, mask(lambda x, y, z: True)
    yield "separated", None, mask(lambda x, y, z: x % 8 < 2 and z != 1)
    # Columns that the last plane joins.
    yield "late merge", 1, mask(lambda x, y, z: z == length-1 or x % 2 == y % 2 == 0)
    for density in (0.05, 0.2, 0.6):
        yield "random %s" % density, None, mask(lambda *p: rng.random() < density)
    if depth > 1:
        yield "layers", length, {p: values[p[2] % 2 + 4] for p in points}
        yield "random values", None, {p: rng.choice(values[3:6]) for p in points}
        cells = {(x, y, z): values[x % 2 + 2*(y % 2) + 4*(z % 2)] for x, y, z in points}
        yield "N", n, dict(cells)
        cells[w-1, h-1, length-1] = 0
        yield "N - 1", n - 1, cells


def check(condition, *details):
    if not condition:
        raise AssertionError(details)


def run_labels(depth):
    offsets = {name: neighborhood(name) for name in GRIDS}
    for name, count in (("CUBIC", 26), ("FACE_CENTER_CUBIC", 12)):
        for (z, y), steps in offsets[name].items():
            check(len(steps) == count, "neighbors", name, z, y)
            for i, j, k in steps:
                check((-i, -j, -k) in offsets[name][(z+k) % 3, (y+j) % 2], "symmetry", name)
    different = 0
    for size in SIZES:
        source = m3D.image3DMb(*size, depth)
        output = m3D.image3DMb(source, 32)
        check(source.getSize() == size, "size after alignment")
        for case, count, voxels in cases(depth, *size):
            for p, value in voxels.items():
                source.setPixel(value, p)
            partitions = []
            for name, grid in GRIDS.items():
                found, expected = flood(voxels, offsets[name])
                partitions.append(found)
                check(count in (None, expected), "test volume", name, size, case, expected)
                for low, high in RANGES:
                    where = name, size, case, low, high
                    result = m3D.label3D(source, output, low, high, grid=grid)
                    check(result == expected, "count", *where, result, expected)
                    labels = {p: output.getPixel(p) for p in voxels}
                    check(all((p in found) == (v != 0) for p, v in labels.items()),
                          "background", *where)
                    pairs = {(found[p], labels[p]) for p in found}
                    check(len(pairs) == expected == len({v for _, v in pairs}),
                          "component and label pairs", *where)
                    check(all(low <= v % 256 < high for _, v in pairs), "low byte", *where)
                    volumes = Counter(labels[p] for p in found)
                    sizes = Counter(found.values())
                    check(all(volumes[v] == sizes[k] for k, v in pairs), "volumes", *where)
                    check(all(v == numbered(k, low, high) for k, v in pairs), "order", *where)
            different += partitions[0] != partitions[1]
    check(different, "no volume separates the two grids")


class TestLabel3DCapacity(unittest.TestCase):

    def isolate(self, depth):
        command = [sys.executable] + ["-I"]*sys.flags.isolated + [__file__, str(depth)]
        done = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, errors="replace", timeout=300)
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertEqual(done.stdout.strip(), "done %d" % depth)

    def testBinaryControl(self):
        """Labels binary volumes on both grids"""
        self.isolate(1)

    def testGrey(self):
        """Labels 8-bit volumes up to one component per voxel"""
        self.isolate(8)

    def test32bit(self):
        """Labels 32-bit volumes up to one component per voxel"""
        self.isolate(32)


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] in ("1", "8", "32"):
        run_labels(int(sys.argv[1]))
        print("done", sys.argv[1])
    else:
        unittest.main()
