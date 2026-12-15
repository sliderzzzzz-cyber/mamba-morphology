"""Regression tests for grid propagation in composite morphology operators."""

from hashlib import sha256
from random import Random
import unittest
from unittest.mock import patch

import mamba
import mamba.hierarchies as hierarchies
import mamba3D


# Captured on the 2.1.0rc1 wheel with the grid matching the global default.
# Each value contains the return value and the hash of the complete output.
HIERARCHY_REFERENCES = {
    "hierarchy": (
        (None, "70bbe443f2fce1e9dac1325bc200c36ed6c12dfaa07a3a7d33b94822a9f5f8bd"),
        (None, "3508af2009168fe1ef294ec9434cc7436e8150fda7193df282b35abd64e532b0"),
    ),
    "hierarchicalLevel": (
        (None, "60201804bcdbeaeff6322a91f452ee916753f78f2a37dc56d19c31b11520f542"),
        (None, "8f6da6fd6b2bde26ae18a7ea37b71c5106883fe6860b0772b107845e7230e60b"),
    ),
    "waterfalls": (
        (4, "6b42d1248964630d32c9d7255c9f958eb2c1cb1fe4be0e7ca7cbe3ccf7accbb9"),
        (5, "61cf374f0c2cdce5683c71fcdb89012cd227c6010ed28ef05ca119cb28e0e71e"),
    ),
    "enhancedWaterfalls": (
        (4, "d6fda0dff9fc80ed54b555f8cff1b378004a90e6c241757292481ac82a47f988"),
        (5, "41a3ab043b2f6551ef37f51dbd7d695bcea3989dc06ba6063088828847bc5f68"),
    ),
    "segmentByP": (
        (6, "e3420c31d5ee3c18023ae349d66a28f6ef5d4083207ea098b94c221037efeace"),
        (5, "34f1a71a7a5f15d5ca8d3c5be49a8a0aeb190cdcbafb35b6f8d0936f7ae3270b"),
    ),
}


