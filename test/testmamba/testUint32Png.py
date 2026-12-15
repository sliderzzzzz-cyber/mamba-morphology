"""Lossless PNG export of labels that fit in a single 16-bit channel."""

from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
import mamba


class TestUint32Png(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "labels.PnG"
        self.image = mamba.imageMb(64, 2, 32)
        self.labels = (0, 255, 256, 65535)
        for x, label in enumerate(self.labels):
            self.image.setPixel(label, (x, 0))

    def testAllUint16Values(self):
        image = mamba.imageMb(256, 256, 32)
        image.loadRaw(array("I", range(65536)).tobytes())
        for path in (str(self.path.with_suffix(".png")), self.path):
            with self.subTest(path=path):
                image.save(path, palette=[0] * 768)
                # IHDR bit depth and color type: 16-bit grayscale.
                self.assertEqual(Path(path).read_bytes()[24:26], bytes((16, 0)))
                with Image.open(path) as saved:
                    self.assertEqual(saved.format, "PNG")
                    self.assertEqual(saved.size, image.getSize())
                    pixels = [saved.getpixel((x, y)) for y in range(256) for x in range(256)]
                    self.assertEqual(pixels, list(range(65536)))

    def testSmallLabelsAreNotRescaled(self):
        self.image.reset()
        self.image.setPixel(1, (0, 0))
        self.image.save(self.path)
        self.assertEqual(self.path.read_bytes()[24:26], bytes((16, 0)))
        with Image.open(self.path) as saved:
            self.assertEqual(saved.getpixel((0, 0)), 1)
            self.assertEqual(saved.getpixel((1, 0)), 0)

    def testNamedStream(self):
        with self.path.open("w+b") as stream:
            self.image.save(stream)
            stream.seek(0)
            with Image.open(stream) as saved:
                for x, label in enumerate(self.labels):
                    self.assertEqual(saved.getpixel((x, 0)), label)

    def testRefusalBeforeWriting(self):
        for label in (65536, 2**31 - 1, 2**31, 2**32 - 1):
            self.image.setPixel(label, (63, 1))
            for path in (str(self.path.with_suffix(".png")), self.path):
                with self.subTest(label=label, path=path):
                    target = Path(path)
                    target.unlink(missing_ok=True)
                    with self.assertRaisesRegex(ValueError, r"65535.*\.tif/\.tiff"):
                        self.image.save(path)
                    self.assertFalse(target.exists())

                    target.write_bytes(b"original")
                    with self.assertRaises(ValueError):
                        self.image.save(path)
                    self.assertEqual(target.read_bytes(), b"original")
                    with target.open("r+b") as stream:
                        stream.seek(3)
                        with self.assertRaises(ValueError):
                            self.image.save(stream)
                        self.assertEqual(stream.tell(), 3)
                    self.assertEqual(target.read_bytes(), b"original")
            self.assertEqual(self.image.getPixel((63, 1)), label)
