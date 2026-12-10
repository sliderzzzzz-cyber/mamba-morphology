"""Compatibility and interoperability of the two public 32-bit export paths."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
import mamba


class TestUint32Tiff(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "labels.TiFf"
        self.image = mamba.imageMb(67, 3, 32)
        width, height = self.image.getSize()
        self.points = {(1, 0): 0, (6, 2): 2**31 - 1, (3, 1): 2**31,
                       (width - 1, height - 1): 2**32 - 1}
        for xy, value in self.points.items():
            self.image.setPixel(value, xy)

    def testUnsignedTiffRoundTrip(self):
        for extension in (".tif", ".TiFf"):
            path = self.path.with_suffix(extension)
            with self.subTest(path=path):
                self.image.save(path, palette=[0] * 768)
                with Image.open(path) as saved:
                    self.assertEqual(saved.size, self.image.getSize())
                    self.assertEqual(saved.tag_v2[258], (32,))
                    self.assertEqual(saved.tag_v2.get(339, (1,)), (1,))
                loaded = mamba.imageMb(str(path), 32)
                self.assertEqual(loaded.extractRaw(), self.image.extractRaw())

    def testTifffileReadsUnsignedPixels(self):
        try:
            import tifffile
        except ModuleNotFoundError as error:
            if error.name != "tifffile":
                raise
            self.skipTest("Install tifffile to check independent TIFF decoding")
        for all_zero in (False, True):
            with self.subTest(all_zero=all_zero):
                if all_zero:
                    self.image.reset()
                self.image.save(self.path)
                pixels = tifffile.imread(self.path)
                self.assertEqual(pixels.dtype.name, "uint32")
                self.assertEqual(pixels.shape, self.image.getSize()[::-1])
                for (x, y), value in self.points.items():
                    self.assertEqual(int(pixels[y, x]), 0 if all_zero else value)

    def testSignedPillowAndLegacyTiff(self):
        pil = mamba.Mamba2PIL(self.image)
        self.assertEqual(pil.mode, "I")
        self.assertEqual(pil.size, self.image.getSize())
        for xy, value in self.points.items():
            self.assertEqual(pil.getpixel(xy), value if value < 2**31 else value - 2**32)
        converted = mamba.imageMb(self.image)
        mamba.PIL2Mamba(pil, converted)
        self.assertEqual(converted.extractRaw(), self.image.extractRaw())

        # e26202d wrote its signed TIFF through the Pillow mode-I encoder.
        pil.save(self.path)
        with Image.open(self.path) as legacy:
            self.assertEqual(legacy.tag_v2[339], (2,))
        converted.load(str(self.path))
        self.assertEqual(converted.extractRaw(), self.image.extractRaw())