class TestGridPropagation(unittest.TestCase):

    def check_grid(self, run, grids, set_default, references, reference_key=lambda result: result):
        target, alternate = grids
        set_default(target)
        target_result = run(grid=target)
        with self.subTest(default=target, explicit=target):
            self.assertEqual(reference_key(target_result), references[0])

        with self.subTest(default=target, explicit=None):
            self.assertEqual(reference_key(run()), references[0])

        set_default(alternate)
        with self.subTest(default=alternate, explicit=None):
            self.assertEqual(reference_key(run()), references[1])
        with self.subTest(default=alternate, explicit=target):
            self.assertTrue(run(grid=target) == target_result, "the output depends on the default grid")

    def setUp(self):
        default_2d = mamba.SQUARE if mamba.DEFAULT_GRID == mamba.SQUARE else mamba.HEXAGONAL
        self.addCleanup(mamba.setDefaultGrid, default_2d)
        self.addCleanup(mamba3D.setDefaultGrid3D, mamba3D.DEFAULT_GRID3D.proxyGrid)

    def check_partial_build(self, operator, value, is_3d=False):
        if is_3d:
            def image(depth):
                return mamba3D.image3DMb(64, 8, 5, depth)

            marked, neighbor = (20, 4, 2), (21, 5, 3)
            grids = mamba3D.CUBIC, mamba3D.FACE_CENTER_CUBIC
            set_default = mamba3D.setDefaultGrid3D
        else:
            def image(depth):
                return mamba.imageMb(64, 8, depth)

            marked, neighbor = (20, 4), (21, 5)
            grids = mamba.SQUARE, mamba.HEXAGONAL
            set_default = mamba.setDefaultGrid

        source, mask, out, alternate = image(8), image(1), image(8), image(8)
        source.fill(255 - value)
        source.setPixel(value, marked)
        source.setPixel(value, neighbor)
        mask.setPixel(1, marked)
        alternate.fill(255 - value)
        alternate.setPixel(value, marked)

        def run(**kwargs):
            operator(source, mask, out, **kwargs)
            return out.extractRaw()

        self.check_grid(run, grids, set_default, (source.extractRaw(), alternate.extractRaw()))

    def test_max_partial_build(self):
        self.check_partial_build(mamba.maxPartialBuild, 255)

    def test_min_partial_build(self):
        self.check_partial_build(mamba.minPartialBuild, 0)

    def test_max_partial_build_3d(self):
        self.check_partial_build(mamba3D.maxPartialBuild3D, 255, is_3d=True)

    def test_min_partial_build_3d(self):
        self.check_partial_build(mamba3D.minPartialBuild3D, 0, is_3d=True)

    def test_ultimate_build_opening(self):
        source = mamba.imageMb(64, 8, 8)
        residue, sizes = mamba.imageMb(source), mamba.imageMb(source, 32)
        block = {(x, y) for y in range(2, 5) for x in range(18, 21)}
        tip = (21, 5)
        foreground = block | {tip}
        for point in foreground:
            source.setPixel(173, point)

        # A first erosion leaves seeds only in the block on either grid.
        # Reconstruction restores the block and reaches the tip only on SQUARE.
        # The second erosion removes the remaining seeds. Each foreground pixel
        # therefore drops by 173 once, at step 1 for the isolated tip or step 2.
        expected_residue = dict.fromkeys(foreground, 173)
        grids = (mamba.SQUARE, mamba.HEXAGONAL)
        previous = mamba.SQUARE if mamba.DEFAULT_GRID == mamba.SQUARE else mamba.HEXAGONAL
        width, height = source.getSize()

        try:
            for default in grids:
                mamba.setDefaultGrid(default)
                for explicit in (*grids, None):
                    with self.subTest(default=default, explicit=explicit):
                        if explicit is None:
                            mamba.ultimateBuildOpening(source, residue, sizes)
                        else:
                            mamba.ultimateBuildOpening(source, residue, sizes, grid=explicit)
                        grid = default if explicit is None else explicit
                        expected_sizes = dict.fromkeys(foreground, 2)
                        if grid == mamba.HEXAGONAL:
                            expected_sizes[tip] = 1
                        for output, expected in ((residue, expected_residue), (sizes, expected_sizes)):
                            for y in range(height):
                                for x in range(width):
                                    point = (x, y)
                                    self.assertEqual(
                                        output.getPixel(point), expected.get(point, 0),
                                        f"{output.getDepth()}-bit output at {point}",
                                    )
        finally:
            mamba.setDefaultGrid(previous)

    def check_hierarchy(self, operator, seed=12):
        source = mamba.imageMb(64, 32, 8)
        # Generate the same bytes as Random(seed).randbytes, including on Python 3.8.
        size = 64 * 32
        source.loadRaw(Random(seed).getrandbits(8 * size).to_bytes(size, "little"))
        watershed, out = mamba.imageMb(source), mamba.imageMb(source)
        mamba.valuedWatershed(source, watershed, grid=mamba.SQUARE)

        if operator is mamba.hierarchy:
            mask = mamba.imageMb(source, 1)
            mamba.threshold(watershed, mask, 1, 255)
            args = (watershed, mask, out)
        else:
            args = (watershed, out)

        def run(**kwargs):
            if operator is mamba.waterfalls:
                result = self.run_bounded_waterfalls(args, kwargs)
            else:
                result = operator(*args, **kwargs)
            return result, out.extractRaw()

        self.check_grid(
            run, (mamba.SQUARE, mamba.HEXAGONAL), mamba.setDefaultGrid,
            HIERARCHY_REFERENCES[operator.__name__],
            reference_key=lambda output: (output[0], sha256(output[1]).hexdigest()),
        )

    def test_hierarchy(self):
        self.check_hierarchy(mamba.hierarchy)

    def test_hierarchical_level(self):
        # This watershed also detects the missing build grid when hierarchy is fixed.
        self.check_hierarchy(mamba.hierarchicalLevel, seed=0)

    def run_bounded_waterfalls(self, args, kwargs):
        next_level = hierarchies.hierarchicalLevel

        def bounded_level(*level_args, **level_kwargs):
            # The reference cases finish in four or five levels.
            self.assertLessEqual(level.call_count, 16, "waterfalls exceeded 16 levels")
            return next_level(*level_args, **level_kwargs)

        with patch.object(hierarchies, "hierarchicalLevel", side_effect=bounded_level) as level:
            return mamba.waterfalls(*args, **kwargs)

    def test_waterfalls(self):
        self.check_hierarchy(mamba.waterfalls)

    def test_enhanced_waterfalls(self):
        self.check_hierarchy(mamba.enhancedWaterfalls)

    def test_segment_by_p(self):
        self.check_hierarchy(mamba.segmentByP)

    def test_multiple_points(self):
        skeleton = mamba.imageMb(64, 8, 1)
        out, grey = mamba.imageMb(skeleton), mamba.imageMb(skeleton, 8)
        junction = (19, 4)
        for point in (junction, (19, 3), (19, 5), (20, 4)):
            skeleton.setPixel(1, point)

        blank = grey.extractRaw()
        grey.setPixel(255, junction)
        square = grey.extractRaw()

        def run(**kwargs):
            mamba.multiplePoints(skeleton, out, **kwargs)
            mamba.convert(out, grey)
            return grey.extractRaw()

        self.check_grid(run, (mamba.SQUARE, mamba.HEXAGONAL), mamba.setDefaultGrid, (square, blank))
